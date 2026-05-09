"""
Productivity Hub - Database Models
数据库模型
"""

from datetime import datetime, timedelta
from typing import Optional, List
from dataclasses import dataclass, field
from enum import Enum
import json
import uuid


class TaskStatus(Enum):
    """任务状态"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """任务优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Category(Enum):
    """分类"""
    WORK = "work"
    LIFE = "life"
    STUDY = "study"
    HEALTH = "health"
    OTHER = "other"


@dataclass
class Task:
    """任务"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    category: Category = Category.OTHER
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_minutes: int = 30
    actual_minutes: int = 0
    subtasks: List[dict] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status.value,
            "priority": self.priority.value,
            "category": self.category.value,
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "estimated_minutes": self.estimated_minutes,
            "actual_minutes": self.actual_minutes,
            "subtasks": self.subtasks
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        return cls(
            id=data.get("id", str(uuid.uuid4())[:8]),
            title=data.get("title", ""),
            description=data.get("description", ""),
            status=TaskStatus(data.get("status", "todo")),
            priority=TaskPriority(data.get("priority", "medium")),
            category=Category(data.get("category", "other")),
            tags=data.get("tags", []),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else datetime.now(),
            due_date=datetime.fromisoformat(data["due_date"]) if data.get("due_date") else None,
            completed_at=datetime.fromisoformat(data["completed_at"]) if data.get("completed_at") else None,
            estimated_minutes=data.get("estimated_minutes", 30),
            actual_minutes=data.get("actual_minutes", 0),
            subtasks=data.get("subtasks", [])
        )


@dataclass
class PomodoroSession:
    """番茄钟会话"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    task_id: Optional[str] = None
    duration: int = 25  # 分钟
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    paused_minutes: int = 0
    is_break: bool = False
    was_completed: bool = False
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "task_id": self.task_id,
            "duration": self.duration,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "paused_minutes": self.paused_minutes,
            "is_break": self.is_break,
            "was_completed": self.was_completed
        }


@dataclass
class HealthLog:
    """健康日志"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    date: datetime = field(default_factory=datetime.now)
    water_glasses: int = 0  # 喝水量（杯）
    sleep_hours: float = 0
    exercise_minutes: int = 0
    steps: int = 0
    mood: int = 3  # 1-5 心情评分
    notes: str = ""
    reminders_enabled: bool = True
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "date": self.date.isoformat(),
            "water_glasses": self.water_glasses,
            "sleep_hours": self.sleep_hours,
            "exercise_minutes": self.exercise_minutes,
            "steps": self.steps,
            "mood": self.mood,
            "notes": self.notes,
            "reminders_enabled": self.reminders_enabled
        }


@dataclass
class StudyPlan:
    """学习计划"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    subject: str = ""
    target_date: Optional[datetime] = None
    total_hours: int = 0
    completed_hours: float = 0
    daily_goal_minutes: int = 120
    streak_days: int = 0
    last_study_date: Optional[datetime] = None
    topics: List[dict] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "subject": self.subject,
            "target_date": self.target_date.isoformat() if self.target_date else None,
            "total_hours": self.total_hours,
            "completed_hours": self.completed_hours,
            "daily_goal_minutes": self.daily_goal_minutes,
            "streak_days": self.streak_days,
            "last_study_date": self.last_study_date.isoformat() if self.last_study_date else None,
            "topics": self.topics
        }
    
    @property
    def progress_percent(self) -> float:
        if self.total_hours == 0:
            return 0
        return min(100, self.completed_hours / self.total_hours * 100)


