---
name: web-frontend
description: Design and build web pages, sites and app interfaces that look deliberate, work on a phone and are accessible. Use for a landing page, dashboard, component, form, layout, styling or visual redesign, and when a page looks generic or fails an accessibility check.
license: Apache-2.0 and MIT, see NOTICE.md
---

# Web frontend

If the project already has a design system, use its components, colours and spacing. Everything under "Direction" is for new or open-ended work.

## Direction, before code

1. Say what the page is for, who uses it, and the one thing they should do there.
2. Write a short plan: four to six named colours, one or two typefaces and their jobs, a scale for spacing, a layout sketch, and the one memorable thing.
3. Test it: would this plan suit any other product just as well? If so, change it until it wouldn't. Take ideas from the subject itself, its materials, its words and its real content.
4. Show Stephen the plan, or two or three different ones, when the look is open. What the brief asks for always wins.

These read as machine-made. Use one only when the brief calls for it: cream background with a serif and terracotta, near-black with one neon accent, purple gradients, every block a rounded card with the same soft shadow, small capitals above every heading, one word of the headline in another colour, 01/02/03 on things that aren't a sequence, and fade-up on every section.

Spend the boldness in one place and keep the rest quiet. Then take one thing away.

## Words

- Write from the user's side, in their words. "Notifications", not "webhook config".
- A button says what happens: "Save changes". It keeps the same name in the message that follows.
- An error says what went wrong and how to fix it. An empty screen says what to do first.
- Use real content. Placeholder text hides overflow and wrapping.

## Build

- Use the simplest thing that works. A static page doesn't need a framework.
- Real elements: `<button>` for actions, `<a>` for links, `<label>` on every input, headings in order. No clickable `<div>`.
- Build small pieces that combine, and keep fetching data apart from showing it.
- Keep state as close as possible: component, then parent, then URL for filters and pages, then a server cache for remote data. A global store comes last.
- Every view that loads data has four states: loading, empty, error and full. Build all four.
- Colours and spacing come from tokens, never one-off values.
- Watch CSS specificity. Two rules quietly cancelling each other is the usual cause of odd spacing.

## Accessible and responsive

Not optional, and not a later step. The full list is in `references/accessibility-checklist.md`. The minimum:

- Everything works with the keyboard alone, and focus is always visible
- Text contrast is at least 4.5:1, large text and controls 3:1, and colour is never the only signal
- Dialogs keep focus inside and return it on close. Prefer the native `<dialog>`
- Menus, tabs and comboboxes follow the WAI-ARIA Authoring Practices pattern, or use a tested library
- Motion respects `prefers-reduced-motion`
- Works at 320 pixels wide and at 200% zoom, with nothing scrolling sideways

## Look at it

Reading the code isn't checking the page. Run it and take screenshots at 320, 768, 1024 and 1440 pixels. Compare them with the plan, fix what is off, and look again. If you can't open a browser, say so instead of claiming it looks right.

## Done when

- [ ] Screenshots at each width, with real content, including a very long name
- [ ] Loading, empty and error states seen, not assumed
- [ ] The main task done with only the keyboard
- [ ] An automated accessibility check passes, for example axe, and its console is clean
