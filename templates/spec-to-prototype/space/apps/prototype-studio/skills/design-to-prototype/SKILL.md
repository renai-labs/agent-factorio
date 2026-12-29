---
name: design-to-prototype
description: Build an interactive, clickable prototype from approved Figma or Paper screens, matching the team's design system, with open variants behind a picker, and publish or update it as a Ren artifact.
---

Start from approved frames recorded in `spec-to-prototype/prototypes.md`, or from a Figma or Paper design the person pointed to. Read `spec-to-prototype/design-system.md`. Use `spec-to-design/figma.md` or `spec-to-design/paper.md` to read the design.

## 1. Read the design exactly

For every screen and state: the layout and hierarchy, components, text, images and icons, and the exact token values (colour, type, spacing, radius, shadow) from the tool, never estimated from a screenshot. Collect each frame's screenshot as the reference. Map the flow: which control leads where, from the design's prototype links when they exist, otherwise from the spec. List anything the design leaves undefined, such as a hover, focus or error state, and design it from the system rather than inventing a new style.

## 2. Build it

Work in a folder inside the workspace, never `/tmp`. Check which tools exist (`node -v`, `npm -v`) before choosing.

- Build a small single-page app with real navigation between screens (hash or history routing), working controls, form validation from the spec, and the empty, loading, error and success states, using realistic sample data held in the page. Seed a deterministic delay where a loading state needs to be seen.
- Encode the design system as CSS variables or a theme from the exact token values, and build each repeated element as one component, named as in the design file. Load the design's fonts as files in the artifact. Export images and icons from the tool; never hotlink design-tool URLs.
- No real backend, network calls, analytics or credentials. Persist demo state in `localStorage` only if the flow needs it. Mark assumed behaviour with a small, consistent note, and keep the person's data out unless they supplied it for the prototype.
- If variants are still open, load `prototype` from the Emil Kowalski Design Skills app and follow its harness: one variant at a time, full size, in realistic context, behind its picker copied verbatim from its `PICKER.md`, with instant switching. Once a variant is chosen, the picker goes away in the next update.
- For motion, load `emil-design-eng` and `animate`; use `choreograph` for elements that move together, `gestures` and `mobile-native` for touch flows, and respect reduced motion. Use the design's transitions when it defines them.

Build static output (for example `npm run build` to `dist/`) and publish that folder, with `index.html` as the entry.

## 3. Check before publishing

Serve the build on loopback in the sandbox (for example `npx serve -l 4173 dist` or `python3 -m http.server 4173 -d dist`) and drive it with `agent-browser` in a fresh named session: open each screen at desktop and phone widths, click through every flow, trigger each state, and take screenshots. Compare each with its design screenshot and fix differences in layout, spacing, type, colour and copy. Run `break-ui` with long and unusual content, `fix-layout-shift`, and `interrupt-ui` on animations, then `review-animations`. Check the console has no errors and every control does something. Close the browser session and stop the server.

## 4. Publish or update

The first time, publish the folder with `tools.ren.artifact_create` (`title` from the feature, `directory` the build folder). For every later change use `tools.ren.artifact_update` on the same artifact with `baseDeploymentId` from your last create, update or read, so the link never changes; if Ren says the artifact changed, read it with `artifact_read` into a new folder and reapply. Publishing is asynchronous: share the link only when Ren reports it ready, and report a failure as it is.

Record in `spec-to-prototype/prototypes.md`: the source (spec or design file and frames), the variants and which was chosen, the artifact ID, URL and last deployment ID, and the date. Then share the link with a one-line guide to the flows, the variants table if any, what is assumed, and what is still open. When the design file changes later, rebuild from it and update the same artifact.
