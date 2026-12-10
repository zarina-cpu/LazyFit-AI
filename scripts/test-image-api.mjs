import { readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const env = await readFile(path.join(root, ".env"), "utf8");
const m = env.match(/GEMINI_API_KEY=(.+)/);
const key = m?.[1]?.replace(/^["']|["']$/g, "").trim();
if (!key) {
  console.error("no GEMINI_API_KEY");
  process.exit(1);
}

const models = ["gemini-3.1-flash-lite-image", "gemini-3.1-flash-image"];

for (const model of models) {
  const url = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${key}`;
  const body = {
    contents: [{ parts: [{ text: "Photo: woman on sofa, feet on floor, side view, realistic" }] }],
    generationConfig: { responseModalities: ["TEXT", "IMAGE"] },
  };
  const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const text = await res.text();
  console.log("\n", model, res.status, text.slice(0, 280));
}
