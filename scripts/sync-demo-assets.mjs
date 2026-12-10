import { copyFile, readdir, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import os from "node:os";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const outDir = path.join(root, "public", "exercise-demos");
const src = path.join(os.homedir(), ".cursor", "projects", "c-AI-LazyFit-AI", "assets");

await mkdir(outDir, { recursive: true });
const files = (await readdir(src)).filter((f) => /^[a-z0-9-]+-(a|b)\.jpg$/i.test(f));

let n = 0;
for (const file of files) {
  await copyFile(path.join(src, file), path.join(outDir, file));
  n += 1;
}
console.log(`Copied ${n} files from ${src} -> public/exercise-demos`);
