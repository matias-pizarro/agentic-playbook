# Site nav

The plugin mkdocs-literate-nav reads this page to build the site's menu. This page holds no other list, since the plugin reads a list as the menu.

Paths are relative to the repository's root. Every Markdown file outside the excluded folders needs a place here.

The sections Architecture, Processes and Technical details go after the Glossary. Each writer adds its lines with its first page, because a pattern that matches no file fails the strict build.

- [Home](README.md)
- [Glossary](GLOSSARY.md)
- Architecture
    - [Overview](docs/architecture/overview.md)
    - [Standards](docs/architecture/standards.md)
    - [Request journeys](docs/architecture/request-journeys.md)
- Processes
    - [Deploying a component](docs/processes/deploy-a-component.md)
    - [Changing a standard](docs/processes/change-a-standard.md)
    - [Work items in Vikunja](docs/processes/work-items-in-vikunja.md)
    - [Setting up the ACME validation zone](docs/processes/acme-validation-zone.md)
- [Resources catalog](catalog.md)
- Infrastructure (from src)
    - imported/infra/*.md
    - imported/infra/*/
- Issue tracker
    - [Backlog](.scratch/backlog.md)
    - .scratch/*/
