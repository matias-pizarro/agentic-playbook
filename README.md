# The agentic-workflows playbook

This playbook explains how the Hetzner Cloud project `agentic-workflows` is built and kept running. It covers the project's components (`net`, `sylve`, `vikunja`, `zulip` and `poudriere`), its architecture and processes, and the catalog of its resources.

The site has three parts:

- **Architecture and Processes:** these pages describe the platform as it runs, and the steps that operate it. They are kept by seat `librarian`, and their facts are checked by seat `architect`.
- **Infrastructure (from src):** the infra READMEs and `infra/CONSTANTS.md`, imported from src.
    - The import takes them at the commit that `docs-site/mkdocs.yml` names, in `extra.src_commit`.
    - Their code and rules live in src, and each imported page names its commit.
- **Resources catalog:** every resource in the cloud project `agentic-workflows`.
    - It is generated from the project by src's `infra/net/catalog`, with the read-only token, at the same src commit.
    - The site shows a copy taken when it was built.

The playbook names where each secret lives, and never holds one.

## Serve it

Run each command from the repository's root. Each one is safe to rerun.

1. **Make `.venv`** with the site's tools:

    ```sh
    uv sync
    ```

2. **Install the hooks,** gitleaks among them. Gitleaks itself needs `pkg install gitleaks`.

    ```sh
    .venv/bin/pre-commit install
    ```

3. **Import the infra pages** and their rendered diagrams, at the src commit the config names, into `imported/`. Git ignores that folder.

    ```sh
    rm -rf imported && mkdir imported && git -C ../src archive "$(sed -n 's/^  src_commit: //p' docs-site/mkdocs.yml)" infra | tar -x -C imported && find imported -type f ! -name '*.md' ! -name '*.svg' -delete
    ```

4. **Make the catalog again** with net's script at that commit, using the read-only token, and copy it into `imported/`:

    ```sh
    c=$(sed -n 's/^  src_commit: //p' docs-site/mkdocs.yml) && t=$(mktemp -d) && git -C ../src archive "$c" infra lib | tar -x -C "$t" && "$t/infra/net/catalog" "$t/infra/net/prod.conf" && cp ~/.local/share/agentic-workflows-prod/catalog.html imported/ && rm -rf "$t"
    ```

5. **Build the site** beside the repository. The build fails on any warning. The `-d` path resolves from the config's folder, so it is given in full.

    ```sh
    uv run mkdocs build --strict -f docs-site/mkdocs.yml -d "$(git rev-parse --show-toplevel)-site"
    ```

6. **Serve it** at <http://127.0.0.1:8000>:

    ```sh
    uv run mkdocs serve -f docs-site/mkdocs.yml
    ```

To silence the MkDocs 2.0 banners, export `NO_MKDOCS_2_WARNING=true DISABLE_MKDOCS_2_WARNING=true` first, as src does.

## Publish it

Since librarian moved into a sandbox, the user reads the playbook as files on the shared volume, rather than from a server. The copy is at `/shared/agentic-workflow/html/playbook/index.html` (LB-Q36, the user, 4 Dec 2026 21:21).

After each merge into `main`, and after each import, run this from the repository's root, after step 4:

```sh
uv run mkdocs build --strict -f docs-site/static.yml -d /shared/agentic-workflow/html/playbook
```

- **How it differs from step 5:** `docs-site/static.yml` is `mkdocs.yml` with two changes. Its links name each page's file, and its search runs without a server.
- **Its check:** `tools/file-links.py` reads every relative link and image on every page, and counts those whose file is missing.

    ```sh
    .venv/bin/python -I tools/file-links.py /shared/agentic-workflow/html/playbook
    ```

- **When the user sees it:** within about 10 s of the build, while their WireGuard peer and rclone mount are up.

## Writing here

- **The branch:** each writer works on a branch of its own, in its own worktree. The branch is named as agentic_workflow's rules.md rule 9 says: `<kind>/<id>-<slug>` for a work item in the tracker, and `<kind>/<slug>` otherwise.
- **A new page:** it needs a line in `docs-site/nav.md`, added in the same commit. The strict build fails on a page missing from the nav, and on a nav pattern that matches nothing.
- **The merge:** seat `librarian` merges into `main` with `git merge --no-ff`, once three things hold:
    - the strict build passes on the branch;
    - the user has read the change;
    - the lead has authorised the merge (rules.md rule 9), its merge-ready reads included.

## Librarian's checks

The checks live in `tools/`, outside the site. Run each Python one with `.venv/bin/python -I`.

- **`style-audit.py [--outline] <file.md>...`:** it finds the measurable failures of agentic_workflow's `writing.md` layout rules, and prints one line per finding. `style-audit-report.py` groups those lines by owner.
- **`words-only.py <old.md> <new.md>`:** it shows whether a style sweep kept the same words, in any order (LB-Q24 (a), LB-Q25).
- **`dash-in-p.py <file.md>...`:** it finds the lists that MkDocs breaks.
- **`sweep-check.sh <repo> <base> <head> <out dir>`:** it runs the three checks above on every `.md` file a branch changes.
- **`test/crawl.sh`:** it fetches every page the site lists, and every internal link and image on them, and counts the failures.
    - **When to run it:** after each build, against the site served by step 6:

        ```sh
        sh tools/test/crawl.sh http://127.0.0.1:8000 tools/test/pages
        ```

    - **`tools/test/pages`:** it lists the site's pages under `http://127.0.0.1:8000`, one per line. Add a line with each new page.
