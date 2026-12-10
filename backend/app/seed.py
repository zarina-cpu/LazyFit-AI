from datetime import datetime

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Category, CategoryOnExercise, Exercise, User, new_id

CATEGORIES = [
    "Для лица",
    "Для шеи",
    "Для спины",
    "Для рук",
    "Для ног",
    "Для ягодиц",
    "Для пресса",
    "Для кора",
    "Для ленивых",
]

EXERCISES = [
    {
        "title": "Ленивый подъём таза на диване",
        "description": "Лёжа на диване, стопы на полу. Медленно поднимайте таз вверх, задерживаясь в верхней точке на 2 секунды. Идеально во время сериала.",
        "categories": ["Для ягодиц", "Для ног", "Для ленивых"],
    },
    {
        "title": "Сжимание подушки коленями",
        "description": "Сидя или лёжа, зажмите подушку между коленями и мягко сжимайте 8–12 раз. Никуда ходить не нужно, работает внутренняя поверхность бедра.",
        "categories": ["Для ног", "Для ленивых"],
    },
    {
        "title": "Планка с колен у ковра",
        "description": "Обопритесь на предплечья и колени. Корпус — прямая линия от макушки до колен. Держите 20–30 секунд, дышите. Без колен — только если уже не лень.",
        "categories": ["Для кора", "Для пресса", "Для спины"],
    },
    {
        "title": "Мёртвый жук на полу",
        "description": "Лёжа на спине, колени над тазом. Медленно выпрямляйте противоположные руку и ногу, не отрывая поясницу от пола. 6–8 раз на сторону.",
        "categories": ["Для кора", "Для пресса", "Для спины"],
    },
    {
        "title": "Кошка-корова у дивана",
        "description": "На четвереньках мягко прогибайте и округляйте спину в ритме дыхания. 10 циклов. Снимает «офисную» спину после горизонтального дня.",
        "categories": ["Для спины", "Для кора", "Для ленивых"],
    },
    {
        "title": "Отжимания от края дивана",
        "description": "Руки на подлокотник или сиденье, тело по диагонали. Сгибайте локти, грудь ближе к дивану. 6–10 раз. Чем выше опора, тем ленивее и легче.",
        "categories": ["Для рук", "Для кора"],
    },
    {
        "title": "Бутылки-гантели на бицепс",
        "description": "Две бутылки воды. Сидя, локти прижаты к корпусу, поднимайте бутылки к плечам. Медленно вниз. 10 повторов. Сериал можно не ставить на паузу.",
        "categories": ["Для рук", "Для ленивых"],
    },
    {
        "title": "Подъёмы на носки у холодильника",
        "description": "Пока греется чайник, поднимайтесь на носки и медленно опускайтесь. 12–15 раз. Икры работают, лень почти не заметила.",
        "categories": ["Для ног", "Для ленивых"],
    },
    {
        "title": "Скручивания лёжа «в полсилы»",
        "description": "Лёжа на спине, подбородок слегка к груди, поднимайте лопатки от пола. Не рвите шею руками. 8–12 медленных повторов.",
        "categories": ["Для пресса", "Для кора"],
    },
    {
        "title": "Покачивания шеей у экрана",
        "description": "Сидя ровно, медленно наклоняйте ухо к плечу, затем подбородок к груди. Без кругов назад. По 20 секунд. Снимает «шею сериаломана».",
        "categories": ["Для шеи", "Для ленивых"],
    },
    {
        "title": "Улыбка с сопротивлением",
        "description": "Улыбнитесь так широко, как можете, пальцами слегка мешая уголкам губ. Удержите 8 секунд, расслабьте. 5 раз. Фейсфитнес без съёмок в сторис.",
        "categories": ["Для лица", "Для ленивых"],
    },
    {
        "title": "Жираф: вытяжение шеи",
        "description": "Представьте, что макушку тянут к потолку. Подбородок чуть внутрь, плечи опущены. 5 циклов по 10 секунд. Можно делать в паузе между сериями.",
        "categories": ["Для шеи", "Для лица"],
    },
    {
        "title": "Ягодичный мостик одной ногой (облегчённый)",
        "description": "Как обычный мостик, но одна нога чуть приподнята или лежит на пятке. Амплитуда маленькая. Если тяжело — обе стопы на полу, и это тоже победа.",
        "categories": ["Для ягодиц", "Для ног", "Для кора"],
    },
    {
        "title": "Дыхание 4-6 на спине",
        "description": "Лёжа, одна рука на животе. Вдох на 4, выдох на 6. 8 циклов. Снижает «мне ничего не хочется» и готовит к паре ленивых подходов.",
        "categories": ["Для кора", "Для ленивых"],
    },
]


def run():
    db = SessionLocal()
    try:
        for name in CATEGORIES:
            if not db.scalar(select(Category).where(Category.name == name)):
                db.add(Category(id=new_id(), name=name))
        db.flush()
        by_name = {item.name: item for item in db.scalars(select(Category)).all()}
        existing = db.scalar(select(Exercise).where(Exercise.is_custom.is_(False), Exercise.user_id.is_(None)))
        if not existing:
            for item in EXERCISES:
                exercise = Exercise(
                    id=new_id(),
                    title=item["title"],
                    description=item["description"],
                    media_type="IMAGE",
                    is_custom=False,
                )
                db.add(exercise)
                db.flush()
                for name in item["categories"]:
                    db.add(CategoryOnExercise(exercise_id=exercise.id, category_id=by_name[name].id))
        user = db.scalar(select(User).where(User.email == "lazy@lazyfit.app"))
        now = datetime.utcnow()
        if user:
            user.name = "Ленивый чемпион"
            user.target_goal = "LOSE_WEIGHT"
            user.updated_at = now
        else:
            db.add(
                User(
                    id=new_id(),
                    email="lazy@lazyfit.app",
                    name="Ленивый чемпион",
                    email_verified=now,
                    phone="+79990000000",
                    phone_verified=now,
                    target_goal="LOSE_WEIGHT",
                    created_at=now,
                    updated_at=now,
                )
            )
        db.commit()
        print("LazyFit seed ready")
    finally:
        db.close()


if __name__ == "__main__":
    run()
