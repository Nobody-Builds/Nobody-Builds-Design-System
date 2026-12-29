# Delivery: checks, versions and releases

The Space Works way, cut to one site and one kit.

## Versions

The number is in `VERSION`, as MAJOR.MINOR.PATCH, in `site/package.json` and in the `README.md`.

| Change | Raise |
|---|---|
| A token is removed, renamed or means something else. A rule changes so that existing screens break it | Major |
| A new token, component, page or rule | Minor |
| A fix to a value, text, link or example | Patch |

A new palette is never a patch, even if the names stay.

## What happens

```text
pull request ─▶ checks ─▶ site build
push to main ─▶ checks ─▶ site build ─▶ GitHub Pages, and tag vX.Y.Z with a GitHub release
```

| Check | Stops when |
|---|---|
| Version | `VERSION`, `site/package.json` and the changelog disagree, or the change doesn't raise it |
| Tokens | The files differ from what `build-tokens.py` writes, or a colour pair fails |
| Guides | `AGENTS.md` and `CLAUDE.md` differ |
| Links | A link between files is broken, in the repository or on the site |
| Colours | An example uses a typed-in colour |
| Security | A dependency has a known serious problem. Runs on every change and every Monday |

Run the same thing before pushing:

```bash
python3 scripts/check.py && (cd site && npm ci && npm run build)
```

## Release

1. Raise `VERSION` and `site/package.json`.
2. Change it in the `README.md` and add the entry to the [changelog](changelog.md), and a decision if a rule changed.
3. Push to `main`. The workflow makes the tag and the release. Nobody makes them by hand.

## In a product

Products use the kit as a submodule, fixed to one commit. Update it on purpose, read the changelog, and look at the screens in both themes:

```bash
git -C design fetch --tags && git -C design checkout v1.0.0
```

## The same for products

`VERSION`, a changelog, checks on every change, releases made by the workflow, the least permissions, and keys only in GitHub secrets. A private product's releases stay private.
