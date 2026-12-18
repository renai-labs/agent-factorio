# Working in Paper

- **First:** call `get_guide` with `topic: "paper-mcp-instructions"` once per session and follow it. Then `get_basic_info` for the file's artboards, components and fonts, and `get_font_family_info` before the first typographic style.
- **Read the design system:** `get_tokens` for colour, spacing, radius and type tokens; the components listed by `get_basic_info`, with `get_jsx_component` to see how each is built; `get_screenshot`, `get_tree_summary` and `get_computed_styles` on existing screens to see how the product composes them. Record what you found in `spec-to-prototype/design-system.md`.
- **Create screens:** create an artboard per screen with `create_artboard` and add roughly one visual group per `write_jsx` call, composing the file's components through their props and slots and the file's tokens. Prefer `duplicate_nodes` with `update_styles`, `update_props` and `set_text_content` when a variant or state is a small change to an existing frame. Set artboard height to fit its content instead of guessing. Call `finish_working_on_nodes` when done.
- **Read a design for the prototype:** `export_jsx` for each approved artboard and `export_jsx_component` for components, `get_computed_styles` for exact values, `get_fill_image` for images, and `get_screenshot` for the reference image. Never read sizes or colours from a screenshot.
- **Comments:** `list_comment_threads` and `get_comment_thread` give the team's feedback on frames. Change thread status with `set_comment_thread_status` only if the owner allowed it.

Never show raw node IDs to the person. Ask for the file if memory has none; never create a new file without the owner's request.
