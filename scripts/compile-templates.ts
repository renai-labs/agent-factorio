import { isUtf8 } from "node:buffer"
import { createHash } from "node:crypto"
import { lstat, mkdir, readdir, readFile, writeFile } from "node:fs/promises"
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
  ...Struct.omit(fields, ["body", "image"]),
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

const coverTypes = ["png", "jpg", "webp", "svg"]
// The website serves covers as-is, so a cover.svg may hold no script and reference nothing outside itself.
const svgRules: [RegExp, string][] = [
  [/<script\b/iu, "it has a <script> element"],
  [/\son[a-z]+\s*=/iu, "it has an on* event-handler attribute"],
  [/<foreignObject\b/iu, "it has a <foreignObject> element"],
  [/<(?:iframe|embed|object)\b/iu, "it has an <iframe>, <embed> or <object> element"],
  [/javascript:/iu, "it has a javascript: URL"],
  [/<!(?:DOCTYPE|ENTITY)\b/iu, "it has a DOCTYPE or ENTITY declaration"],
  [/\bhref\s*=\s*(?!["']\s*#)/iu, "an href or xlink:href points outside the file (only #fragment is allowed)"],
  [/\battributeName\s*=\s*["']\s*(?:xlink:)?href\b/iu, "it animates an href"],
  [/\burl\s*\(\s*(?!["']?\s*#)/iu, "a CSS url() points outside the file (only #fragment is allowed)"],
  [/@import\b/iu, "it has a CSS @import"],
]
const assets = (process.env.TEMPLATE_ASSETS_URL ?? "https://cdn.useren.ai").replace(/\/+$/u, "")
const args = parseArgs({ options: { out: { type: "string" }, covers: { type: "string" } } })

async function cover(slug: string, listingDir: string) {
  const files = (await readdir(listingDir)).filter((name) => name.startsWith("cover."))
  if (files.length > 1) throw new Error(`${slug}: listing holds one cover, found ${files.join(", ")}`)
  const name = files[0]
  if (!name) return undefined
  const extension = name.slice("cover.".length)
  if (!coverTypes.includes(extension)) throw new Error(`${slug}: a cover is ${coverTypes.map((type) => `cover.${type}`).join(", ")}`)
  const path = join(listingDir, name)
  const stat = await lstat(path)
  if (!stat.isFile() || stat.size > 2 * 1024 * 1024) throw new Error(`${slug}: ${name} must be a regular file under 2 MiB`)
  const data = await readFile(path)
  if (extension === "svg") {
    if (!isUtf8(data)) throw new Error(`${slug}: cover.svg must be UTF-8`)
    const svg = data.toString("utf8")
    const unsafe = svgRules.find((rule) => rule[0].test(svg))
    if (unsafe) throw new Error(`${slug}: cover.svg is unsafe to serve: ${unsafe[1]}`)
  }
  const file = `${slug}-${createHash("sha256").update(data).digest("hex").slice(0, 12)}.${extension}`
  if (args.values.covers) {
    await mkdir(args.values.covers, { recursive: true })
    await writeFile(join(args.values.covers, file), data)
  }
  return `${assets}/templates/covers/${file}`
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
  for (const name of await readdir(listingDir)) {
    if (!["listing.yaml", "page.mdx"].includes(name) && !name.startsWith("cover.")) throw new Error(`Unexpected listing file: ${slug}/listing/${name}`)
  }
  const image = await cover(slug, listingDir)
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
    listing: {
      body: [header.longDescription, page[2]?.trim()].filter(Boolean).join("\n\n") || null,
      categories: groups,
      examplePrompts: meta.examplePrompts,
      ...(image && { image }),
    },
    onboarding,
  })
  templates.push(Schema.encodeSync(Template.Entry)(compiled))
}
if (args.values.out) await Bun.write(args.values.out, JSON.stringify({ templates }))
console.log(`ok: ${templates.length} templates`)
