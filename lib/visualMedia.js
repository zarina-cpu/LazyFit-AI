/** Единый стиль кадра для генерации демо (всегда в конце промпта). */
export const VISUAL_STYLE_SUFFIX =
  "Minimalist clean interior, warm beige and pastel peach wall, soft natural daylight, a woman in an olive green t-shirt, black leggings, and white socks, realistic photography";

/** Правила Visual CoT — вставляются в системный промпт ИИ-помощника. */
export const VISUAL_COT_RULES = `ВИЗУАЛИЗАЦИЯ (Visual CoT, обязательный шаг перед любой картинкой/видео/двухкадровой анимацией):
1. Сначала прочитай поле description (техника на русском). Визуал должен на 100% совпадать с текстом — никаких «догадок» против описания.
2. Сформируй промпты ТОЛЬКО на английском.
3. Анатомия и опора: для каждой части тела укажи контакт с полом/мебелью (спина на диване, стопы на полу перед диване, таз на краю, колени согнуты под 90°, и т.д.).
4. Обязательный инвентарь: любой предмет из title или description (подушка, ковёр, диван, бутылка, стена, холодильник) — явно в кадре с позицией (например: a beige throw pillow squeezed tightly between both knees while lying on back).
5. Камера: fixed side-view camera, medium full shot, no camera cuts, consistent framing — один ракурс, без смены планов и склеек.
6. Двухкадровая анимация (морфинг a/b): если упражнение динамическое — usesTwoFrameAnimation: true и два промпта start_frame_prompt и end_frame_prompt. Фон, камера, одежда и все НЕподвижные части тела идентичны; меняется только рабочая часть (амплитуда движения).
7. visual_prompt — общая сцена (камера, опоры, инвентарь, поза), согласованная с description; дублирует ключевые опоры из start/end.
8. В КОНЦЕ каждого *frame*-промпта и visual_prompt добавь дословно: ${VISUAL_STYLE_SUFFIX}`;

export const VISUAL_JSON_FIELDS = `  "usesTwoFrameAnimation": true | false,
  "visual_prompt": "English, full scene: anatomy, props, camera",
  "start_frame_prompt": "English start pose (required if usesTwoFrameAnimation)",
  "end_frame_prompt": "English end pose (required if usesTwoFrameAnimation)"`;

export function appendVisualStyle(prompt) {
  if (!prompt || typeof prompt !== "string") return "";
  const trimmed = prompt.trim();
  if (trimmed.includes(VISUAL_STYLE_SUFFIX)) return trimmed;
  return `${trimmed.replace(/\.\s*$/, "")}. ${VISUAL_STYLE_SUFFIX}`;
}

function hasEnglishContent(text) {
  return typeof text === "string" && text.trim().length > 40 && /[a-zA-Z]/.test(text);
}

export function hasValidVisualFields(obj) {
  if (!obj || !hasEnglishContent(obj.visual_prompt)) return false;
  if (obj.usesTwoFrameAnimation === false) return true;
  return hasEnglishContent(obj.start_frame_prompt) && hasEnglishContent(obj.end_frame_prompt);
}

/**
 * Нормализует визуальные поля из ответа Gemini и дописывает стиль.
 */
export function normalizeVisualFields(raw = {}) {
  const usesTwoFrame =
    raw.usesTwoFrameAnimation !== false && raw.usesTwoFrameAnimation !== "false";

  const visual = {
    usesTwoFrameAnimation: usesTwoFrame,
    visual_prompt: appendVisualStyle(raw.visual_prompt || ""),
    start_frame_prompt: appendVisualStyle(raw.start_frame_prompt || ""),
    end_frame_prompt: appendVisualStyle(raw.end_frame_prompt || ""),
  };

  if (!usesTwoFrame) {
    visual.start_frame_prompt = "";
    visual.end_frame_prompt = "";
  }

  return visual;
}

/**
 * Запросы для API генерации изображений (1 или 2 кадра).
 */
export function buildImageGenerationRequests(visual) {
  const v = normalizeVisualFields(visual);
  if (v.usesTwoFrameAnimation && v.start_frame_prompt && v.end_frame_prompt) {
    return [
      { slot: "a", prompt: v.start_frame_prompt },
      { slot: "b", prompt: v.end_frame_prompt },
    ];
  }
  if (v.visual_prompt) {
    return [{ slot: "single", prompt: v.visual_prompt }];
  }
  return [];
}

