# Deploying a component

This page says how any component's server joins the private network. Every component follows the same order.

The seat runs its steps from the session `sandbox-host-1-1`. That session is the only one that reaches the private network, and only while the deploy peer is up.

- **What this page holds:** who does each step, and why the steps come in this order.
- **Where the commands are:** in each linked page, where they were run live.

## Who does what

| Step | Who | What |
|---|---|---|
| 1 | the user | gives the go for the spend |
| 2 | the user | brings the deploy peer up |
| 3 | the seat | creates its server |
| 4 | the seat, then the user | on a new server only: sets up the vault's trust |
| 5 | the user | signs the seat's certificate, before each run |
| 6 | the seat | names the server in `dkl.cat` |
| 7 | the seat | installs it and runs its live checks |
| 8 | the seat | turns on protection |
| 9 | the seat | writes the catalog again |
| 10 | the user | brings the deploy peer down and deletes the token |

## The steps

1. **The go for the spend (the user).** The user gives the seat the go for the spend, in the seat's pane. The user then makes a read-write token for this deploy sitting, and deletes it at step 10, after the sitting's last deploy (AR-Q112 (a)).
    - **Why:** nothing is created in `agentic-workflows` without it.
2. **The deploy peer up (the user).** The deploy peer is `agents`, 10.131.0.3, the WireGuard interface `deploy` on `sandbox-host-1`. The user brings it up from a checkout of src:

    ```bash
    ssh root@sandbox-host-1 sh -s -- up agents < infra/net/deploy-peer.sh
    ```

    - **Why:** the session reaches the network only through that peer ([CONSTANTS.md](../../imported/infra/CONSTANTS.md), "The deploy peer, and the agents' jail").
    - **Where its key is:** the peer's private key is root's on `sandbox-host-1`, and never leaves it. Nothing brings the peer up at boot ([net's README](../../imported/infra/net/README.md), "A session's way in, from a sandbox host").
3. **The server (the seat).** The seat creates its server on `net-network`, at its fixed address, without a public address, and with every `role=admin` key ([net's README](../../imported/infra/net/README.md), "Attaching a server").
    - **Why:** the address and the name come from the table in CONSTANTS.
4. **The vault's trust, on a new server only (the seat, then the user).** The seat runs `infra/vault/trust` there, and the user checks its fingerprint. Once a certificate opens root, the seat takes the deploy key out of root's `authorized_keys` (LS-Q16; [the vault's README](../../imported/infra/vault/README.md)).
    - **Why:** a bare deploy key opens root with none of a certificate's limits.
5. **The certificate (the user).** Before each run that reaches the server, the user signs the seat's certificate on `vault-server`, valid for an hour. [The vault's README](../../imported/infra/vault/README.md) gives the steps, under "The user signs a deploy's certificate".
    - **Why:** the deploy key opens root only with a certificate the user signs (LS-Q16). Without one, the run stops at its first ssh.
6. **The name (the seat).** The seat adds a record set `<component>.private` to `dkl.cat`, labelled with its component.
    - **Why:** a component adds to net's zone only through a record set of its own, with its label.
7. **The install and the live checks (the seat).** The seat installs the component, and runs its live checks over ssh, through the deploy peer.
    - **Why:** live checks come before protection, so a failed run can still be thrown away.
8. **Protection (the seat).** Once the live checks pass, the seat turns on protection. A resource recreated later is protected as it is created ([CONSTANTS.md](../../imported/infra/CONSTANTS.md), "Protection").
    - **Why:** a failed first deploy can still be thrown away, but a protected resource no longer can (PA-Q42).
9. **The catalog (the seat).** The seat writes the catalog again, with `infra/net/catalog infra/net/prod.conf` (net's README).
    - **Why:** the catalog then shows `agentic-workflows` as it stands.
10. **The deploy peer down, and the token deleted (the user).** The user brings the deploy peer down. After the sitting's last deploy, the user also deletes the read-write token in the Console:

    ```bash
    ssh root@sandbox-host-1 sh -s -- down < infra/net/deploy-peer.sh
    ```

    - **Why:** while the peer is up, every seat in the session reaches every server's ssh. And the token is needed only to deploy.

## Replacing a server

A server is replaced the same way. First, the user turns its protection off and deletes it. Its cloud disk stays, and so does its state.
