import { buildImageGenerationRequests, normalizeVisualFields } from "./visualMedia.js";

const IMAGE_MODELS = [
  "gemini-3.1-flash-lite-image",
  "gemini-3.1-flash-image",
  "gemini-2.5-flash-image",
  "gemini-3.1-flash-image-preview",
];

/**
 * Собирает тело запроса для генерации одного кадра (Imagen / Gemini image).
 * Вызывай после Visual CoT из lib/ai.js.
 */
export function getFrameGenerationPayload(prompt) {
  return {
    prompt,
    aspectRatio: "4:3",
    safetySetting: "block_only_high",
  };
}

/**
 * Генерирует кадры демо по visual-полям упражнения. Сохранение файлов — в вызывающем коде.
 * @returns {Promise<{ ok: boolean, frames?: { slot: string, base64?: string, mimeType?: string }[], error?: string }>}
 */
export async function generateExerciseDemoFrames(visual) {
  const key = process.env.GEMINI_API_KEY;
  const requests = buildImageGenerationRequests(visual);
  if (!key) {
    return { ok: false, error: "GEMINI_API_KEY not set" };
  }
  if (!requests.length) {
    return { ok: false, error: "No valid visual prompts" };
  }

  normalizeVisualFields(visual);
  const frames = [];
  let lastError = null;

  for (const { slot, prompt } of requests) {
    let saved = false;
    for (const model of IMAGE_MODELS) {
      try {
        const url = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${key}`;
        const body = {
          contents: [{ parts: [{ text: prompt }] }],
          generationConfig: { responseModalities: ["TEXT", "IMAGE"] },
        };

        let response;
        let attempts = 0;
        while (attempts < 4) {
          attempts += 1;
          response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
          });
          if (response.status !== 429) break;
          await new Promise((r) => setTimeout(r, 8000 * attempts));
        }

        if (!response.ok) {
          lastError = await response.text();
          continue;
        }

        const data = await response.json();
        let base64;
        let mimeType = "image/png";

        if (data.predictions?.[0]?.bytesBase64Encoded) {
          base64 = data.predictions[0].bytesBase64Encoded;
        } else {
          const parts = data?.candidates?.[0]?.content?.parts || [];
          const inline = parts.find((p) => p.inlineData);
          if (inline?.inlineData?.data) {
            base64 = inline.inlineData.data;
            mimeType = inline.inlineData.mimeType || mimeType;
          }
        }

        if (base64) {
          frames.push({ slot, base64, mimeType });
          saved = true;
          break;
        }
      } catch (error) {
        lastError = error.message;
      }
    }
    if (!saved) {
      return { ok: false, error: lastError || `Failed to generate frame ${slot}`, frames };
    }
  }

  return { ok: true, frames };
}
