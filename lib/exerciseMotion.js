const BY_TITLE = {
  "Ленивый подъём таза на диване": "sofa-bridge",
  "Сжимание подушки коленями": "squeeze",
  "Планка с колен у ковра": "plank",
  "Мёртвый жук на полу": "deadbug",
  "Кошка-корова у дивана": "catcow",
  "Отжимания от края дивана": "pushup",
  "Бутылки-гантели на бицепс": "curl",
  "Подъёмы на носки у холодильника": "calf",
  "Скручивания лёжа «в полсилы»": "crunch",
  "Покачивания шеей у экрана": "neck",
  "Улыбка с сопротивлением": "face",
  "Жираф: вытяжение шеи": "giraffe",
  "Ягодичный мостик одной ногой (облегчённый)": "bridge-one",
  "Дыхание 4-6 на спине": "breathe",
};

export function detectExerciseMotion(exercise) {
  const title = (exercise?.title || "").trim();
  if (BY_TITLE[title]) return BY_TITLE[title];

  const blob = `${title} ${exercise?.description || ""}`.toLowerCase();
  if (/скручиван/.test(blob)) return "crunch";
  if (/одной ног/.test(blob) && /мост/.test(blob)) return "bridge-one";
  if (/подъём таза|на диване/.test(blob) && /таз/.test(blob)) return "sofa-bridge";
  if (/мост/.test(blob)) return "bridge-one";
  if (/планк/.test(blob)) return "plank";
  if (/жук/.test(blob)) return "deadbug";
  if (/кошка|корова/.test(blob)) return "catcow";
  if (/отжиман/.test(blob)) return "pushup";
  if (/бицепс|бутылк/.test(blob)) return "curl";
  if (/носки|икр/.test(blob)) return "calf";
  if (/жираф|макушк/.test(blob)) return "giraffe";
  if (/шеи|шею|ухо к плечу/.test(blob)) return "neck";
  if (/улыбк/.test(blob)) return "face";
  if (/дыхани|вдох/.test(blob)) return "breathe";
  if (/подушк|сжиман/.test(blob)) return "squeeze";
  return "sofa-bridge";
}

export function youtubeIdFromUrl(url) {
  if (!url) return null;
  try {
    const parsed = new URL(url);
    if (parsed.hostname.includes("youtu.be")) {
      return parsed.pathname.split("/").filter(Boolean)[0] || null;
    }
    if (parsed.hostname.includes("youtube.com")) {
      return parsed.searchParams.get("v") || parsed.pathname.split("/embed/")[1] || null;
    }
  } catch {
    return null;
  }
  return null;
}

export function mediaKind(exercise) {
  const url = exercise?.mediaUrl || "";
  const type = (exercise?.mediaType || "").toUpperCase();
  if (url && (type === "VIDEO" || /\.(mp4|webm|mov)(\?|$)/i.test(url))) return "video";
  if (url && (type === "GIF" || /\.gif(\?|$)/i.test(url))) return "gif";
  if (url && (type === "IMAGE" || /\.(png|jpe?g|webp|avif)(\?|$)/i.test(url))) return "image";
  const youtube = youtubeIdFromUrl(exercise?.sourceUrl) || youtubeIdFromUrl(url);
  if (youtube) return { kind: "youtube", id: youtube };
  return "demo";
}
