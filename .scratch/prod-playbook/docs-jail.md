# The playbook served from a Sylve jail on the private network

**Backlogged** (the user, librarian pane, 4 Dec 2026 21:21, "LB-Q39: Probably, but let's tackle this later. backlog the docs jail for now"; LB-Q40 and LB-Q41 "Yes"): `.scratch/backlog.md`. Moved here from the laptop's `prod-playbook-work/proposals/` on 4 Dec 2026, unchanged below.

**Proposal: a jail `docs` on `sylve-server`'s jails' network, serving the built playbook as static files over plain http. The reverse proxy fronts it as `docs.dkl.cat` on 10.130.1.10:443, by SNI, beside `vikunja` and `zulip`.** The jail pulls each new build from a new **private** GitHub repo that librarian force-pushes. Production's catalog page never leaves production: ops writes it into the jail directly.

It needs three answers from the user (LB-Q39 to LB-Q41, last section) and work from five seats. Nothing is built yet; this is a design for the user's read (librarian, 4 Dec 2026 00:57, src at `58f66757`).

## What it gives

- **Who reads it:** every peer that reaches 10.130.1.10:443, which is Vikunja's `tls_peers` (CONSTANTS, "Addresses"):
    - the user's laptop (10.131.0.2) and phone (.5);
    - the agents' host (.3) and the agents' Vikunja peer (.4);
    - the sandbox host (.6), once its `allowed_private` names `docs.dkl.cat`. Seats in the sandbox could then read the playbook too.
- **What it replaces:** today's `mkdocs serve` on the user's host, port 8000, which can't follow librarian into the sandbox (LB-Q36). The same jail can later serve other sites, each under its own path or name.
- **What it doesn't need:** no new public exposure, no new WireGuard peer, no new port on the firewall.

## How it fits what exists

| Piece | Today | What changes | Owner (COMPONENTS.md) |
|---|---|---|---|
| The reverse proxy | nginx in jail `proxy` (10.132.0.5); `proxy.sh` serves any name with a backend, TLS by lego with DNS-01 | one more name, `docs`, backend `http://10.132.0.30:80`, on the second front (10.130.1.10) | beekeeper (`sylve`) |
| The jails | `prod.conf`'s `jails=` lists `vikunja`, `pgprimary`, `pgreplica`, `proxy`; `egress` at .6 for task 238 | one more: `docs`, ctid 104, 10.132.0.30, a data dataset for the site | beekeeper makes the jail; the code inside is the content owner's, as `vikunja`'s jails are postmaster's |
| Records | `vikunja`, `zulip`, `sylve`, `pkg` A records on 10.130.1.10 and their `_acme-challenge` CNAMEs, kept by sylve's `up` | `docs` A and its CNAME, the same way | beekeeper, under the zone rules of ops (`net`) |
| The address and name | CONSTANTS rows | `docs.jails.private`, 10.132.0.30, and `docs.dkl.cat` | architect enters them before use |
| The egress filter | task 238, in progress | jail `docs` allowed `github.com:22` only | beekeeper; heimdall reviews |
| The site and its publishing | `prod-playbook`, built and served on the user's host | the build pushed to the private site repo | librarian (`playbook`) |

The address .30 and the names are placeholders until architect assigns them.

## How a page gets there

1. **librarian merges or re-imports,** as today, then builds the site with the strict build.
2. **librarian publishes the build:** a one-commit orphan branch, force-pushed to a new private repo, `agentic-playbook-site`. The build never goes to `agentic-playbook`:
    - **Why:** `agentic-playbook` is public (`git ls-remote` over https with no credential read its HEAD, 4 Dec 00:56). The build holds src's infra pages, and src is private (the same read was refused).
3. **The jail pulls it:** a cron every 5 minutes, as an unprivileged user, with a read-only deploy key, `git fetch --depth 1`. It then swaps a symlink to the new tree, so nginx never serves half a build.
4. **The catalog page** stays out of git. ops writes `catalog.html` into the jail's `catalog/` directory after each net `up`, from wherever production runs (HM-Q69). nginx serves it at the path the site links to, and the pull never touches it.

A page reaches readers within about 5 minutes of librarian's push.

## Why this way

