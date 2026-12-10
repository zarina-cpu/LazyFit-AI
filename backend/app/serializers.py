from datetime import datetime

from app.models import Comment, Exercise, User, WorkoutLog


def iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return value.isoformat()


def serialize_exercise(exercise: Exercise) -> dict:
    categories = [
        link.category.name
        for link in (exercise.category_links or [])
        if link.category and link.category.name
    ]
    return {
        "id": exercise.id,
        "title": exercise.title,
        "description": exercise.description,
        "mediaUrl": exercise.media_url,
        "mediaType": exercise.media_type,
        "demoFrameA": exercise.demo_frame_a,
        "demoFrameB": exercise.demo_frame_b,
        "sourceUrl": exercise.source_url,
        "isCustom": bool(exercise.is_custom),
        "userId": exercise.user_id,
        "categories": categories,
    }


def serialize_comment(comment: Comment) -> dict:
    return {
        "id": comment.id,
        "userId": comment.user_id,
        "contextType": comment.context_type,
        "contextId": comment.context_id,
        "text": comment.text,
        "createdAt": iso(comment.created_at),
    }


def serialize_log(log: WorkoutLog) -> dict:
    return {
        "id": log.id,
        "userId": log.user_id,
        "exerciseId": log.exercise_id,
        "date": log.date,
        "done": bool(log.done),
        "createdAt": iso(log.created_at),
    }


def serialize_user_public(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "targetGoal": user.target_goal,
    }
