# Nobody Builds UX spec

How screens behave: the layouts to choose from, the patterns inside them and the quality bar. Written for tools that run on a person's own computer or home network, often with an agent doing part of the work. It is general on purpose: each product keeps its own list of screens in its own repository.

## 1. Reusable layouts

Every screen uses exactly one. If none fits, change the screen before adding a layout.

| ID | Layout | Use it for | Made of |
|---|---|---|---|
| L1 | Today | The first screen | What needs you, what is next, what went wrong. Numbers come after |
| L2 | List | Many of one thing | Header, search and filters, rows or a table, paging |
| L3 | Detail | One thing | Back, name and status, main action, facts, its history |
| L4 | Settings | Choices | Short groups of rows, saved one by one or with one Save |
| L5 | Steps | Something done in order | Steps on the side, one step in view, Back and Next |
| L6 | Workspace | Making something | Big canvas, tools on one side, details on the other, timeline or log below |
| L7 | Centred card | One question | First run, choosing a person, permission |
| L8 | Public page | Visitors | Header, one promise, one action, proof, footer |

All except L7 and L8 sit in the app shell (P1).

## 2. Pattern catalogue

### P1 App shell

A sidebar with the logo, up to seven places and the person at the bottom. The current place is filled and has `aria-current="page"`. Under 900 px it becomes a row at the top that scrolls, or a menu button when there are more than five places. A page never has a second sidebar for navigation.

### P2 Page header

One `h1`, one line of help if needed, the main action on the right. Other actions go in a menu.

### P3 What needs you

A short list of things only a person can do, oldest first. Each says what, why and by when, with the action beside it. When it is empty, say so: "Nothing needs you."

### P4 Approval card

Shows exactly what will happen: the content as it will appear, where, when, the cost, who or what asked and why. Three actions: approve, change, refuse. Refusing asks for a reason but doesn't require one. If anything changes, the approval is gone and the card says so. The builder and jokes stay out.

### P5 Work in progress

For anything longer than two seconds: what is running, how far, how long it may take if known, and Stop. The person can leave and come back. The end is a clear result, never only a spinner that disappears.

### P6 Agent activity

A list of what the agent did, newest first: time, action in plain words, result, reason, cost. Raw output is one click deeper. While it works, its current step and Stop are always in view.

### P7 Rows and tables

Rows for things people recognise, tables for things people compare. One link opens the item. Actions at the end of the row, two at most, the rest in a menu. Selecting rows shows a bar that says how many.

### P8 Settings row

Label and one line of help on the left, the control on the right. Say what the default is and where the value came from, if several places can set it.

### P9 Form

One column, visible labels, help under the label. Check when the person leaves a field, and again on submit. Keep everything they typed after an error.

### P10 Empty, no match and first run

Empty names the first step. No match offers "Clear search". First run asks for the least possible, one question at a time, and every step but the needed ones can be skipped.

### P11 Undo or confirm

If it can be undone, do it and offer Undo for ten seconds. If it can't, ask first and name what is lost. Never both. Never offer Undo for something already sent out.

### P12 Danger zone

Deleting and disconnecting live at the bottom of Settings, apart from the rest. Each opens a confirmation. For something large, the person types its name.

### P13 Numbers

A number has a label, a unit and a time: "214 views, 7 days after posting". Compare it with something, or leave it out. No guessed numbers, and no chart with fewer than three points.

### P14 Search and commands

Search is one box at the top. A tool with many actions also opens a command list with ⌘K or Ctrl K. Every command there also exists somewhere on screen.

## 3. Navigation

- Order places by how often people go there. Settings are last.
- A place is named by a noun, an action by a verb.
- Every screen has an address, and Back works. Filters and tabs are part of it.
- Two levels at most: a place, and tabs inside it.
- Leaving with unsaved work asks once. Saving on its own is better.

## 4. Sizes

| Thing | Size |
|---|---|
| Spacing | 4, 8, 12, 16, 24, 32, 48 px |
| Sidebar | 240 px |
| Reading width | 720 px |
| Settings and forms | 640 px |
| Page edge | 24 px, 16 px on a phone |
| Controls | 44 px high, 32 px in a dense tool with a mouse |

Changes at 600 px and 900 px. Check 390, 768 and 1280.

## 5. UX quality bar

- [ ] One layout, one `h1`, one main action.
- [ ] Loading, empty, no match, error, offline and success are designed.
- [ ] A person new to it can say what the screen is for in ten seconds.
- [ ] Every status pairs colour with a word.
- [ ] Nothing leaves the device, costs money or is lost without a clear yes.
- [ ] Keyboard, 200% zoom, light, dark and reduced motion all work.
- [ ] No raw colours, invented numbers or internal words.
