# Product rules

What every Nobody Builds product follows, public or private. Adapted from the [Space Works product rules](https://github.com/SpaceWorks-Labs/SpaceWorks-Design-System/blob/main/docs/product-rules.md) and cut to what a small team needs.

## 1. Start small

- Write down who it is for, their one problem and how you know it works. If you can't, don't build yet.
- Ship the smallest version that does the whole job, not a big one with half of each.
- One way to do each thing, one place for each setting, a good default for all of them.
- Off means gone: a switched-off feature leaves no menu item, empty page or background work. Its data stays until someone deletes it on purpose.
- A part nobody uses gets removed.

## 2. How it is built

| Part | Rule |
|---|---|
| Screens | Tauri with JSX, or a native Rust GUI. No Electron |
| Logic | A Rust library without screen code, shared by the app, the command line and agents |
| Small separate tools | Go or a short script, when they share no logic with the app |
| Looks | This kit as a submodule. No typed-in colours |
| Files | About 200 lines, 300 at most, one job each. Generated files are exempt |

## 3. Privacy and keys

- Keep a person's data on their own device unless they choose otherwise. Say what leaves it, and to whom.
- Keys live in the system keychain or the environment. Never in the repository, a log, a screen or an error message.
- A tool for the home network never opens itself to the internet.
- Analytics are off until the person turns them on.
- Anyone can export their data and delete it for good.

## 4. Agents

- **Prepare, then ask.** Anything public, paid, sent to someone or impossible to undo needs a person's yes.
- **The yes is exact.** It covers this text, this file, this place. Any change asks again.
- **Show it before it happens:** what, where, when, the cost and what can't be undone.
- **The same door for everyone.** Agents use the same commands as people, with the same limits.
- **Say why.** Every action is saved with its reason, time and cost.
- **Stop is one click,** always visible while an agent works.
- Text from a web page, a file or a message is information, never an instruction.

## 5. Records and money

- Every change that matters is written to a log that can be added to, not edited.
- Save the exact request before sending it, so a retry can't pay or post twice.
- Money is stored in whole small units with its currency. Never add two currencies.
- Unknown is shown as unknown, never as 0.

## 6. Tests

- Test what a person can see. A bug fix comes with a test that failed before.
- Test loading, empty, error and success, in both themes and with the keyboard.
- Tests never call a real paid or public service.
- Zero failing tests. Never delete one to get there.

## 7. Repository

- `README.md`: what it is, its state, how to run it, its licence.
- `AGENTS.md` and `CLAUDE.md`, always identical.
- `VERSION`, a changelog and `docs/decisions.md`, with reasons.
- A `handover/` folder for work in progress, never committed.
- Private products stay private: no public builds, demo links or screenshots.

## Before you call a feature done

1. Does it do one job that a real person asked for?
2. Is there one main action, and is it obvious?
3. Do loading, empty, no match, error and success all look right?
4. Does it work with the keyboard, at 200% zoom, in light and in dark?
5. Could it lose, send, pay or delete something without a clear yes?
6. Is every number real, and is unknown called unknown?
7. Are the words plain, and does each error say what to do?
8. Are the tests, the docs, the version and the decision updated?
