// Запускает @modelcontextprotocol/server-github по stdio.
// Читает GITHUB_ACCESS_TOKEN из .env в корне проекта и передаёт серверу
// как GITHUB_PERSONAL_ACCESS_TOKEN (имя, которое ожидает сервер).
import { readFileSync } from "node:fs";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
let token = process.env.GITHUB_ACCESS_TOKEN || "";

try {
  for (const line of readFileSync(join(root, ".env"), "utf8").split(/\r?\n/)) {
    const m = line.match(/^\s*GITHUB_ACCESS_TOKEN\s*=\s*(.*)\s*$/);
    if (m) token = m[1].replace(/^["']|["']$/g, "").trim() || token;
  }
} catch {}

if (!token) {
  console.error("GITHUB_ACCESS_TOKEN не найден в .env — добавьте его и перезапустите MCP-сервер.");
  process.exit(1);
}

const child = spawn("npx", ["-y", "@modelcontextprotocol/server-github"], {
  stdio: "inherit",
  shell: process.platform === "win32",
  env: { ...process.env, GITHUB_PERSONAL_ACCESS_TOKEN: token },
});
child.on("exit", (code) => process.exit(code ?? 0));
