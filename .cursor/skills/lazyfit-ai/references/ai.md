# ИИ-слой LazyFit

Читай этот файл, когда меняешь импорт ссылок, чат-тренера или промпты.

## Файлы

- Промпты, Gemini, демо-парсер: `lib/ai.js`
- Visual CoT, стиль кадра, сборка промптов для картинок: `lib/visualMedia.js`
- Вызов Imagen/Gemini image по кадрам: `lib/generateExerciseMedia.js`
- Двухкадровое демо в UI (пока статика): `components/ExerciseDemo.js` + `public/exercise-demos/`
- Импорт: `POST /api/ai/parse` + страница `/import`
- Чат: `POST /api/ai/chat` + страница `/chat`
- Пересборка недели: `POST /api/ai/plan` → `lib/plan.js` `generatePlan`

## Контракт parse

Вход: FormData `sourceUrl`, `text`, опционально `file`.
Если все пустые → 400 «Нужна ссылка, текст или файл».

Выход упражнения:

```json
{
  "title": "короткое русское название",
  "description": "техника для ленивого новичка, 2–4 предложения",
  "mediaType": "VIDEO | IMAGE | GIF | LINK",
  "categories": ["Для спины", "Для ленивых"],
  "suitability": "LOSE_WEIGHT | GAIN_MUSCLE | MAINTAIN",
  "usesTwoFrameAnimation": true,
  "visual_prompt": "English scene + style suffix",
  "start_frame_prompt": "English start pose",
  "end_frame_prompt": "English end pose",
  "imageGeneration": [{ "slot": "a", "prompt": "..." }, { "slot": "b", "prompt": "..." }]
}
```

Перед генерацией картинок модель **обязана** пройти Visual CoT: промпты на английском строго из `description` (опоры тела, инвентарь, фиксированный side-view, два кадра с одинаковым фоном). Правила — `VISUAL_COT_RULES` в `lib/visualMedia.js`. Пересборка демо: `node scripts/regenerate-exercise-demos.mjs [motion-slug]`.

Категории только из списка в `lib/constants.js` / сиде. Всегда добавляй «Для ленивых».
Сохранение: `saveParsedExercise` в `lib/exercises.js`. Файлы — в `public/uploads`.

## Контракт chat

```json
{
  "reply": "дружелюбный ответ",
  "suggestions": [{ "title": "", "description": "", "categories": [], "mediaType": "IMAGE" }]
}
```

Если это болтовня — `suggestions: []`. Кнопка «В каталог» шлёт `POST /api/exercises`.

## Gemini

Модели по очереди: `gemini-3.1-flash-lite` → `gemini-3.5-flash-lite`. Таймаут 12 с, иначе демо-fallback.
Ответ без markdown: вытаскивай JSON через `extractJson`.
Нет ключа или ошибка сети → `mockParse` / локальный чат с эвристиками по ключевым словам (спина, запястья, пресс…).

Системные правила тренера уже в `SYSTEM_RULES`: русский, диван, без героизма, осторожность с болью.
