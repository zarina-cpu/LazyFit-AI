import Link from "next/link";
import { ChevronLeft, ChevronRight, X } from "lucide-react";

export default function ExerciseHeroNav({ prevId, nextId, closeHref = "/exercises" }) {
  return (
    <>
      <Link
        href={closeHref}
        aria-label="Закрыть и вернуться в каталог"
        className="absolute right-3 top-3 z-20 grid h-11 w-11 place-items-center rounded-full border border-line bg-card/90 text-ink shadow-lazy backdrop-blur-sm"
      >
        <X size={18} />
      </Link>
      {prevId ? (
        <Link
          href={`/exercises/${prevId}`}
          aria-label="Предыдущее упражнение"
          className="absolute left-3 top-1/2 z-20 grid h-11 w-11 -translate-y-1/2 place-items-center rounded-full border border-line bg-card/90 text-ink shadow-lazy backdrop-blur-sm"
        >
          <ChevronLeft size={22} />
        </Link>
      ) : null}
      {nextId ? (
        <Link
          href={`/exercises/${nextId}`}
          aria-label="Следующее упражнение"
          className="absolute right-3 top-1/2 z-20 grid h-11 w-11 -translate-y-1/2 place-items-center rounded-full border border-line bg-card/90 text-ink shadow-lazy backdrop-blur-sm"
        >
          <ChevronRight size={22} />
        </Link>
      ) : null}
    </>
  );
}
