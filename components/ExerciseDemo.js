import { detectExerciseMotion, mediaKind } from "@/lib/exerciseMotion";
import SlowLoopVideo from "@/components/SlowLoopVideo";

const PERSON = {
  crunch: { a: "/exercise-demos/crunch-a.jpg", b: "/exercise-demos/crunch-b.jpg" },
  "sofa-bridge": { a: "/exercise-demos/sofa-bridge-a.jpg", b: "/exercise-demos/sofa-bridge-b.jpg" },
  "bridge-one": { a: "/exercise-demos/bridge-one-a.jpg", b: "/exercise-demos/bridge-one-b.jpg" },
  plank: { a: "/exercise-demos/plank-a.jpg", b: "/exercise-demos/plank-b.jpg" },
  deadbug: { a: "/exercise-demos/deadbug-a.jpg", b: "/exercise-demos/deadbug-b.jpg" },
  catcow: { a: "/exercise-demos/catcow-a.jpg", b: "/exercise-demos/catcow-b.jpg" },
  pushup: { a: "/exercise-demos/pushup-a.jpg", b: "/exercise-demos/pushup-b.jpg" },
  curl: { a: "/exercise-demos/curl-a.jpg", b: "/exercise-demos/curl-b.jpg" },
  calf: { a: "/exercise-demos/calf-a.jpg", b: "/exercise-demos/calf-b.jpg" },
  giraffe: { a: "/exercise-demos/giraffe-a.jpg", b: "/exercise-demos/giraffe-b.jpg" },
  neck: { a: "/exercise-demos/neck-a.jpg", b: "/exercise-demos/neck-b.jpg" },
  face: { a: "/exercise-demos/face-a.jpg", b: "/exercise-demos/face-b.jpg" },
  breathe: { a: "/exercise-demos/breathe-a.jpg", b: "/exercise-demos/breathe-b.jpg" },
  squeeze: { a: "/exercise-demos/squeeze-a.jpg", b: "/exercise-demos/squeeze-b.jpg" },
};

function PersonLoop({ demo, title }) {
  if (demo.video) {
    return (
      <SlowLoopVideo
        className="absolute inset-0 h-full w-full object-contain object-center p-6 sm:p-8"
        src={demo.video}
        poster={demo.a}
        label={`Как делать: ${title}`}
      />
    );
  }

  return (
    <div className="ex-person" role="img" aria-label={`Как делать: ${title}`}>
      <img src={demo.a} alt="" className="ex-person-frame ex-person-frame-a" />
      <img src={demo.b} alt="" className="ex-person-frame ex-person-frame-b" />
    </div>
  );
}

export default function ExerciseDemo({ exercise }) {
  const kind = mediaKind(exercise);
  const motion = detectExerciseMotion(exercise);
  const generated = exercise.demoFrameA && exercise.demoFrameB ? { a: exercise.demoFrameA, b: exercise.demoFrameB } : null;
  const demo = generated || PERSON[motion] || PERSON["sofa-bridge"];

  if (kind === "video") {
    return (
      <SlowLoopVideo
        className="absolute inset-0 h-full w-full object-contain object-center p-4"
        src={exercise.mediaUrl}
        label={`Видео: ${exercise.title}`}
      />
    );
  }

  if (!generated && (kind === "gif" || kind === "image")) {
    return (
      <img
        src={exercise.mediaUrl}
        alt={`Как выполнять: ${exercise.title}`}
        className="h-full w-full object-contain object-center p-4"
      />
    );
  }

  if (kind?.kind === "youtube") {
    return (
      <iframe
        className="absolute inset-0 h-full w-full"
        src={`https://www.youtube-nocookie.com/embed/${kind.id}?autoplay=1&mute=1&loop=1&playlist=${kind.id}&controls=0&modestbranding=1`}
        title={`Видео: ${exercise.title}`}
        allow="autoplay; encrypted-media"
        allowFullScreen
      />
    );
  }

  return (
    <>
      <PersonLoop demo={demo} title={exercise.title} />
      <span className="pointer-events-none absolute left-1/2 top-3 z-10 -translate-x-1/2 rounded-full bg-card/70 px-3 py-1 text-[10px] uppercase tracking-[0.22em] text-ink/70 backdrop-blur-sm">
        Как делать
      </span>
    </>
  );
}
