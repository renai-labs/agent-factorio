# Working in Figma

Use the Figma app's own skills and tools, as the app actually lists them; load the skill before calling the tool it governs.

- **Session:** once the file key is known, call `create_session` with it and a short task description, and pass the returned ID to the file tools for the rest of the task.
- **Read the design system:** `search_design_system` first, then `get_libraries` and any `get_library_guidelines`, to find components, variables, styles and usage rules to reuse. `get_metadata` and `get_screenshot` show existing screens. Record what you found in `spec-to-prototype/design-system.md`.
- **Create screens:** load the app's `figma-use` skill before every `use_figma` call, and follow `figma-generate-design` to assemble screens from library components and variables. Never draw a component from scratch when the library has it.
- **Read a design for the prototype:** load `figma-design-to-code`, then `get_design_context` on each approved frame, with `get_screenshot` for the reference image and `get_variable_defs` for token values. `get_interaction_context` gives the frames' prototype links and `get_motion_context` their transitions; use them for the prototype's navigation and motion. Its output is a reference to adapt, not final code.
- **Comments and edits:** `get_comments` gives the team's feedback; re-read changed frames with `get_metadata` and `get_screenshot`. Resolve a comment with `set_comment_resolved_state` only if the owner allowed it.
- **Feedback:** if a Figma tool returned something you had to work around, call `send_feedback` once with what happened and what worked.

Ask for the file link if memory has none. Never create a new file, page or library without the owner's request.