const PROP_HINTS = [
  [/подушк/i, "a beige throw pillow placed exactly as described"],
  [/диван/i, "a modern light-gray fabric sofa"],
  [/ковр|ковёр/i, "a soft area rug on the floor"],
  [/бутылк/i, "two 0.5L water bottles used as light hand weights"],
  [/холодильник/i, "a white refrigerator beside the woman for balance"],
  [/стен/i, "a clear wall surface for support"],
  [/стул/i, "a simple wooden chair"],
];

const CAMERA =
  "fixed side-view camera, medium full shot, no camera cuts, consistent framing";

const SCENARIOS_BY_TITLE = {
  "Ленивый подъём таза на диване": {
    anatomy:
      "Upper back and shoulder blades on sofa seat, head supported, pelvis at sofa front edge, knees bent 90°, both feet flat on floor in front of sofa.",
    start: "Start: hips lowered, glutes near floor, feet still on floor.",
    end: "End: hips lifted high in hip thrust, glutes squeezed; back still on sofa, feet unchanged on floor.",
    props: "a modern light-gray fabric sofa",
  },
  "Сжимание подушки коленями": {
    anatomy:
      "Lying on back, knees bent, a beige throw pillow clearly visible between both knees; feet on floor or sofa as in home stretch.",
    start: "Start: knees slightly apart, pillow lightly held between knees.",
    end: "End: knees squeezed together compressing the pillow; same pillow visible between knees.",
    props: "a beige throw pillow squeezed between both knees",
  },
  "Планка с колен у ковра": {
    anatomy:
      "Forearms and knees on soft area rug, straight line from crown to knees, toes relaxed, core engaged.",
    start: "Start: neutral plank on knees, flat back.",
    end: "End: same plank hold, shoulders still over elbows; tiny abdominal brace only.",
    props: "a soft area rug under knees and forearms",
  },
  "Мёртвый жук на полу": {
    anatomy: "Supine on floor mat, both knees above hips 90°, arms up; lower back pressed to mat.",
    start: "Start: right arm back, left leg extended low parallel to floor.",
    end: "End: opposite arm and leg extended; lumbar still on mat.",
    props: "exercise mat on floor",
  },
  "Кошка-корова у дивана": {
    anatomy: "On all fours on rug beside sofa, hands under shoulders, knees under hips, side view.",
    start: "Start: cow pose — belly dips, chest open, gaze forward.",
    end: "End: cat pose — spine rounded up, head down; hands and knees same spot.",
    props: "sofa beside her, area rug",
  },
  "Отжимания от края дивана": {
    anatomy:
      "Hands on sofa armrest or seat edge, body diagonal straight line, toes on floor, elbows bending.",
    start: "Start: elbows straight, chest away from sofa.",
    end: "End: elbows bent, chest closer to sofa edge; feet unchanged.",
    props: "sofa used as incline push-up surface",
  },
  "Бутылки-гантели на бицепс": {
    anatomy:
      "Seated on sofa, two 0.5L water bottles in hands, elbows tucked to ribs, forearms curling.",
    start: "Start: arms extended down, bottles at thighs.",
    end: "End: bottles near shoulders, elbows fixed at torso.",
    props: "two plastic water bottles clearly visible",
  },
  "Подъёмы на носки у холодильника": {
    anatomy:
      "Standing facing white refrigerator, feet hip-width, one hand light touch on fridge for balance.",
    start: "Start: heels down on floor, calves lengthened.",
    end: "End: raised on tiptoes, calves contracted; fridge and posture unchanged.",
    props: "white kitchen refrigerator",
  },
  "Скручивания лёжа «в полсилы»": {
    anatomy: "Supine on mat, knees bent, feet on floor, chin slightly to chest, hands not pulling neck.",
    start: "Start: shoulder blades on floor.",
    end: "End: shoulder blades lifted off floor, small crunch; feet stay planted.",
    props: "exercise mat",
  },
  "Покачивания шеей у экрана": {
    anatomy:
      "Seated upright on sofa facing TV screen, relaxed shoulders, head tilting ear toward shoulder.",
    start: "Start: head upright neutral.",
    end: "End: ear toward right shoulder stretch; torso still seated square.",
    props: "TV screen glow in background",
  },
  "Улыбка с сопротивлением": {
    anatomy:
      "Seated, wide smile, fingertips gently pressing corners of lips to add resistance.",
    start: "Start: neutral relaxed face.",
    end: "End: broad smile with fingers lightly resisting lip corners.",
    props: "none",
  },
  "Жираф: вытяжение шеи": {
    anatomy: "Seated tall, shoulders down, chin slightly in, crown reaching up toward ceiling.",
    start: "Start: normal seated posture.",
    end: "End: neck elongated upward like giraffe, chin slightly tucked.",
    props: "none",
  },
  "Ягодичный мостик одной ногой (облегчённый)": {
    anatomy:
      "Supine on mat, ONE foot flat on floor knee bent; other leg bent with foot slightly off floor — not both feet bearing equally.",
    start: "Start: hips down on mat.",
    end: "End: hips lifted one-leg bridge; lifted leg stays off floor, only one support foot on floor.",
    props: "exercise mat",
  },
  "Дыхание 4-6 на спине": {
    anatomy: "Supine on mat, one hand on belly, relaxed, diaphragmatic breathing.",
    start: "Start: exhale phase, belly hand lower.",
    end: "End: inhale phase, belly rises under hand; body position unchanged.",
    props: "exercise mat",
  },
};

