# Documentation

This docs folder follows [Diataxis](https://diataxis.fr/): **tutorials** teach a whole task from start to finish, **how-to** contains steps for a task, **reference** contains facts to look up, and **explanation** contains why and how the project fits together. Each folder has an `index.md` with a summary and index of its contents.

## Where things live

- Development guides -> [how-to/development.md](how-to/development.md)
- Glossary -> [reference/glossary.md](reference/glossary.md)
- Documentation rules -> [reference/documentation-rules.md](reference/documentation-rules.md)
- Architecture overview -> [explanation/architecture.md](explanation/architecture.md)
- ADRs -> [explanation/decisions/index.md](explanation/decisions/index.md)

## Adding a new document

Put it in the folder that matches its single purpose and add it to that folder's `index.md`:

- A whole task taught from start to finish -> `tutorials/`
- Steps to complete a task -> `how-to/`
- Facts to look up (commands, hooks, thresholds, terms) -> `reference/`
- Why and how things fit together (architecture, decisions) -> `explanation/`
