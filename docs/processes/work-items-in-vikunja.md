# Work items in Vikunja

The team's work items are tasks in Vikunja, at `https://vikunja.dkl.cat/`. Vikunja runs in the jail `vikunja` on `sylve-server`. The decision is ADR-0010 in src, `docs/adr/0010-work-items-live-in-vikunja-with-a-database-audit-log.md`.

## What

- **A work item is a Vikunja task.**
    - Its description holds what to build, its requirements, the Ceremony line, its acceptance criteria and its failure modes.
    - Its bucket, labels and links hold its state.
- **The user works in Vikunja's web UI.**
- **Each seat works through Pi's Vikunja MCP,** as a bot of its own. The command `operator-setup.sh <seat>` makes the bot's token on the host. Until a seat has its bot, it uses the shared bot `bot-agents-jail`.
- **Vikunja is reached over WireGuard only, by HTTPS.**
    - The agents' peer `vikunja-agents` (10.131.0.4) is always up, and is held by the bastion to 10.130.1.10:443.
    - The reverse proxy at that address serves `vikunja.dkl.cat` with a Let's Encrypt certificate ([Architecture](../architecture/overview.md); [SECURITY.md](../../imported/infra/SECURITY.md), "Exposure").
- **An audit log records every change.**
    - Database triggers record each change to tasks, comments, labels, links, buckets, attachments, assignees and reminders.
    - They write it into a schema that Vikunja's own database role cannot alter. So a weakened acceptance criterion cannot pass unseen (rule 14).
    - Vikunja's README, under Infrastructure, says how to read the log.

## Why

- **One board for all open work.** You can filter it by component, effort and importance, and the user can read it outside the agents' jail. Statuses no longer drift in files (ADR-0010).
- **A narrower path than deploys take.** The agents reach Vikunja on one address and one port, always up. The deploy peer `agents`, by contrast, reaches the whole network, but only during a deploy, and only from `sandbox-host-1` and its session `sandbox-host-1-1`.