@dataclass
class Goal:
    """目标"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    description: str = ""
    category: Category = Category.OTHER
    target_date: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    milestones: List[dict] = field(default_factory=list)
    progress: int = 0  # 0-100
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category.value,
            "target_date": self.target_date.isoformat() if self.target_date else None,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "milestones": self.milestones,
            "progress": self.progress
        }


class Database:
    """简单文件数据库"""
    
    def __init__(self, db_path: str = "data/productivity.db"):
        self.db_path = db_path
        self.tasks: List[Task] = []
        self.pomodoro_sessions: List[PomodoroSession] = []
        self.health_logs: List[HealthLog] = []
        self.study_plans: List[StudyPlan] = []
        self.goals: List[Goal] = []
        self._load()
    
    def _load(self):
        """加载数据"""
        import os
        os.makedirs("data", exist_ok=True)
        
        try:
            with open(self.db_path, "r") as f:
                data = json.load(f)
                self.tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
                self.pomodoro_sessions = [PomodoroSession(**s) for s in data.get("pomodoro", [])]
                self.health_logs = [HealthLog(**h) for h in data.get("health", [])]
                self.study_plans = [StudyPlan(**s) for s in data.get("study_plans", [])]
                self.goals = [Goal(**g) for g in data.get("goals", [])]
        except FileNotFoundError:
            pass
    
    def save(self):
        """保存数据"""
        import os
        os.makedirs("data", exist_ok=True)
        
        data = {
            "tasks": [t.to_dict() for t in self.tasks],
            "pomodoro": [p.to_dict() for p in self.pomodoro_sessions],
            "health": [h.to_dict() for h in self.health_logs],
            "study_plans": [s.to_dict() for s in self.study_plans],
            "goals": [g.to_dict() for g in self.goals]
        }
        
        with open(self.db_path, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    # 任务操作
    def add_task(self, task: Task):
        self.tasks.append(task)
        self.save()
        return task
    
    def get_tasks(self, status: Optional[TaskStatus] = None, 
                  category: Optional[Category] = None) -> List[Task]:
        result = self.tasks
        if status:
            result = [t for t in result if t.status == status]
        if category:
            result = [t for t in result if t.category == category]
        return result
    
    def complete_task(self, task_id: str):
        for task in self.tasks:
            if task.id == task_id:
                task.status = TaskStatus.DONE
                task.completed_at = datetime.now()
                self.save()
                return task
        return None
    
    # 健康日志
    def log_health(self, log: HealthLog):
        # 检查今日是否已有记录
        today = datetime.now().date()
        for existing in self.health_logs:
            if existing.date.date() == today:
                # 更新现有记录
                existing.water_glasses = log.water_glasses
                existing.sleep_hours = log.sleep_hours
                existing.exercise_minutes = log.exercise_minutes
                existing.steps = log.steps
                existing.mood = log.mood
                existing.notes = log.notes
                self.save()
                return existing
        
        self.health_logs.append(log)
        self.save()
        return log
    
    def get_health_stats(self, days: int = 7) -> dict:
        cutoff = datetime.now() - timedelta(days=days)
        recent = [h for h in self.health_logs if h.date > cutoff]
        
        if not recent:
            return {"avg_mood": 0, "avg_sleep": 0, "total_exercise": 0, "avg_water": 0}
        
        return {
            "avg_mood": sum(h.mood for h in recent) / len(recent),
            "avg_sleep": sum(h.sleep_hours for h in recent) / len(recent),
            "total_exercise": sum(h.exercise_minutes for h in recent),
            "avg_water": sum(h.water_glasses for h in recent) / len(recent),
            "days_logged": len(recent)
        }
    
    # 学习计划
    def add_study_plan(self, plan: StudyPlan):
        self.study_plans.append(plan)
        self.save()
        return plan
    
    def update_study_progress(self, plan_id: str, minutes: int):
        for plan in self.study_plans:
            if plan.id == plan_id:
                plan.completed_hours += minutes / 60
                plan.last_study_date = datetime.now()
                self.save()
                return plan
        return None
    
    # 目标
    def add_goal(self, goal: Goal):
        self.goals.append(goal)
        self.save()
        return goal
    
    def update_goal_progress(self, goal_id: str, progress: int):
        for goal in self.goals:
            if goal.id == goal_id:
                goal.progress = min(100, max(0, progress))
                if goal.progress == 100:
                    goal.completed_at = datetime.now()
                self.save()
                return goal
        return None


# 全局数据库实例
db = Database()
