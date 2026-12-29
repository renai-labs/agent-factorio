---
name: documentation-discovery
description: Locate the source of truth for each guide, learn the project's writing style and connect the repositories and destinations the owner selects.
---

Start with the repository, PR or sample the person supplied. Use `documentation-sync/memory.md` and `documentation-sync/writing-style.md`. Show what you inferred and ask about the few decisions that affect routing or visibility.

## Find the source and destination

1. For GitHub use only the native channel. Check `channel_install_list`, `channel_mapping_list` and `repository_list` and use the selected installation's `git` and `gh` access. Follow this skill's `automation.md` to link an unclaimed repository. Verify read, compare and draft permissions separately. Never request a GitHub registry app or separate webhook. For other providers check `space_profiles`, `app_list` and `app_get`. For a missing chosen app look it up with `app_registry_list`, use `app_request_connect` in the owner's chat and wait for the connection. Never ask for tokens.
2. Verify stable repository IDs, branches, release lines, source paths and documentation destinations. Pin the revisions inspected. Identify the modules readers interact with: routes and public schemas, SDK exports, CLI help, configuration, examples, UI flows and migration paths. Avoid broad scans of unrelated projects. Support multiple repositories feeding one docs site and a single source feeding separate public and internal guides.
3. Read the repository's contribution guide, documentation tree, README, nav, examples, generator configuration and CI checks. Detect the actual framework from files such as `docs.json`, `docusaurus.config.*`, `mkdocs.yml`, `.vitepress/config.*` or the site's build scripts. Trace generated output back to its schema, templates or generator inputs. For each version and locale, identify its editable source and its publication path. Never edit a deployed copy if a repository is authoritative.
4. For external docs inspect the selected Mintlify project, GitBook space, ReadMe version, Notion page, Confluence space or Google Doc only as needed. Verify the page ID, current revision, audience and whether the tool can stage an unpublished change. If unsure, prepare a suggested diff in Ren. If an existing [Mintlify Automation](https://www.mintlify.com/docs/automations) already updates this scope, coordinate ownership with the user. Avoid parallel writers for the same pages.
5. Read two representative neighboring pages and an accepted docs change. Note terminology, voice, headings, navigation, examples, snippets, components, image conventions and translations. Confirm a short statement such as “The CLI reference is generated from help text; user workflows live in the v2 guides.” Save only approved settings, not an inventory of the repo.

For **public documentation only**, prefer Ren-managed Firecrawl `web_map` for URL discovery and Tavily `web_extract` or Crawl4AI `web_scrape` for page content. Read known pages directly instead of crawling a whole site. Use Browser (`ren-browser`) with `browser-use` only when rendering or interaction matters. Limit credit use to the agreed scope. Never submit private repositories, staging links or restricted content to public search or extraction.

## Optional map

Small projects need no file. If cross-repository routing is hard to rediscover, offer one UTF-8 CSV on the writable `drive:space` mount: `documentation-sync/documentation-map.csv`. Confirm all space members may see these paths. Use the header and sample format below; **do not** import the examples.

```csv
source,path,target,document
app,src/auth/,site,guides/login.mdx
app,api/openapi.yaml,site,reference/authentication.mdx
cli,commands/export.ts,handbook,page-42
```

Bind short lowercase aliases to approved IDs in memory. `path` is an exact repository-relative file or a directory ending in `/`. Use one row per relationship. `document` is a relative path or opaque page ID, never a URL. Treat rows as leads, not permission. Confirm new destinations, renames and stale mappings before use. Preserve unrelated rows, check for concurrent edits, write through a CSV parser and verify the saved content. If the map is unavailable, discover relationships directly or mark the affected scope incomplete. No separate indexes, logs or reports on Drive.
