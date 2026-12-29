# Current rules

The short list that wins. When two pages disagree, follow this one. When a rule changes, change it here first and record why in [Decisions](decisions.md). IDs never change, so link to them.

**Order:** these rules, then [Decisions](decisions.md), then the detailed page.

## CR-SMALL Small first

Build the smallest thing that does the whole job. One main action per screen. Add a component, a setting or a page only when a real task needs it. Details: [Product rules](product-rules.md).

## CR-THEME Light, Dark and System

Light is the fallback. A saved choice wins. System follows the device only when the person picks it. Set the theme before the first paint. Details: [Theming](theming.md).

## CR-COLOUR Colours come from the tokens

Never type a colour value in a product. Blueprint does the work. Hard Hat yellow is one bold moment per layout. Never yellow or Brick text on Paper. Text is never see-through.

## CR-STATUS A status is a word

Every status has a word, with an optional icon, on its soft fill. Only a failure uses the solid `danger` fill. Colour never says it alone. Use the matching pairs in the [UI brand spec](ui-brand-spec.md#c-status-pills).

## CR-SHAPE Flat and calm

Controls 10 px, cards and windows 16 px, pills fully round. No shadows. A floating layer has an `outline` border and, when it blocks the page, a scrim.

## CR-TYPE Two families

Gilroy for everything. Unbounded for one short phrase per layout. Body text is 16 px and never under 14 px.

## CR-BUILDER Nobu, the builder

Use the logo and Nobu as supplied. One builder per screen. In the logo he is asleep. He never smiles, and his eyes are always single lines, in any drawing or animation. Each logo follows the [logo family](logo-family.md). It suits empty states, first run and success. Never put it beside an error, a payment, a deletion or an approval.

## CR-FOCUS Keyboard and touch

A visible 2 px focus ring on every control. Targets are at least 44 px by touch and 32 px by mouse in dense tools. Everything works with the keyboard. Details: [Accessibility](accessibility.md).

## CR-MOTION Short and useful

120, 180 or 240 ms. Move and fade only. Nothing waits for an animation. Reduced motion turns movement off. Details: [Motion](motion.md).

## CR-HONEST Say what is true

No invented numbers. Empty, loading, no match, offline, partly failed and failed are different states and look different. "Saved" appears only after it is saved.

## CR-AGENT A person decides

An agent may prepare anything. Anything public, paid or impossible to undo waits for a person's yes to that exact thing. Every agent action is recorded with its reason. Details: [Agents](product-rules.md#4-agents).

## CR-WORDS Plain words

British English, sentence case, short sentences, buttons that name their result. A joke when it goes well, never in an error. Details: [Voice and content](voice-and-content.md).

## CR-VERSION Every change to main has a version

`VERSION` goes up and the [changelog](changelog.md) says what changed. Details: [Delivery](delivery.md).
