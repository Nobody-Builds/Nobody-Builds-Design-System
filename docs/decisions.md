# Decisions

Why things are the way they are. Newest first. A decision is never deleted: a later one replaces it and both stay. **Owner** means the owner chose it. **Default** means it was filled in to close a gap, and the owner can change it.

| ID | Decision | By | Status |
|---|---|---|---|
| NB-20 | Nobu has single-line eyes in every emotion | Owner | Current |
| NB-19 | Three logos set the palette | Owner | Current |
| NB-18 | The builder is called Nobu | Owner | Current |
| NB-17 | The builder never smiles | Owner | Current |
| NB-16 | Gilroy stays the main typeface | Owner | Current |
| NB-15 | The site stays on GitHub Pages | Default | Current |
| NB-14 | Rules here are general and name no private product | Owner | Current |
| NB-13 | Motion: three speeds and three curves | Default | Current |
| NB-12 | Charts use the five bright brand colours with an edge | Default | Current |
| NB-11 | One page of components, not one page each | Default | Current |
| NB-10 | Apps use Tauri with JSX, or a native Rust GUI | Owner | Current |
| NB-9 | A person approves what an agent sends out | Owner | Current |
| NB-8 | Versions, a changelog and checks, as in Space Works | Owner | Current |
| NB-7 | Renamed to Nobody-Builds-Design-System | Owner | Current |
| NB-6 | No shadows | Default | Current |
| NB-5 | Dark mode is navy, not black | Default | Current |
| NB-4 | Blueprint does the work, Hard Hat is the bold moment | Default | Current |
| NB-3 | Colours come from the builder drawing | Owner | Current |
| NB-2 | The builder, asleep on a wall, is logo and mascot | Owner | Current |
| NB-1 | Same folders and token names as Space Works | Owner | Current |

## 30 December 2026

### NB-20 Nobu has single-line eyes in every emotion

**Why:** the owner's choice. The lines are what makes him the builder in the logo. Feeling comes from their curve, tilt and height, and from how he moves. See [Nobu](nobu.md).

### NB-19 Three logos set the palette

**Why:** the owner wants one family. The organisation's logo and two product logos show the same builder on a different thing. The organisation's colour values are the standard, and older logos are retired. See [Logo family](logo-family.md).

### NB-18 The builder is called Nobu

**Why:** the owner's choice. Use the name when talking about the character. The logo is still "the builder" or "the symbol".

### NB-17 The builder never smiles

**Why:** the owner doesn't use smiling faces in logos. The first vector version had a small smile line that the organisation's picture doesn't have. It is gone from the four masters, and every file is rebuilt from them.

## 29 December 2026

### NB-16 Gilroy stays the main typeface

**Why:** the owner wants it, for internal use. Space Works changed to Outfit for most text, so the two kits now differ here. Gilroy is not an open-source font: see `fonts/README.md` before using the files in another project.

### NB-15 The site stays on GitHub Pages

**Why:** it works, costs nothing and needs no keys. Space Works moved to Cloudflare for its own domain. Do the same if Nobody Builds gets one.

### NB-14 Rules here are general and name no private product

**Why:** this repository is public and some products are not. Write "a tool" and keep a product's screens, numbers and plans in its own repository.

### NB-13 Motion: three speeds and three curves

**Why:** without shared values, every screen invents its own. The values are the ones Space Works tested, so the two feel related.

### NB-12 Charts use the five bright brand colours with an edge

**Why:** the bright colours alone don't reach 3:1 against the page. A Night Shift edge in light mode and a Paper edge in dark mode do, so the colours can stay bright and equal in both themes.

### NB-11 One page of components, not one page each

**Why:** Space Works has 19 pages of about 125 lines each. A small team reads one page. Split a component out only when it outgrows its section.

### NB-10 Apps use Tauri with JSX, or a native Rust GUI

**Why:** small, fast apps with the real work in Rust. Tauri uses the CSS tokens directly, a native GUI uses `tokens.json`. No Electron.

### NB-9 A person approves what an agent sends out

**Why:** a wrong draft costs a minute. A wrong post, payment or deletion can't be taken back.

### NB-8 Versions, a changelog and checks, as in Space Works

**Why:** products copy this kit. Without a number, nobody can say which one they have or go back to it. The first numbered version is 1.0.0.

### NB-7 Renamed to Nobody-Builds-Design-System

**Why:** the same pattern as SpaceWorks-Design-System. GitHub forwards old repository links and clones. It does not forward the old site address.

## 25 December 2026

### NB-6 No shadows

**Why:** flat surfaces match the drawing. Borders and fills separate layers.

### NB-5 Dark mode is navy, not black

**Why:** Night Shift is the field of the logo. Space Works uses neutral black, because a green-tinted dark page looked wrong there.

### NB-4 Blueprint does the work, Hard Hat is the bold moment

**Why:** yellow is louder once than on every button.

### NB-3 Colours come from the builder drawing

**Why:** one source for the whole palette. Green and red are extra, because a status needs them.

### NB-2 The builder, asleep on a wall, is logo and mascot

**Why:** it is the joke in the name. The bricks show that the work has started.

## 25 October 2026

### NB-1 Same folders and token names as Space Works

**Why:** a project can change kits without changing code. Motion names differ by prefix, `nb` instead of `sw`.

## Still open

Only the owner can answer this:

- Whether Nobu gets more poses, and an outfit for each product.

## Add one

Take the next number, put it at the top, and give the reason. If nobody knows the reason, write "Reason not recorded".
