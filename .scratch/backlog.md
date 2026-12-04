# Backlog

| Date | Item | Impact | Source | The user's words |
|---|---|---|---|---|
| 2026-11-15 | PDF export of the whole playbook, catalog and imported pages included, with the infrastructure Phase 2 | medium: no offline or printable copy until then | PP-Q10, PP-Q16; deferred again once Phase 2 landed in src (39b28d3), CS-Q44 | "move PDF to phase 2" (22:33); PP-Q16 "yes" (22:50); "CS-Q44: defer" (19 Nov 21:10, relayed by the lead) |
| 2026-11-15 | Serve the playbook from a jail on the sylve server, added by sylve's component | medium: the site is readable only on this machine until then | PP-Q9, PP-Q15; deferred again once Phase 2 landed in src (39b28d3), CS-Q44 | "c, but can be served locally via `uv run mkdocs serve -f`" (22:33); PP-Q15 "yes" (22:50); "CS-Q44: defer" (19 Nov 21:10, relayed by the lead) |
| 2026-12-04 | The docs jail: jail `docs` on `sylve-server`, `docs.dkl.cat` on 10.130.1.10:443 for Vikunja's `tls_peers`, its inside librarian's; how the build reaches it left open (LB-Q39 (a), a private repo pulled, recommended). Design: `prod-playbook-work/proposals/docs-jail.md`. It takes up the row above | low: until then the static copy on `/shared` (LB-Q36) serves the user, as `file://` pages | LB-Q39 to LB-Q41 | "LB-Q39: Probably, but let's tackle this later. backlog the docs jail for now"; "LB-Q40: Yes"; "LB-Q41: Yes" (4 Dec 21:21) |
