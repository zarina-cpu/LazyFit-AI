from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    CategoryOnExercise,
    Exercise,
    WorkoutDay,
    WorkoutDayExercise,
    WorkoutPlan,
    new_id,
)

DAY_NOTES = {
    "LOSE_WEIGHT": [
        "Лёгкий день: сериал не ставим на паузу",
        "Пульс чуть выше, героизма ноль",
        "Диванный кардио-вайб",
        "Коротко, но живо",
        "День «просто встать с дивана»",
        "Прогулочный темп, можно зевать",
        "Восстановление: шея, лицо, дыхание",
    ],
    "GAIN_MUSCLE": [
        "Медленные повторы — сила без суеты",
        "Упор на бёдра и ягодицы",
        "Руки и спина, можно с бутылками воды",
        "Кор держим, лицо не хмурим",
        "Силовой, но ленивый",
        "Повтор в верхней точке на 2 секунды",
        "Мягкий день: мобильность и лицо",
    ],
    "MAINTAIN": [
        "День без повода для отговорок",
        "Смешанный сет: тело не заскучает",
        "Лёгкая сборка из любимых движений",
        "Баланс: спина, ноги, дыхание",
        "Короткий ритуал перед сериалом",
        "Свободный день — микс всего",
        "Воскресенье: лицо, шея, ничего героического",
    ],
}


def shuffle(items: list, seed: int) -> list:
    copy = list(items)
    state = seed
    for i in range(len(copy) - 1, 0, -1):
        state = (state * 16807) % 2147483647
        j = state % (i + 1)
        copy[i], copy[j] = copy[j], copy[i]
    return copy


def week_seed() -> int:
    now = datetime.now()
    start = datetime(now.year, 1, 1)
    week = int((now - start).total_seconds() // (7 * 24 * 60 * 60))
    return now.year * 100 + week


def generate_plan(db: Session, user_id: str, goal: str = "MAINTAIN") -> WorkoutPlan:
    exercises = db.scalars(
        select(Exercise).where(
            (Exercise.user_id.is_(None)) | (Exercise.user_id == user_id) | (Exercise.is_custom.is_(False))
        )
    ).all()
    unique = []
    seen = set()
    for item in exercises:
        if item.id in seen:
            continue
        seen.add(item.id)
        unique.append(item)
    if not unique:
        raise ValueError("В каталоге пока нет упражнений")

    seed = week_seed() + len(user_id) + len(goal)
    mixed = shuffle(unique, seed)
    notes = DAY_NOTES.get(goal) or DAY_NOTES["MAINTAIN"]
    per_day = 5 if goal == "LOSE_WEIGHT" else 4

    db.execute(delete(WorkoutPlan).where(WorkoutPlan.user_id == user_id))
    db.flush()

    plan = WorkoutPlan(id=new_id(), user_id=user_id, created_at=datetime.utcnow())
    db.add(plan)
    db.flush()

    for index in range(7):
        day_of_week = index + 1
        is_rest = day_of_week == 7
        count = min(3 if is_rest else per_day, len(mixed))
        offset = (index * 3 + seed) % len(mixed)
        picked = [mixed[(offset + i) % len(mixed)] for i in range(count)]
        day = WorkoutDay(
            id=new_id(),
            plan_id=plan.id,
            day_of_week=day_of_week,
            notes=notes[index],
        )
        db.add(day)
        db.flush()
        for order, exercise in enumerate(picked):
            db.add(
                WorkoutDayExercise(
                    workout_day_id=day.id,
                    exercise_id=exercise.id,
                    order=order,
                )
            )

    db.commit()
    return db.scalar(
        select(WorkoutPlan)
        .options(
            selectinload(WorkoutPlan.days)
            .selectinload(WorkoutDay.exercise_links)
            .selectinload(WorkoutDayExercise.exercise)
            .selectinload(Exercise.category_links)
            .selectinload(CategoryOnExercise.category)
        )
        .where(WorkoutPlan.id == plan.id)
    )
