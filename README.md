# agent-factorio
Every agent you love, open-source

Templates for [Ren](https://useren.ai). Each template adds agents, a factory, schedules, webhooks, channels, memory and custom skills to a Ren space. People browse them at `useren.ai/templates` and install one into a new space or a space they already have. An install only adds resources: it never changes what the space already has.

## Layout

```
templates/<slug>/
  space/                       native Ren space files: space.yaml, agents/, channels.yaml, schedules.yaml, webhooks.yaml, memory/
    memory/memory.md           one line that points to <template-slug>/memory.md; Ren gives it to every chat of a new space
    memory/<template-slug>/    the template's memory files, memory.md first; agents refer to them by this path
    apps/<slug>/               a custom app: app.yaml and skills/<slug>/SKILL.md, no MCPs or credentials
  listing/                     listing.yaml (categories, examplePrompts), page.mdx (title, description, body)
                               and an optional cover: cover.svg, .png, .jpg or .webp, under 2 MiB, 4:3
  onboarding/<slug>.md         a task for an agent: title and agent in frontmatter, then what to ask and how to apply it
  assets/<file>                optional large files a skill downloads at run time, up to 20 MiB each
```

Ren reads the whole catalog, every template's skills included, only up to 2 MiB, so a large file a skill needs, such as
a bundled tool, goes in `assets/`. The sync uploads it to `https://cdn.useren.ai/templates/assets/<slug>/<sha256>/<file>`
as a download (never served as a page). The template pins that sha256 in `space/`, and the skill checks it after
downloading; the compile script fails when an asset's sha256 is pinned nowhere.

A `cover.svg` is served as-is, so the compile script rejects one with a script, an `on*` attribute, `<foreignObject>`, `<iframe>`, `<embed>`, `<object>`, a `javascript:` URL, a DOCTYPE, or an `href`, `url()` or `@import` that points outside the file (only `#fragment` is allowed).

`space/` follows Ren's infra spec for one space, without its name. A template uses a Ren registry app by its slug in `space.yaml`'s `uses.apps`. Schedules start paused and webhooks start in listening mode. For optional GitHub automation, discover supported triggers with `channel_provider_list` during onboarding and enable them on the selected repository mapping.

An install changes nothing that an existing space has, so it adds no memory there, and it renames a skill whose name the organization already has. The compile script closes both gaps, the same way for every template:

- The first onboarding task gets a step that creates each missing memory file with `memory_write` in `create` mode. The files in `space/memory/<template-slug>/` are the only source.
- Each agent's instructions get a section, “How Ren installed you”: which tasks are the setup, where its memory comes from, and that a skill may have a number after its name. Do not repeat this in a template.

It also requires that a skill name is unique across all templates, and that `SKILL.md` names each file of its skill, or names a file that does: an agent sees the files only after it uses the skill's folder.

A template that needs a space of its own, such as `security-factory`, may keep its memory files at the root of `space/memory/`. Nothing adds those to an existing space.

The install creates each onboarding task for its agent. The first task's agent goes through them all, in order, in one chat: it asks the person each question and applies the answer. The website opens that chat after the install. Anywhere else, the person starts it with “@<agent name> set me up” in a new chat in the space.

## Compile

```sh
REN_REPO=../ren bun scripts/compile-templates.ts --out catalog.json
```

`scripts/compile-templates.ts` reads `templates/` into Ren's `Template.Batch` with Ren's own folder reader and checks it against `@ren/schema`. Pull requests run it against Ren's `main` (`validate.yml`).

## Sync

A push to `main` compiles the templates, uploads each cover to `templates/covers/<slug>-<hash>.<ext>` and replaces `templates/catalog.json` in Ren's assets bucket (`templates.yml`). Ren reads that file; each listing's `image` is its cover's URL on `cdn.useren.ai`. A changed cover gets a new name, so a cached old one never shows. A failed sync keeps the last good catalog. Removing a template removes its listing on the next sync, and leaves installed resources alone. Setup: `infra/aws/README.md`.