- **A jail of its own, not files in `proxy`:** the proxy holds the certificates and keys, so content another seat writes stays out of it. It is the same split as `vikunja`.
- **Pulled, not pushed:** a push needs a production key with write reach into the jail at every merge. The pull needs only a read-only key in production, and one allowance in the egress filter. Parity (the user, 4 Dec 01:03) would allow the push key in the sandbox, but the pull holds less, and the user needs no step at each publish.
- **Built outside, not in the jail:** building there would need PyPI, both repos and production's read-only token. Static files need nginx alone.
- **No backup:** the site is rebuilt from git in one push. So its dataset goes outside `sylvestate/sylve/vikunja`, which task 237 copies nightly.

## The risk profile

- **A compromised librarian publishes hostile pages:** they are served on `docs.dkl.cat`, a sibling of `vikunja.dkl.cat` and `zulip.dkl.cat`. Today's 127.0.0.1:8000 carries the same power, but the domain is new.
    - **Mitigation:** nginx headers on `docs`: a Content-Security-Policy allowing the site's own scripts only, and no cookies.
    - **For heimdall:** whether Vikunja's and Zulip's cookies are scoped to their own hosts.
- **The private repo is made public by mistake:** src's infra pages leak. Mitigation: the catalog is never in it, and the jail's key is read-only. A public repo is the user's setting alone.
- **The jail's egress:** `github.com:22` only, under task 238's filter. A compromised jail could reach GitHub and nothing else.
- **What a compromised jail holds:** a read-only key to one repo, and the site. No production secret.
- **Load:** about 5 MB of files and one small nginx on `sylve-server` (cpx12, 20 GB volume). Its price: no threshold known; no new server.

## Who does what, in order

1. **The user:** LB-Q39 to LB-Q41; the work item's tier, through the lead.
2. **architect:** the address, the jail's name and `docs.dkl.cat` in CONSTANTS.
3. **heimdall:** reviews the exposure: the egress allowance, `tls_peers` reaching `docs`, the cookie question.
4. **beekeeper:** the jail, the proxy name, the records and the egress allowance, live on a throwaway first (rule 2), as task 237 did.
5. **librarian:**
    - the private site repo and its two deploy keys, with the user's steps on GitHub;
    - the code inside the jail (nginx conf, the pull cron), on a `feat/` branch in src;
    - the publish step in the playbook's README.
6. **ops:** the catalog written into the jail after each `up`.
7. **The check:** the user opens `https://docs.dkl.cat` from the laptop, and a sandbox seat reads it through the sandbox host.

## Questions for the user

---

🟡 low · blocks the design going to the seats that build it

**Issue:** how the built site reaches the jail

- **(a) The jail pulls from a private site repo** (above). Its pages are at most 5 minutes old. Effort: low; a repo and two deploy keys. Tradeoff: one egress allowance for the jail, `github.com:22`.
- **(b) A production seat pushes each build** from `/shared` into the jail. No egress allowance. Effort: a production seat's step at every merge. Tradeoff: a production seat needed for every docs change, and production would need `/shared`.
- **(c) The jail builds from source.** Effort: medium. Tradeoff: PyPI, both repos and production's read-only token in the jail.

❓ LB-Q39 – Should the jail pull each build from a new private repo, `agentic-playbook-site`, that librarian force-pushes?

➡️ Yes, (a).

---

🟡 low · blocks the design going to the seats that build it

**Issue:** which peers read the site

- **(a) The second front, 10.130.1.10:443,** beside `vikunja` and `zulip`: the laptop, the phone, the agents' peers and the sandbox host. Sandbox seats can read the playbook. Effort: none beyond the design.
- **(b) The first front, 10.130.1.11:443,** like `sylve`: the laptop and the agents' host only. Tradeoff: no reading from the phone or the sandbox.

❓ LB-Q40 – Should `docs.dkl.cat` be served on 10.130.1.10:443, to every peer in Vikunja's `tls_peers`?

➡️ Yes, (a).

---

🟡 low · blocks the design going to the seats that build it

**Issue:** who owns the jail's inside

- **(a) librarian, as component `playbook`:** like `vikunja`'s jails, which sylve makes and postmaster fills.
    - **If production's reach is held in the remote sandbox** (the user's principle of parity, 4 Dec 01:03; HM-Q68 to HM-Q70): librarian runs its jail script itself.
    - **Otherwise:** a production seat runs it on request, rarely, since content comes by pull.
- **(b) beekeeper, as part of `sylve`:** nginx and a cron, close to the proxy it already runs. librarian owns only the site repo. Tradeoff: a second seat in each change to how the site is served.

❓ LB-Q41 – Should the jail's inside (nginx's conf and the pull) be librarian's, under component `playbook`, with a production seat running its setup on request?

➡️ Yes, (a).
