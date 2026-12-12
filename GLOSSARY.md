# Glossary

**`agentic-workflows`**: the Hetzner Cloud project holding the team's own servers, those of `net`, `sylve`, `vikunja`, `zulip` and `poudriere`.
_Avoid_: production (name the cloud project or the asset), prod environment, live

**Component**: a part of the platform that owns its resources and has one builder seat. A resource belongs to a component, not to the seat that built it. The list is [COMPONENTS.md](imported/infra/COMPONENTS.md):

- **The team's own services:** `net`, `sylve`, `vikunja`, `zulip`, `poudriere` and `playbook`;
- **Outside `agentic-workflows`:** `certificates-acme`, in a project of its own; `sandbox-host` and `vault`, in `sandbox-hosts-prod`;
- **The sandbox tool:** `sandbox`.

_Avoid_: seat (a seat is an agent; it may be assigned a component)

**Playbook**: this repo's documentation of how `agentic-workflows` is built and maintained: its architecture, processes and technical details, and the catalog.
_Avoid_: runbook, wiki

**Catalog**: the list of every resource in `agentic-workflows`, generated from the project itself.
_Avoid_: inventory, resource list
