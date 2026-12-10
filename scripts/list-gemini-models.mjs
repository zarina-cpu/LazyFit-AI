import { readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const env = await readFile(path.join(root, ".env"), "utf8");
const key = env.match(/GEMINI_API_KEY=(.+)/)?.[1]?.replace(/^["']|["']$/g, "").trim();
const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models?key=${key}`);
const data = await res.json();
const names = (data.models || [])
  .filter((m) => /image|imagen|flash.*image/i.test(m.name))
  .map((m) => m.name + " -> " + (m.supportedGenerationMethods || []).join(","));
console.log(names.join("\n"));
