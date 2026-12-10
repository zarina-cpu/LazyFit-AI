/**
 * Пересборка кадров public/exercise-demos по Visual CoT.
 * Пример: node scripts/regenerate-exercise-demos.mjs
 * Только одно: node scripts/regenerate-exercise-demos.mjs squeeze
 */
import { readFile, writeFile, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");

async function loadEnv() {
  try {
    const raw = await readFile(path.join(root, ".env"), "utf8");
    for (const line of raw.split(/\r?\n/)) {
      const trimmed = line.trim();
      if (!trimmed || trimmed.startsWith("#")) continue;
      const eq = trimmed.indexOf("=");
      if (eq <= 0) continue;
      const key = trimmed.slice(0, eq).trim();
      let val = trimmed.slice(eq + 1).trim();
      if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
        val = val.slice(1, -1);
      }
      if (!process.env[key]) process.env[key] = val;
    }
  } catch {
  }
}

await loadEnv();

const { mockVisualScenario, mergeExerciseWithVisual } = await import(
  pathToFileURL(path.join(root, "lib/visualMedia.js")).href,
);
const { generateExerciseDemoFrames } = await import(
  pathToFileURL(path.join(root, "lib/generateExerciseMedia.js")).href,
);
const { detectExerciseMotion } = await import(pathToFileURL(path.join(root, "lib/exerciseMotion.js")).href);

const EXERCISES = [
  {
    title: "Ленивый подъём таза на диване",
    description:
      "Лёжа на диване, стопы на полу. Медленно поднимайте таз вверх, задерживаясь в верхней точке на 2 секунды. Идеально во время сериала.",
  },
  {
    title: "Сжимание подушки коленями",
    description:
      "Сидя или лёжа, зажмите подушку между коленями и мягко сжимайте 8–12 раз. Никуда ходить не нужно, работает внутренняя поверхность бедра.",
  },
  {
    title: "Планка с колен у ковра",
    description:
      "Обопритесь на предплечья и колени. Корпус — прямая линия от макушки до колен. Держите 20–30 секунд, дышите. Без колен — только если уже не лень.",
  },
  {
    title: "Мёртвый жук на полу",
    description:
      "Лёжа на спине, колени над тазом. Медленно выпрямляйте противоположные руку и ногу, не отрывая поясницу от пола. 6–8 раз на сторону.",
  },
  {
    title: "Кошка-корова у дивана",
    description:
      "На четвереньках мягко прогибайте и округляйте спину в ритме дыхания. 10 циклов. Снимает «офисную» спину после горизонтального дня.",
  },
  {
    title: "Отжимания от края дивана",
    description:
      "Руки на подлокотник или сиденье, тело по диагонали. Сгибайте локти, грудь ближе к дивану. 6–10 раз. Чем выше опора, тем ленивее и легче.",
  },
  {
    title: "Бутылки-гантели на бицепс",
    description:
      "Две бутылки воды. Сидя, локти прижаты к корпусу, поднимайте бутылки к плечам. Медленно вниз. 10 повторов. Сериал можно не ставить на паузу.",
  },
  {
    title: "Подъёмы на носки у холодильника",
    description:
      "Пока греется чайник, поднимайтесь на носки и медленно опускайтесь. 12–15 раз. Икры работают, лень почти не заметила.",
  },
  {
    title: "Скручивания лёжа «в полсилы»",
    description:
      "Лёжа на спине, подбородок слегка к груди, поднимайте лопатки от пола. Не рвите шею руками. 8–12 медленных повторов.",
  },
  {
    title: "Покачивания шеей у экрана",
    description:
      "Сидя ровно, медленно наклоняйте ухо к плечу, затем подбородок к груди. Без кругов назад. По 20 секунд. Снимает «шею сериаломана».",
  },
  {
    title: "Улыбка с сопротивлением",
    description:
      "Улыбнитесь так широко, как можете, пальцами слегка мешая уголкам губ. Удержите 8 секунд, расслабьте. 5 раз. Фейсфитнес без съёмок в сторис.",
  },
  {
    title: "Жираф: вытяжение шеи",
    description:
      "Представьте, что макушку тянут к потолку. Подбородок чуть внутрь, плечи опущены. 5 циклов по 10 секунд. Можно делать в паузе между сериями.",
  },
  {
    title: "Ягодичный мостик одной ногой (облегчённый)",
    description:
      "Как обычный мостик, но одна нога чуть приподнята или лежит на пятке. Амплитуда маленькая. Если тяжело — обе стопы на полу, и это тоже победа.",
  },
  {
    title: "Дыхание 4-6 на спине",
    description:
      "Лёжа, одна рука на животе. Вдох на 4, выдох на 6. 8 циклов. Снижает «мне ничего не хочется» и готовит к паре ленивых подходов.",
  },
];

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function main() {
  const slugFilter = process.argv[2];
  const outDir = path.join(root, "public", "exercise-demos");
  await mkdir(outDir, { recursive: true });

  let okCount = 0;
  let failCount = 0;

  for (const item of EXERCISES) {
    const motion = detectExerciseMotion(item);
    if (slugFilter && motion !== slugFilter) continue;

    console.log(`\n== ${item.title} (${motion}) ==`);
    const enriched = mergeExerciseWithVisual(item, mockVisualScenario(item));

    const result = await generateExerciseDemoFrames(enriched);
    if (!result.ok) {
      console.warn("FAILED:", result.error?.slice(0, 240));
      failCount += 1;
      await sleep(1200);
      continue;
    }

    for (const frame of result.frames) {
      const ext = frame.mimeType?.includes("jpeg") ? "jpg" : "png";
      const name =
        frame.slot === "single"
          ? `${motion}-a.${ext}`
          : `${motion}-${frame.slot === "b" ? "b" : "a"}.${ext}`;
      const filePath = path.join(outDir, name);
      await writeFile(filePath, Buffer.from(frame.base64, "base64"));
      console.log("Wrote", name);
    }
    okCount += 1;
    await sleep(45000);
  }

  console.log(`\nDone: ${okCount} ok, ${failCount} failed`);
  if (failCount) process.exitCode = 1;
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
