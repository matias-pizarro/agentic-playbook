# Standards

This page says what every component in `agentic-workflows` follows, where each standard is written, and how it changes.

## Where the standards live

| What | Where | Who writes it |
|---|---|---|
| The rules a component's script applies | src `infra/CONSTANTS.md`, section 6 ([imported](../../imported/infra/CONSTANTS.md)) | seat `architect` |
| What may reach what, with which secrets | src `infra/SECURITY.md` ([imported](../../imported/infra/SECURITY.md)) | seat `heimdall` |
| How scripts are written | src `CODING_STANDARDS.md` | any seat, by review |
| The vocabulary | src `GLOSSARY.md`, and this site's [Glossary](../../GLOSSARY.md) | seat `librarian`, with `architect` for the assets' names |
| The decisions that are hard to reverse | src `docs/adr/` | the seat making the decision |
| How `agentic-workflows` is run | this playbook | each component's seat writes its README; `librarian` writes the pages across components |

Notes on the table:

- **CONSTANTS' rules** cover labels, names, addresses, access, protection, files on the host, and documentation. Each rule quotes the user's decision.
- **SECURITY.md** covers exposure, tokens and keys.
- **The playbook's pages across components** have their facts checked by `architect`.

The playbook links to a rule, and never restates it. So each rule has one place to change (PA-Q4).

## Each component's README

Every component documents itself in `infra/<component>/README.md`, in src, and the playbook imports it (PA-Q37). The README has four parts (PA-Q38):

1. **What:** the component's purpose and its resources. It also says what the component gives the others, and what it needs from them.
2. **Why:** each decision that shapes the component, in a sentence each, linking to where it was decided.
3. **How:** how to deploy, verify, operate and replace it, and the user's own steps. Each one is a command that was run live.
4. **State and recovery:** what survives a rebuild, where it lives, and what is lost with the cloud disk.

Three more rules apply to the README:

- **Diagrams:** an architecture diagram and a functional diagram go with it where they apply, drawn in reladraw.
- **A component not yet built** writes its intent in the same shape, marked as intent.
- **A README missing a part** holds the component's merge until the user answers the finding (PA-Q39).

## How a standard changes

[Changing a standard](../processes/change-a-standard.md) gives the steps.
