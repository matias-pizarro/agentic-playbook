# The agentic-workflows playbook

How the Hetzner Cloud project `agentic-workflows` is built and kept running: its components (net, sylve, vikunja, zulip, poudriere), its architecture and processes, and the resources catalog.

- **Architecture, Processes**: the platform as it runs and the steps that operate it, kept by seat `librarian`, their facts checked by `architect`.
- **Infrastructure (from src)**: the infra READMEs and `infra/CONSTANTS.md`, imported from src at the commit `docs-site/mkdocs.yml` names (`extra.src_commit`). Their code and rules live in src; each such page names its commit.
- **Resources catalog**: every resource in the cloud project `agentic-workflows`, generated from the project by src's `infra/net/catalog` with the read-only token, at the same src commit; a copy taken when the site was built.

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

## Publish it

Once librarian works in a sandbox, the user reads the playbook as files on the shared volume, at `/shared/agentic-workflow/html/playbook/index.html`, rather than from a server (LB-Q36, the user, 4 Dec 2026 21:21). After each merge into `main` and each import, from the repo root, after step 4:

```sh
uv run mkdocs build --strict -f docs-site/static.yml -d /shared/agentic-workflow/html/playbook
```

- **What differs from step 5:** `docs-site/static.yml` is `mkdocs.yml` with links that name each page's file, and a search that runs without a server.
- **Its check:** `.venv/bin/python -I tools/file-links.py /shared/agentic-workflow/html/playbook` reads every relative link and image on every page, and counts those whose file is missing.
- **When the user sees it:** within about 10 s of the build, while their WireGuard peer and rclone mount are up.

## Writing here

- **The branch:** each writer works on a branch named as agentic_workflow's rules.md rule 9 says, `<kind>/<id>-<slug>` for a work item in the tracker and `<kind>/<slug>` otherwise, in its own worktree.
- **A new page:** it needs a line in `docs-site/nav.md`, added in the same commit. The strict build fails on a page missing from the nav, and on a nav glob matching nothing.
- **The merge:** seat `librarian` merges into `main` with `git merge --no-ff` once three things hold:
    - the strict build passes on the branch;
    - the user has read the change;
    - the lead has authorised the merge (rules.md rule 9), its merge-ready reads included.

## Librarian's checks

In `tools/`, outside the site. Run each Python one with `.venv/bin/python -I`:

- **`style-audit.py [--outline] <file.md>...`:** the measurable failures of agentic_workflow's writing.md layout rules, one line per finding; `style-audit-report.py` groups them by owner.
- **`words-only.py <old.md> <new.md>`:** whether a style sweep keeps the same words, in any order (LB-Q24 (a), LB-Q25).
- **`dash-in-p.py <file.md>...`:** the lists MkDocs breaks.
- **`sweep-check.sh <repo> <base> <head> <out dir>`:** the three above on every `.md` file a branch changes.
- **`test/crawl.sh`:** fetches every page the site lists, and every internal link and image on them, and counts the failures.
    - **When:** after each build, against the site served by step 6:

        ```sh
        sh tools/test/crawl.sh http://127.0.0.1:8000 tools/test/pages
        ```

    - **`tools/test/pages`:** the site's pages, under `http://127.0.0.1:8000`, one line each. Add a line with each new page.
