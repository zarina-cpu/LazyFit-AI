import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const { detectExerciseMotion } = await import(pathToFileURL(path.join(root, "lib/exerciseMotion.js")).href);
const { mockVisualScenario, buildImageGenerationRequests } = await import(
  pathToFileURL(path.join(root, "lib/visualMedia.js")).href,
);

const seedSource = await readFile(path.join(root, "prisma/seed.js"), "utf8");
const block = seedSource.match(/const EXERCISES = (\[[\s\S]*?\n\];)/);
// eslint-disable-next-line no-eval
const EXERCISES = block ? eval(block[1]) : [];

const jobs = [];
for (const item of EXERCISES) {
  const motion = detectExerciseMotion(item);
  const visual = mockVisualScenario(item);
  for (const req of buildImageGenerationRequests(visual)) {
    jobs.push({ motion, slot: req.slot, prompt: req.prompt, file: `${motion}-${req.slot}.jpg` });
  }
}
await writeFile(path.join(root, "scripts", "demo-prompts.json"), JSON.stringify(jobs, null, 2));
console.log("Wrote", jobs.length, "prompts to scripts/demo-prompts.json");
