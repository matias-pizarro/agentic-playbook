# Architecture

This page explains how the components of `agentic-workflows` fit together, and why the platform has this shape.

- **Each component's own page:** its README, under Infrastructure, says what it is, why it is built that way, and how to run it.
- **Who maintains it:** [COMPONENTS.md](../../imported/infra/COMPONENTS.md) names the seat for each component.
- **The rules:** every component applies the rules in [CONSTANTS.md](../../imported/infra/CONSTANTS.md), section 6. This page states them only to explain them.

## What

The team's own services run in one Hetzner Cloud project, `agentic-workflows`, in Falkenstein (`fsn1`). Its parts are **components**. Each component owns its cloud resources, whichever agent builds it.

| Component | What it is |
|---|---|
| `net` | The private network 10.130.0.0/16, its bastion `net-bastion`, the firewall, and the zone `dkl.cat`. |
| `sylve` | `sylve-server`, at 10.130.1.11. It runs Sylve, which manages jails. One of its jails is the reverse proxy, which serves every web UI over TLS. |
| `vikunja` | The board, at `https://vikunja.dkl.cat/`. Vikunja and its PostgreSQL primary and replica run in jails on `sylve-server`. |
| `zulip` | The messenger, which is the phone's way to the seats. It runs on `zulip-server`, at 10.130.1.12, and answers at `https://zulip.dkl.cat/`. |
| `poudriere` | The package builds. `poudriere-server`, at 10.130.1.13, runs Sylve, whose jails build FreeBSD packages and serve them as a signed pkg repo. No server installs from it yet. |
| `playbook` | This site. It is a static copy on the shared volume, built after each merge and import, with no server of its own (LB-Q36). |

Notes on the table:

- **The bastion `net-bastion`** is the network's only way in and out. It also answers DNS for the private names.
- **The playbook's copy** is at `/shared/agentic-workflow/html/playbook/`.

![The platform in agentic-workflows](platform.svg)

[Request journeys](request-journeys.md) shows how a request travels through the platform, and how a certificate is renewed.

In the diagram, dashed lines run inside WireGuard. Every client is a WireGuard peer of the bastion:

- **Your laptop** (10.131.0.2) reaches every server.
- **The deploy peer** `agents` (10.131.0.3) is the interface `deploy` on `sandbox-host-1`. It is up only for deploys. Among the host's sandboxes, only the session `sandbox-host-1-1` reaches through it. Root on the host reaches through it too.
- **Three peers are held by the bastion to 10.130.1.10:443**, which is the proxy's address for Vikunja and Zulip:
    - `vikunja-agents` (10.131.0.4) gives the agents HTTPS and MCP access, and is always up;
    - your phone (10.131.0.5);
    - the sandbox host (10.131.0.6).

## Why this shape

### One way in, one way out

Servers on the private network have no public address. The bastion is the network's gateway to the internet, translating their traffic out (NAT). Through WireGuard, it is also the only way in. This leaves few doors, and each one is watched (the user's plan, 14 Nov 2026).

- **The firewall** in front of the bastion lets in only ssh, WireGuard and ICMP.
- **Public ssh** reaches the bastion only in the 2 minutes after a boot, as a failsafe. At any other time, ssh comes over WireGuard ([net's README](../../imported/infra/net/README.md), "The bastion").

### No web port on the internet

Every web UI is served on the private network alone, to WireGuard peers.

- **The reverse proxy** is a jail on `sylve-server`. It serves Vikunja and Zulip at 10.130.1.10:443, and Sylve at 10.130.1.11:443. It tells them apart by the name each client asks for (SNI).
- **The certificates** come from Let's Encrypt by DNS-01, so no port is opened for them ([SECURITY.md](../../imported/infra/SECURITY.md), "Exposure"; [CONSTANTS.md](../../imported/infra/CONSTANTS.md), "Certificates"; PA-Q103, PA-Q121).

### Deploys go through WireGuard too

Agents deploy from their own WireGuard peer. They don't use ssh forwarded through the bastion, so the bastion holds no component's key (PA-Q23, PA-Q41).

### Root by the user's signature

A component's deploy key opens root only with a certificate that the user signs on `vault-server`, valid for an hour. This holds on the bastions, `sylve-server`, `poudriere-server` and `zulip-server`. So every deploy waits for the user (LS-Q16; [SECURITY.md](../../imported/infra/SECURITY.md), "On the servers").

### Servers are disposable, and state lives on cloud disks

Each server keeps its state on a cloud disk of its own:

- `net-state`;
- `sylve-state`, which holds every jail's data;
- `zulip-state`;
- `poudriere-state`, which holds the builds, the packages and the signing key.

Rebuilding a server keeps its state. Wiping the state is a decision of its own (the user, 15 Nov 2026 00:55).

### Protected from deletion

Every resource that Hetzner can protect is protected. No component's script deletes anything in `agentic-workflows`, and replacing a server is the user's step (PN-Q3).

### Owned by components, not by agents

Each resource carries the label `component=<component>`, and its name starts with `<component>-`. So it stays maintainable after the agent that built it is gone (PA-Q12).

### Peers routed, not translated

A private server sees which WireGuard peer it is talking to. Two things follow (PA-Q49, PN-Q35):

- **The ssh rate limit** in the server image locks out only the peer that trips it, not every peer at once.
- **The peers need no route of their own:** the network's default route, through the bastion, carries their replies.

### Fixed addresses and names

Each server, jail and peer has a fixed address. Each server and jail also has a name under `private.dkl.cat`. All of them come from one table in [CONSTANTS.md](../../imported/infra/CONSTANTS.md) (PA-Q20).

The bastion answers these names to the network and to your laptop alone. A jail's name is never published in public DNS ([net's README](../../imported/infra/net/README.md), "The bastion"; task 218).

## How a deploy reaches a server

![How a deploy reaches a private server](deploy-flow.svg)

A seat deploys from the session `sandbox-host-1-1`. The sandbox host's pf lets that session alone reach 10.130.0.0/16, and translates its traffic to the deploy peer's address, 10.131.0.3. The peer is the WireGuard interface `deploy` on `sandbox-host-1`, and its private key never leaves that host.

The agents' jail on your laptop has no deploy peer. It reaches the private network only through `vikunja-agents`, held to Vikunja and Zulip.

The bastion routes a peer's traffic into the network untranslated, so a server sees the peer's own address. The network's default route, through the bastion, carries the replies back ([CONSTANTS.md](../../imported/infra/CONSTANTS.md), "Deploys into the private network").

The user brings the deploy peer up for a deploy, and down after it. [Deploying a component](../processes/deploy-a-component.md) gives the steps.

## What stays the user's

Some resources carry no component label, and no component changes them:

- the `role=admin` and `user=<name>` SSH keys;
- the server images;
- the records the zone held before it came into the project ([CONSTANTS.md](../../imported/infra/CONSTANTS.md), PA-Q31).

The read-write token exists only for a deploy. The user makes one at the start of each deploy sitting, and deletes it after the sitting's last deploy (AR-Q112 (a); [SECURITY.md](../../imported/infra/SECURITY.md), "The read-write token of `agentic-workflows`").

- **One token kept for now:** the session `sandbox-host-1-1` has kept its read-write token since task 270's A10. It goes right after the move's B4 (HM-Q128).
- **Until then:** every seat in that session can delete or rebuild every server in `agentic-workflows`.
