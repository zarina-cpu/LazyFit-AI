import Link from "next/link";
import { notFound } from "next/navigation";
import { auth } from "@/auth";
import { prisma } from "@/lib/prisma";
import { listExercises, serializeExercise } from "@/lib/exercises";
import { CATEGORY_META, todayIso } from "@/lib/constants";
import CompleteButton from "@/components/CompleteButton";
import CommentBox from "@/components/CommentBox";
import ExerciseDemo from "@/components/ExerciseDemo";
import ExerciseHeroNav from "@/components/ExerciseHeroNav";

export const dynamic = "force-dynamic";

export default async function ExercisePage({ params }) {
  const { id } = await params;
  const session = await auth();
  const exerciseRow = await prisma.exercise.findUnique({
    where: { id },
    include: { categories: { include: { category: true } } },
  });
  if (!exerciseRow) notFound();
  const exercise = serializeExercise(exerciseRow);
  const comments = await prisma.comment.findMany({
    where: { userId: session.user.id, contextType: "EXERCISE", contextId: id },
    orderBy: { createdAt: "desc" },
  });
  const log = await prisma.workoutLog.findFirst({
    where: { userId: session.user.id, exerciseId: id, date: todayIso(), done: true },
  });
  const primary = exercise.categories[0] || "Для ленивых";
  const meta = CATEGORY_META[primary] || CATEGORY_META["Для ленивых"];
  const catalog = await listExercises(session.user.id);
  const inSection = catalog.filter((item) => item.categories.includes(primary));
  const list = inSection.length > 1 ? inSection : catalog;
  const index = list.findIndex((item) => item.id === id);
  const prev = index > 0 ? list[index - 1] : list[list.length - 1];
  const next = index >= 0 && index < list.length - 1 ? list[index + 1] : list[0];
  const closeHref = `/exercises?category=${encodeURIComponent(primary)}`;

  return (
    <div className="space-y-6">
      <section className="overflow-hidden rounded-4xl border border-line bg-card">
        <div
          className="relative h-[22rem] overflow-hidden sm:h-[28rem] lg:h-[32rem]"
          style={{ background: meta.color }}
        >
          <ExerciseDemo exercise={exercise} />
          <ExerciseHeroNav
            prevId={list.length > 1 ? prev?.id : null}
            nextId={list.length > 1 ? next?.id : null}
            closeHref={closeHref}
          />
        </div>
        <div className="space-y-4 p-5 sm:p-7">
          <div className="flex flex-wrap gap-2">
            {exercise.categories.map((name) => (
              <Link
                key={name}
                href={`/exercises?category=${encodeURIComponent(name)}`}
                className="chip rounded-full px-3 py-1 text-xs transition hover:bg-fill hover:text-white"
              >
                {name}
              </Link>
            ))}
          </div>
          <h1 className="display text-3xl sm:text-5xl">{exercise.title}</h1>
          <p className="max-w-2xl leading-7 text-muted">{exercise.description}</p>
          {exercise.sourceUrl ? (
            <a href={exercise.sourceUrl} target="_blank" rel="noreferrer" className="inline-block text-sm text-sage">
              Исходная ссылка
            </a>
          ) : null}
          <CompleteButton exerciseId={exercise.id} date={todayIso()} initialDone={Boolean(log)} />
        </div>
      </section>
      <CommentBox contextType="EXERCISE" contextId={id} comments={comments} />
    </div>
  );
}
