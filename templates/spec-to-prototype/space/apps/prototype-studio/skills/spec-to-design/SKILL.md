---
name: spec-to-design
description: Turn a written spec, request or ticket into static screens in the team's Figma or Paper file, built from their design system, with genuinely different variants of the key screens for the team to iterate on.
---

Read `spec-to-prototype/memory.md` for the design tool, file and page, and `spec-to-prototype/design-system.md` for the system. Use `figma.md` or `paper.md` for the tool's exact steps.

## 1. Understand the spec

Read the whole source: pasted text, a document, a ticket and its comments, or linked pages through approved tools. Write a short brief before designing:

- **Who and why:** the user, their goal and the outcome the feature must produce.
- **Flows:** each path as steps, starting where the user enters and ending where they succeed or give up.
- **Screens and states:** every screen the flows need, and for each the states that matter: empty, loading, filled, error, success, permission denied, and long or unusual content.
- **Rules:** validation, limits, permissions and copy the spec states.
- **Open questions:** what the spec does not say, each with the assumption you will design with.

Show the brief and ask only the questions whose answer would change the screens. Never fill gaps with invented features. If the request names a familiar pattern you have not designed before, load `ui-research` from the Emil Kowalski Design Skills app and look at how strong products solve it first.

## 2. Design with their system

Work in the agreed file and page, never in a new file unless the owner asks. Before placing anything, collect the system with the tool's steps: components and their variants, variables or tokens for colour, spacing, radius and type, text and effect styles, fonts, and existing screens that show how the product composes them.

Build every screen from those components and tokens. Reuse an existing screen's layout and navigation when the new feature lives inside it. Do not hard-code a colour, size or font the system defines, and do not create components the system already has. If the system lacks something, use the closest existing pieces, mark the frame `Gap: <what is missing>`, and list it for the owner instead of inventing a new style.

Use realistic, product-shaped content: plausible names, numbers and copy in the product's voice. No lorem ipsum. Name frames by flow, screen and state, such as `Checkout / Payment / Error`, and lay them out left to right in flow order with a short label for each.

## 3. Variants

Load `prototype` from the Emil Kowalski Design Skills app and apply its divergence rules to the screen or component that carries the most design risk, usually the one the spec is least specific about. Default to 3 variants, at most 5. Before drawing, name each variant and its axis, such as layout, density, hierarchy or interaction model, so no two differ only in colour or copy. Every variant uses the same design system and covers the same states. Place variants side by side in a section named `Variants: <screen>`, each labelled with its name, axis, when it is the right choice and its cost. Do not pick a favourite unless asked, and then give a reason from the product and its users.

Keep screens outside the explored piece as one version, so the variants are easy to compare.

## 4. Check and hand over

Take screenshots of the screens and variants with the tool and check them against the brief: every flow step and state exists, the system was used, text fits, and nothing overlaps or clips. Fix what you find. Then share the file link, the list of screens, the variants table, gaps in the system and open questions, and ask which variant to take forward or what to change.

## 5. Iterate

When the person asks for changes, or leaves comments in the file, read them, apply them in the same frames and say what changed. Resolve or reply to comment threads only if the owner allowed it. Turn repeated corrections into rules with `learn-taste`, recorded in `spec-to-prototype/design-system.md`. When the person approves the screens, record the approved frames in `spec-to-prototype/prototypes.md` and continue with `design-to-prototype`.
