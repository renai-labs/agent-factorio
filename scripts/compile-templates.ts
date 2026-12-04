import { isUtf8 } from "node:buffer"
import { lstat, readdir, readFile } from "node:fs/promises"
import { join, resolve } from "node:path"
import { parseArgs } from "node:util"
import yaml from "js-yaml"

const root = resolve(import.meta.dir, "..")
const ren = resolve(root, process.env.REN_REPO ?? "../ren")
const schema = join(ren, "packages/schema")
const { Schema, Struct } = await import(Bun.resolveSync("effect", schema))
const { Template } = await import(join(schema, "src/template.ts"))
const { Primitive } = await import(join(schema, "src/primitive.ts"))
const { InfraFolder } = await import(join(ren, "packages/cli/src/infra/folder.ts"))
const strict = { onExcessProperty: "error", errors: "all" } as const
const decodeSlug = Schema.decodeUnknownSync(Primitive.Slug)
const decodeListing = Schema.decodeUnknownSync(Template.Listing.mapFields((fields: typeof Template.Listing.fields) => ({
  ...Struct.omit(fields, ["body"]),
  useCases: Schema.optionalKey(Schema.Array(Primitive.Slug)),
})), strict)
const decodeTask = Schema.decodeUnknownSync(Schema.Struct({ title: Schema.NonEmptyString, agent: Primitive.Slug }), strict)
const decodePage = Schema.decodeUnknownSync(Schema.Struct({
  title: Primitive.Name,
  description: Schema.NonEmptyString,
  longDescription: Schema.optionalKey(Schema.NonEmptyString),
}), strict)

async function text(path: string) {
  const stat = await lstat(path)
  if (!stat.isFile() || stat.size > 1024 * 1024) throw new Error(`Expected a regular text file under 1 MiB: ${path}`)
  const data = await readFile(path)
  if (!isUtf8(data) || data.includes(0)) throw new Error(`Expected UTF-8 text: ${path}`)
  return data.toString("utf8")
}

const templates = []
const source = join(root, "templates")
for (const entry of (await readdir(source, { withFileTypes: true })).sort((a,b) => a.name.localeCompare(b.name))) {
  const slug = decodeSlug(entry.name)
  const dir = join(source, slug)
  if (!entry.isDirectory()) throw new Error(`Expected a template directory: ${slug}`)
  for (const child of await readdir(dir, { withFileTypes: true })) {
    if (!child.isDirectory() || !["space", "listing", "onboarding"].includes(child.name)) throw new Error(`Unexpected template entry: ${slug}/${child.name}`)
  }
  const listingDir = join(dir, "listing")
  const meta = decodeListing(yaml.safeLoad(await text(join(listingDir, "listing.yaml"))) ?? {})
  const page = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/u.exec(await text(join(listingDir, "page.mdx")))
  if (!page) throw new Error(`${slug}: page.mdx needs YAML frontmatter`)
  const header = decodePage(yaml.safeLoad(page[1] ?? ""))
  const result = await InfraFolder.template(join(dir, "space"))
  if (result.kind !== "template") throw new Error(`${slug}: ${JSON.stringify(result.problems)}`)
  const onboardingDir = join(dir, "onboarding")
  const onboarding: Record<string, unknown> = {}
  const tasks = await readdir(onboardingDir, { withFileTypes: true }).catch(() => [])
  for (const task of tasks.toSorted((a, b) => a.name.localeCompare(b.name))) {
    const name = /^([a-z0-9]+(?:-[a-z0-9]+)*)\.md$/u.exec(task.name)?.[1]
    if (!task.isFile() || !name) throw new Error(`${slug}: onboarding holds <task-slug>.md files only: ${task.name}`)
    const file = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/u.exec(await text(join(onboardingDir, task.name)))
    if (!file) throw new Error(`${slug}: onboarding/${task.name} needs YAML frontmatter`)
    onboarding[name] = { ...decodeTask(yaml.safeLoad(file[1] ?? "")), description: file[2]?.trim() ?? "" }
  }
  const groups = { ...meta.categories }
  if (meta.useCases?.length) groups.usecases = [...new Set([...(groups.usecases ?? []), ...meta.useCases])]
  const compiled = Schema.decodeUnknownSync(Template.Entry, strict)({
    slug,
    publisher: "ren",
    name: header.title,
    description: header.description,
    fragment: Schema.encodeSync(Template.Fragment)(result.fragment),
    listing: { body: [header.longDescription, page[2]?.trim()].filter(Boolean).join("\n\n") || null, categories: groups, examplePrompts: meta.examplePrompts },
    onboarding,
  })
  templates.push(Schema.encodeSync(Template.Entry)(compiled))
}
const args = parseArgs({ options: { out: {type: "string"} } })
if (args.values.out) await Bun.write(args.values.out, JSON.stringify({ templates }))
console.log(`ok: ${templates.length} templates`)
