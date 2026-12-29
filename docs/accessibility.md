# Accessibility

The target is WCAG 2.2 AA, in light and in dark. These are the checks a person does. A tool can't prove them all.

## The floor

| Area | Rule |
|---|---|
| Contrast | Text 4.5:1. Icons, control edges and focus 3:1. `build-tokens.py` checks the token pairs |
| Keyboard | Every task works without a mouse. The order follows the screen |
| Focus | A 2 px ring, 3 px away, never hidden by a header or a pop-up |
| Layers | Opening moves focus in, Escape closes, closing returns it to where it was |
| Targets | 44 px by touch. 32 px is allowed in a dense desktop tool, never under 24 px |
| Names | An icon button has a name that says what it does. A field has a visible label |
| Errors | In words, beside the field, linked to it. Focus goes to the first one |
| Status | A word as well as a colour. A change is announced once, without moving focus |
| Zoom | Works at 200% text and at 320 px wide, without sideways scrolling. Tables and timelines may scroll |
| Motion | `prefers-reduced-motion` removes movement and stops loops |
| Dragging | Anything dragged can also be done with buttons or keys |
| Media | Captions for speech. Never plays sound on its own |
| Structure | One `h1`, headings in order, and `main`, `nav` and a skip link |

## Five-minute check

1. Put the mouse away. Do the main task with Tab, Enter, Space, arrows and Escape.
2. Switch between light and dark on every state.
3. Zoom to 200%, then make the window narrow.
4. Turn on reduced motion.
5. Turn on VoiceOver and listen to the main task once.

Write down what you did not check.