function scenarioFromTitle(title, description) {
  const preset = SCENARIOS_BY_TITLE[title.trim()];
  if (!preset) return null;
  const CAMERA =
    "fixed side-view camera, medium full shot, no camera cuts, consistent framing";
  const propsLine = preset.props && preset.props !== "none" ? `Props: ${preset.props}.` : "";
  const base = `${preset.anatomy} ${propsLine} ${CAMERA}.`;
  return {
    usesTwoFrameAnimation: true,
    visual_prompt: appendVisualStyle(base),
    start_frame_prompt: appendVisualStyle(`${base} ${preset.start}`),
    end_frame_prompt: appendVisualStyle(`${base} ${preset.end}`),
  };
}

/**
 * Демо Visual CoT без Gemini — эвристики по русскому описанию.
 */
export function mockVisualScenario({ title = "", description = "" }) {
  const fromTitle = scenarioFromTitle(title, description);
  if (fromTitle) return fromTitle;

  const blob = `${title} ${description}`;
  const props = PROP_HINTS.filter(([re]) => re.test(blob)).map(([, en]) => en);
  const propsLine = props.length ? `Props in frame: ${props.join("; ")}.` : "No extra props.";

  const feetFloor = /стоп.*пол|ног.*на полу|стоя.*пол/i.test(blob);
  const onSofa = /диван|лёжа на диван|лежа на диван/i.test(blob);
  const bridge = /мост|таз|ягодиц/i.test(blob);
  const oneLeg = /одной ног|одна ног/i.test(blob);
  const pillow = /подушк|колен/i.test(blob);

  let anatomy =
    "Woman performs the exercise exactly as in the Russian technique text; every support point matches the description.";

  if (onSofa && feetFloor) {
    anatomy =
      "Upper back and head on the sofa cushion, pelvis at the front edge of the seat, hips bent, both feet flat on the floor in front of the sofa, knees bent about 90 degrees.";
  } else if (pillow && /сжим|между колен/i.test(blob)) {
    anatomy =
      "Lying on back on the sofa or floor as described; a throw pillow clearly visible squeezed between both knees; hands resting relaxed.";
  } else if (bridge && oneLeg) {
    anatomy =
      "Lying on back, shoulders on floor or mat; one foot flat on floor with knee bent, the other leg extended upward or bent as described — only ONE working foot on the floor, not both.";
  }

  const base = `${anatomy} ${propsLine} ${CAMERA}.`;
  const visual_prompt = appendVisualStyle(base);

  let start_frame_prompt = "";
  let end_frame_prompt = "";

  if (bridge) {
    start_frame_prompt = appendVisualStyle(
      `${base} Start: hips lowered toward floor, glutes lightly touching or near floor.`,
    );
    end_frame_prompt = appendVisualStyle(
      `${base} End: hips raised in bridge, glutes squeezed, same camera and background as start.`,
    );
  } else if (/скручиван|пресс/i.test(blob)) {
    start_frame_prompt = appendVisualStyle(`${base} Start: shoulders on support, torso lowered.`);
    end_frame_prompt = appendVisualStyle(
      `${base} End: shoulders still on support, upper back curled slightly up; feet position unchanged.`,
    );
  } else {
    start_frame_prompt = appendVisualStyle(`${base} Start: beginning of range of motion.`);
    end_frame_prompt = appendVisualStyle(
      `${base} End: end of range of motion; furniture and stationary limbs unchanged.`,
    );
  }

  return {
    usesTwoFrameAnimation: true,
    visual_prompt,
    start_frame_prompt,
    end_frame_prompt,
  };
}

export function mergeExerciseWithVisual(exercise, visual) {
  const normalized = normalizeVisualFields(visual);
  return {
    ...exercise,
    ...normalized,
    imageGeneration: buildImageGenerationRequests(normalized),
  };
}
