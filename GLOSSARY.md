# Glossary

The words this playbook uses with one meaning, and the words it avoids for them.

## The terms

**`agentic-workflows`**: the Hetzner Cloud project that holds the team's own servers. These are the servers of `net`, `sylve`, `vikunja`, `zulip` and `poudriere`.
_Avoid_: production (name the cloud project or the asset), prod environment, live

**Component**: a part of the platform. It owns its resources, and one builder seat builds and maintains it. A resource belongs to its component, not to the seat that built it. [COMPONENTS.md](imported/infra/COMPONENTS.md) lists them all:

- **The team's own services:** `net`, `sylve`, `vikunja`, `zulip`, `poudriere` and `playbook`.
- **Components outside `agentic-workflows`:**
    - `certificates-acme` lives in a project of its own.
    - `sandbox-host` and `vault` live in `sandbox-hosts-prod`.
- **The sandbox tool:** `sandbox`.

_Avoid_: seat (a seat is an agent, which may be assigned a component)

**Playbook**: this repository. It documents how `agentic-workflows` is built and maintained: its architecture, its processes, its technical details, and the catalog.
_Avoid_: runbook, wiki

**Catalog**: the list of every resource in `agentic-workflows`. It is generated from the project itself.
_Avoid_: inventory, resource list
