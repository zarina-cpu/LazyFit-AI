from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db import Base


def new_id():
    return str(uuid4())


class User(Base):
    __tablename__ = "User"

    id = Column(String, primary_key=True, default=new_id)
    name = Column(String, nullable=True)
    email = Column(String, unique=True, nullable=True)
    email_verified = Column("emailVerified", DateTime, nullable=True)
    phone = Column(String, unique=True, nullable=True)
    phone_verified = Column("phoneVerified", DateTime, nullable=True)
    image = Column(String, nullable=True)
    target_goal = Column("targetGoal", String, default="MAINTAIN")
    created_at = Column("createdAt", DateTime, default=datetime.utcnow)
    updated_at = Column("updatedAt", DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    exercises = relationship("Exercise", back_populates="user")
    workout_plans = relationship("WorkoutPlan", back_populates="user")
    comments = relationship("Comment", back_populates="user")
    logs = relationship("WorkoutLog", back_populates="user")


class OtpVerification(Base):
    __tablename__ = "OtpVerification"

    id = Column(String, primary_key=True, default=new_id)
    phone = Column(String, nullable=False)
    code = Column(String, nullable=False)
    expires_at = Column("expiresAt", DateTime, nullable=False)
    created_at = Column("createdAt", DateTime, default=datetime.utcnow)


class Category(Base):
    __tablename__ = "Category"

    id = Column(String, primary_key=True, default=new_id)
    name = Column(String, unique=True, nullable=False)

    links = relationship("CategoryOnExercise", back_populates="category")


class Exercise(Base):
    __tablename__ = "Exercise"

    id = Column(String, primary_key=True, default=new_id)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    media_url = Column("mediaUrl", String, nullable=True)
    media_type = Column("mediaType", String, nullable=True)
    demo_frame_a = Column("demoFrameA", String, nullable=True)
    demo_frame_b = Column("demoFrameB", String, nullable=True)
    source_url = Column("sourceUrl", String, nullable=True)
    is_custom = Column("isCustom", Boolean, default=False)
    user_id = Column("userId", ForeignKey("User.id"), nullable=True)

    user = relationship("User", back_populates="exercises")
    category_links = relationship(
        "CategoryOnExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )


class CategoryOnExercise(Base):
    __tablename__ = "CategoriesOnExercises"

    exercise_id = Column("exerciseId", ForeignKey("Exercise.id", ondelete="CASCADE"), primary_key=True)
    category_id = Column("categoryId", ForeignKey("Category.id", ondelete="CASCADE"), primary_key=True)

    exercise = relationship("Exercise", back_populates="category_links")
    category = relationship("Category", back_populates="links")


class WorkoutPlan(Base):
    __tablename__ = "WorkoutPlan"

    id = Column(String, primary_key=True, default=new_id)
    user_id = Column("userId", ForeignKey("User.id", ondelete="CASCADE"))
    created_at = Column("createdAt", DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="workout_plans")
    days = relationship("WorkoutDay", back_populates="workout_plan", cascade="all, delete-orphan")


class WorkoutDay(Base):
    __tablename__ = "WorkoutDay"

    id = Column(String, primary_key=True, default=new_id)
    plan_id = Column("planId", ForeignKey("WorkoutPlan.id", ondelete="CASCADE"))
    day_of_week = Column("dayOfWeek", Integer, nullable=False)
    notes = Column(String, nullable=True)

    workout_plan = relationship("WorkoutPlan", back_populates="days")
    exercise_links = relationship(
        "WorkoutDayExercise",
        back_populates="workout_day",
        cascade="all, delete-orphan",
    )


class WorkoutDayExercise(Base):
    __tablename__ = "WorkoutDayToExercise"

    workout_day_id = Column("workoutDayId", ForeignKey("WorkoutDay.id", ondelete="CASCADE"), primary_key=True)
    exercise_id = Column("exerciseId", ForeignKey("Exercise.id", ondelete="CASCADE"), primary_key=True)
    order = Column(Integer, nullable=False)

    workout_day = relationship("WorkoutDay", back_populates="exercise_links")
    exercise = relationship("Exercise")


class Comment(Base):
    __tablename__ = "Comment"

    id = Column(String, primary_key=True, default=new_id)
    user_id = Column("userId", ForeignKey("User.id", ondelete="CASCADE"))
    context_type = Column("contextType", String, nullable=False)
    context_id = Column("contextId", String, nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column("createdAt", DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="comments")


class WorkoutLog(Base):
    __tablename__ = "WorkoutLog"
    __table_args__ = (UniqueConstraint("userId", "exerciseId", "date", name="WorkoutLog_userId_exerciseId_date_key"),)

    id = Column(String, primary_key=True, default=new_id)
    user_id = Column("userId", ForeignKey("User.id", ondelete="CASCADE"))
    exercise_id = Column("exerciseId", ForeignKey("Exercise.id", ondelete="CASCADE"))
    date = Column(String, nullable=False)
    done = Column(Boolean, default=True)
    created_at = Column("createdAt", DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="logs")
    exercise = relationship("Exercise")
