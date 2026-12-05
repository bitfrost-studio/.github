# Contributing

BitFrost Studio is a small team of two, so these rules are mostly a reminder for ourselves.

---

## Workflow

1. Create a branch from `dev`, named after what it does, e.g. `feature/inventory` or `fix/jump-height`
2. Commit in small steps with clear messages
3. Open a pull request into `dev` and fill in the template
4. The other person reviews and approves, then the pull request is merged

`dev` is the default branch, `main` is the release branch. To release, open a pull request from `dev` into `main`.

`dev` and `main` are protected. Nobody pushes to them directly.

---

## Commit messages

We use [Conventional Commits](https://www.conventionalcommits.org). Format: `type(scope): short description`, lowercase, imperative, no period at the end. The scope is optional.

| Type | Use for | Example |
| --- | --- | --- |
| `feat` | A new feature | `feat: add double jump` |
| `fix` | A bug fix | `fix: stop player clipping through walls` |
| `docs` | Documentation only | `docs: update controls in README` |
| `style` | Formatting, no code change | `style: format PlayerController` |
| `refactor` | Code change that neither fixes a bug nor adds a feature | `refactor: split inventory into components` |
| `perf` | Performance improvement | `perf: pool enemy projectiles` |
| `test` | Adding or fixing tests | `test: cover damage calculation` |
| `build` | Build system or dependencies | `build: add Cinemachine package` |
| `ci` | GitHub Actions and other CI | `ci: cache Library folder in build workflow` |
| `chore` | Maintenance that fits nowhere else | `chore: bump Unity version` |
| `revert` | Undo an earlier commit | `revert: feat: add double jump` |

With a scope:

```
feat(ui): add pause menu
fix(audio): stop music restarting on scene load
```

A change that breaks existing saves, settings or APIs gets a `!` after the type and a footer:

```
feat(save)!: switch save files to JSON

BREAKING CHANGE: old binary save files can no longer be loaded
```

Longer explanations go into the body, separated from the subject by a blank line. Reference issues in the footer, e.g. `Closes #12`.

---

## Large files

Images, models, audio and video go through Git LFS. Run `git lfs install` once per machine. The `.gitattributes` in each game repository decides which files use LFS.

---

## Issues

Use the bug report or feature request template. Keep one problem or idea per issue.
