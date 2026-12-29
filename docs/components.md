# Components

One contract for each shared part. See them working, in light and dark, in the [component examples](../examples/web/index.html). The CSS there is a reference to copy, not a package.

**Every control has:** rest, hover, pressed, focus and disabled. Those that wait also have working and failed. Disabled uses `muted` on `surface`, never opacity, and the reason is written nearby.

| Component | Use it for | Rules |
|---|---|---|
| Button | An action | One main button per area. Quiet for the rest. Danger only on the final confirmation. While working: "Saving…", same width, can't be pressed twice |
| Link | Going somewhere | Underlined inside text. Never for an action |
| Icon button | A well-known small action | A name and a tooltip. If the icon needs guessing, use words |
| Text field | Short text | Visible label. Help above, error below in words. A placeholder is only an example |
| Checkbox | Choosing several, or agreeing | Label is clickable. Never ticked beforehand for consent |
| Radio | One of two to five | All choices in view. Start with a sensible one |
| Switch | On or off, at once | Works the moment it moves. If it needs Save, use a checkbox |
| Select | One of six or more | The native one unless search is needed |
| Tabs | Views of the same thing | Arrows move, the address changes. Not for steps |
| Segmented control | Two to four ways to see one thing | Short words, one always chosen |
| Table | Comparing | Real `table` with headers. Numbers right-aligned. Scrolls sideways inside itself |
| Status pill | The state of something | A word on a soft fill, solid for a failure. Not clickable |
| Callout | Something to know here | Info, warning or problem, with an icon and a next step. One per area |
| Empty state | Nothing yet | Builder if it suits, one line, one action |
| Toast | A small result, or Undo | One at a time, 6 s, 10 s with Undo. Waits while pointed at. Never the only place for an error |
| Dialog | A short task or a yes | Native `dialog`. Title says the question. Escape cancels. Focus starts on the safe button |
| Drawer | Details beside a list | Doesn't replace a page. Has its own address |
| Menu | Extra actions | Verbs, danger last and apart. Arrows move, Escape closes |
| Progress | Work with a known length | A number as well as the bar |
| Loader | Work of unknown length | After 300 ms, with words. Keep the old content in view while refreshing |
| Approval card | A person's yes | See [P4](ux-spec.md#p4-approval-card) |

## Adding one

Two real screens need it, and no existing part fits. Then add: a row here, a working example in both themes, and a line in the [changelog](changelog.md).
