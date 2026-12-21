// Run in this chat’s workspace. Keep each config and its evidence in a private child directory.
import { existsSync, mkdtempSync, statSync, writeFileSync } from "node:fs"
import { readFile } from "node:fs/promises"

function invalid() {
  console.error("Invalid start URL, private directory or QA credentials")
  process.exit(1)
}

const start = URL.parse(process.argv[2])
if (!start || start.username || start.password || start.search || start.hash) invalid()
if (start.protocol !== "https:" && !(start.protocol === "http:" && start.hostname === "127.0.0.1")) invalid()

const config = {}
const mode = process.argv[3]
if (mode !== "public" && mode !== "qa") invalid()
if (existsSync("qa.json") !== (mode === "qa")) invalid()
if (mode === "qa") {
  if ((statSync(".").mode | statSync("qa.json").mode) & 0o077) invalid()
  const qa = await readFile("qa.json", "utf8").then(JSON.parse).catch(invalid)
  if (qa?.origin !== start.origin || typeof qa.username !== "string" || !qa.username ||
      typeof qa.password !== "string" || !qa.password) invalid()
  config.credentials = { qa: { username: qa.username, password: qa.password } }
}

const source = `import { web } from "/home/user/.local/share/ren-e2e/node_modules/@e2e-dev/web/dist/index.js"
export default { targets: [{ engine: web(), app: { url: ${JSON.stringify(start.href)} } }], ...${JSON.stringify(config)} }
`
const directory = mkdtempSync(process.cwd() + "/hunt-")
const path = directory + "/e2e.config.ts"
writeFileSync(path, source, { mode: 0o600, flag: "wx" })
console.log(path)
