# Production playbook

How production is built and kept running: the Hetzner Cloud project `agentic-workflows`, its components (net, sylve, vikunja, zulip), its architecture and processes, and the resources catalog.

- **Architecture, Processes**: the platform as it runs and the steps that operate it, kept by seat `librarian`, their facts checked by `architect`.
- **Infrastructure (from src)**: the infra READMEs and `infra/CONSTANTS.md`, imported from src at the commit `docs-site/mkdocs.yml` names (`extra.src_commit`). Their code and rules live in src; each such page names its commit.
- **Resources catalog**: every resource in the production project, generated from the project by src's `infra/net/catalog` with the read-only token, at the same src commit; a copy taken when the site was built.

The playbook names where each secret lives and never holds one.

## Serve it

Run from the repo root; each command is safe to rerun.

1. `uv sync`: makes `.venv` with the site's tools.
2. `.venv/bin/pre-commit install`: installs the hooks (gitleaks among them; needs `pkg install gitleaks`).
3. `rm -rf imported && mkdir imported && git -C ../src archive "$(sed -n 's/^  src_commit: //p' docs-site/mkdocs.yml)" infra | tar -x -C imported && find imported -type f ! -name '*.md' ! -name '*.svg' -delete`: imports the infra pages and their rendered diagrams at the named src commit into `imported/`, which git ignores.
4. `c=$(sed -n 's/^  src_commit: //p' docs-site/mkdocs.yml) && t=$(mktemp -d) && git -C ../src archive "$c" infra lib | tar -x -C "$t" && "$t/infra/net/catalog" "$t/infra/net/prod.conf" && cp ~/.local/share/agentic-workflows-prod/catalog.html imported/ && rm -rf "$t"`: regenerates the catalog with net's script at that commit (read-only token) and copies it into `imported/`.
5. `uv run mkdocs build --strict -f docs-site/mkdocs.yml -d "$(git rev-parse --show-toplevel)-site"`: builds the site beside the repo, failing on any warning (`-d` resolves from the config's directory, so it is given in full).
6. `uv run mkdocs serve -f docs-site/mkdocs.yml`: serves it at <http://127.0.0.1:8000>.

The export `NO_MKDOCS_2_WARNING=true DISABLE_MKDOCS_2_WARNING=true` silences the MkDocs 2.0 banners, as in src.

## Writing here

Each writer works on a branch named as agentic_workflow's rules.md rule 9 says, `<kind>/<id>-<slug>` for a work item in the tracker and `<kind>/<slug>` otherwise, in its own worktree; seat `librarian` merges into `main` with `git merge --no-ff` once the strict build passes on the branch. A new page needs a line in `docs-site/nav.md`, added in the same commit: the strict build fails on a page missing from the nav, and on a nav glob matching nothing.

## Librarian's checks

In `tools/`, outside the site. Run each Python one with `.venv/bin/python -I`:

- **`style-audit.py <file.md>...`:** the measurable failures of agentic_workflow's writing.md layout rules, one line per finding; `style-audit-report.py` groups them by owner.
- **`words-only.py <old.md> <new.md>`:** whether a style sweep keeps the same words, in any order (LB-Q24 (a), LB-Q25).
- **`dash-in-p.py <file.md>...`:** the lists MkDocs breaks.
- **`sweep-check.sh <repo> <base> <head> <out dir>`:** the three above on every `.md` file a branch changes.
- **`test/crawl.sh <base url> test/pages`:** fetches every page the site lists, and every internal link and image on them, and counts the failures. Run it after each build, against the served site; `test/pages` holds the site's pages, under `http://127.0.0.1:8000`, one line each: add a line with each new page.
