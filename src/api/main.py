"""
Productivity Hub - FastAPI Backend
FastAPI 后端服务
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uvicorn

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.database import (
    Database, Task, TaskStatus, TaskPriority, Category,
    PomodoroSession, HealthLog, StudyPlan, Goal
)
from src.core.ai_helper import AIHelper

# 初始化
app = FastAPI(title="Productivity Hub API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局实例
db = Database()
ai = AIHelper()


# ==================== 请求模型 ====================

class TaskCreate(BaseModel):
    title: str
    description: str = ""
    priority: str = "medium"
    category: str = "other"
    due_date: Optional[str] = None
    estimated_minutes: int = 30


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    category: Optional[str] = None
    progress: Optional[int] = None


class HealthLogCreate(BaseModel):
    water_glasses: int = 0
    sleep_hours: float = 0
    exercise_minutes: int = 0
    steps: int = 0
    mood: int = 3
    notes: str = ""


class StudyPlanCreate(BaseModel):
    title: str
    subject: str = ""
    total_hours: int = 100
    daily_goal_minutes: int = 120


class GoalCreate(BaseModel):
    title: str
    description: str = ""
    category: str = "other"
    target_date: Optional[str] = None


class PomodoroStart(BaseModel):
    task_id: Optional[str] = None
    duration: int = 25


class AICommand(BaseModel):
    command: str


# ==================== 任务接口 ====================

@app.get("/")
async def root():
    return {"message": "Productivity Hub API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy", "time": datetime.now().isoformat()}


# 任务管理
@app.get("/api/tasks")
async def get_tasks(status: Optional[str] = None, category: Optional[str] = None):
    task_status = TaskStatus(status) if status else None
    task_category = Category(category) if category else None
    tasks = db.get_tasks(status=task_status, category=task_category)
    return {"tasks": [t.to_dict() for t in tasks]}


@app.post("/api/tasks")
async def create_task(task: TaskCreate):
    new_task = Task(
        title=task.title,
        description=task.description,
        priority=TaskPriority(task.priority),
        category=Category(task.category),
        estimated_minutes=task.estimated_minutes
    )
    if task.due_date:
        new_task.due_date = datetime.fromisoformat(task.due_date)
    
    result = db.add_task(new_task)
    return {"task": result.to_dict(), "message": "任务创建成功"}


@app.put("/api/tasks/{task_id}")
async def update_task(task_id: str, update: TaskUpdate):
    for task in db.tasks:
        if task.id == task_id:
            if update.title is not None:
                task.title = update.title
            if update.description is not None:
                task.description = update.description
            if update.status:
                task.status = TaskStatus(update.status)
            if update.priority:
                task.priority = TaskPriority(update.priority)
            if update.category:
                task.category = Category(update.category)
            db.save()
            return {"task": task.to_dict(), "message": "任务更新成功"}
    raise HTTPException(status_code=404, detail="任务不存在")


@app.post("/api/tasks/{task_id}/complete")
async def complete_task(task_id: str):
    result = db.complete_task(task_id)
    if result:
        return {"task": result.to_dict(), "message": "任务已完成", "motivation": ai.generate_motivational_message()}
    raise HTTPException(status_code=404, detail="任务不存在")


@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: str):
    for i, task in enumerate(db.tasks):
        if task.id == task_id:
            db.tasks.pop(i)
            db.save()
            return {"message": "任务已删除"}
    raise HTTPException(status_code=404, detail="任务不存在")


# ==================== 番茄钟接口 ====================

@app.post("/api/pomodoro/start")
async def start_pomodoro(data: PomodoroStart):
    session = PomodoroSession(
        task_id=data.task_id,
        duration=data.duration
    )
    db.pomodoro_sessions.append(session)
    db.save()
    return {
        "session": session.to_dict(),
        "message": f"番茄钟开始！专注{data.duration}分钟 💪"
    }


@app.post("/api/pomodoro/{session_id}/complete")
async def complete_pomodoro(session_id: str):
    for session in db.pomodoro_sessions:
        if session.id == session_id:
            session.completed_at = datetime.now()
            session.was_completed = True
            db.save()
            
            # 如果关联了任务，询问是否标记完成
            motivation = ai.generate_motivational_message()
            return {
                "session": session.to_dict(),
                "message": f"🎉 番茄钟完成！休息一下吧",
                "motivation": motivation
            }
    raise HTTPException(status_code=404, detail="会话不存在")


@app.get("/api/pomodoro/stats")
async def pomodoro_stats():
    sessions = [s.to_dict() for s in db.pomodoro_sessions[-20:]]  # 最近20个
    tasks = [t.to_dict() for t in db.tasks]
    analysis = ai.analyze_productivity(sessions, tasks)
    return analysis


# ==================== 健康日志接口 ====================

@app.post("/api/health/log")
async def log_health(data: HealthLogCreate):
    log = HealthLog(
        water_glasses=data.water_glasses,
        sleep_hours=data.sleep_hours,
        exercise_minutes=data.exercise_minutes,
        steps=data.steps,
        mood=data.mood,
        notes=data.notes
    )
    result = db.log_health(log)
    return {"log": result.to_dict(), "message": "健康日志已记录"}


@app.get("/api/health/stats")
async def health_stats(days: int = 7):
    stats = db.get_health_stats(days=days)
    reminder = ai.smart_reminder({"health": stats})
    return {**stats, "reminder": reminder}


# ==================== 学习计划接口 ====================

@app.get("/api/study/plans")
async def get_study_plans():
    return {"plans": [p.to_dict() for p in db.study_plans]}


@app.post("/api/study/plans")
async def create_study_plan(plan: StudyPlanCreate):
    new_plan = StudyPlan(
        title=plan.title,
        subject=plan.subject,
        total_hours=plan.total_hours,
        daily_goal_minutes=plan.daily_goal_minutes
    )
    result = db.add_study_plan(new_plan)
    return {"plan": result.to_dict(), "message": "学习计划创建成功"}


@app.post("/api/study/plans/{plan_id}/progress")
async def update_study_progress(plan_id: str, minutes: int):
    result = db.update_study_progress(plan_id, minutes)
    if result:
        return {
            "plan": result.to_dict(),
            "message": f"已记录{minutes}分钟学习"
        }
    raise HTTPException(status_code=404, detail="计划不存在")


# ==================== 目标接口 ====================

@app.get("/api/goals")
async def get_goals():
    return {"goals": [g.to_dict() for g in db.goals]}


@app.post("/api/goals")
async def create_goal(goal: GoalCreate):
    new_goal = Goal(
        title=goal.title,
        description=goal.description,
        category=Category(goal.category)
    )
    if goal.target_date:
        new_goal.target_date = datetime.fromisoformat(goal.target_date)
    result = db.add_goal(new_goal)
    return {"goal": result.to_dict(), "message": "目标创建成功"}


@app.put("/api/goals/{goal_id}/progress")
async def update_goal_progress(goal_id: str, progress: int):
    result = db.update_goal_progress(goal_id, progress)
    if result:
        return {"goal": result.to_dict(), "message": f"进度已更新为{progress}%"}
    raise HTTPException(status_code=404, detail="目标不存在")


# ==================== AI助手接口 ====================

@app.post("/api/ai/command")
async def ai_command(cmd: AICommand):
    result = ai.parse_voice_command(cmd.command)
    
    if result["action"] == "add_task":
        return {
            "action": "add_task",
            "message": f"好的，我来创建任务：{result.get('title', '新任务')}",
            "data": {"title": result.get("title", "新任务")}
        }
    
    elif result["action"] == "complete_task":
        # 找到最近一个TODO任务
        todos = db.get_tasks(status=TaskStatus.TODO)
        if todos:
            return {
                "action": "complete_task",
                "message": f"好的，要标记「{todos[0].title}」为完成吗？",
                "data": {"task_id": todos[0].id}
            }
        return {"action": "complete_task", "message": "没有待完成的任务"}
    
    elif result["action"] == "query_status":
        todos = db.get_tasks(status=TaskStatus.TODO)
        doing = db.get_tasks(status=TaskStatus.IN_PROGRESS)
        done = db.get_tasks(status=TaskStatus.DONE)
        return {
            "action": "query_status",
            "message": f"待办：{len(todos)} | 进行中：{len(doing)} | 已完成：{len(done)}",
            "data": {"todo": len(todos), "doing": len(doing), "done": len(done)}
        }
    
    elif result["action"] == "start_pomodoro":
        return {
            "action": "start_pomodoro",
            "message": "好的，开始一个25分钟的番茄钟！"
        }
    
    return {"action": "unknown", "message": "抱歉，我没理解你的意思"}


@app.get("/api/ai/motivation")
async def get_motivation():
    return {"message": ai.generate_motivational_message()}


# ==================== 仪表盘接口 ====================

@app.get("/api/dashboard")
async def get_dashboard():
    """获取仪表盘数据"""
    # 任务统计
    tasks = [t.to_dict() for t in db.tasks]
    todo_count = len([t for t in tasks if t["status"] == "todo"])
    doing_count = len([t for t in tasks if t["status"] == "in_progress"])
    done_count = len([t for t in tasks if t["status"] == "done"])
    
    # 健康统计
    health = db.get_health_stats(days=7)
    
    # 学习计划
    study_plans = [p.to_dict() for p in db.study_plans]
    
    # 今日番茄钟
    today_sessions = [
        s for s in db.pomodoro_sessions 
        if s.started_at.date() == datetime.now().date()
    ]
    today_pomodoros = len(today_sessions)
    completed_today = sum(1 for s in today_sessions if s.was_completed)
    
    return {
        "tasks": {
            "todo": todo_count,
            "in_progress": doing_count,
            "done": done_count,
            "total": len(tasks)
        },
        "health": health,
        "study": {
            "active_plans": len(study_plans),
            "plans": study_plans[:3]  # 只返回前3个
        },
        "pomodoro": {
            "today_count": today_pomodoros,
            "today_completed": completed_today,
            "total_sessions": len(db.pomodoro_sessions)
        },
        "date": datetime.now().isoformat(),
        "motivation": ai.generate_motivational_message()
    }


# ==================== 前端页面 ====================

@app.get("/app", response_class=HTMLResponse)
async def app_page():
    """返回单页应用"""
    return """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Productivity Hub - 效率中心</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body { font-family: 'Segoe UI', system-ui, sans-serif; }
            .gradient-bg { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
            .card { transition: all 0.3s; }
            .card:hover { transform: translateY(-2px); box-shadow: 0 10px 25px rgba(0,0,0,0.1); }
            .task-card { border-left: 4px solid #667eea; }
            .task-card.in-progress { border-left-color: #f59e0b; }
            .task-card.done { border-left-color: #22c55e; opacity: 0.7; }
        </style>
    </head>
    <body class="bg-gray-50 min-h-screen">
        <!-- 顶部导航 -->
        <nav class="gradient-bg text-white p-4 shadow-lg">
            <div class="container mx-auto flex justify-between items-center">
                <h1 class="text-2xl font-bold">🎯 Productivity Hub</h1>
                <div class="flex gap-4">
                    <span id="date" class="text-sm opacity-80"></span>
                </div>
            </div>
        </nav>

        <!-- 仪表盘 -->
        <div class="container mx-auto p-4">
            <!-- 统计卡片 -->
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                <div class="card bg-white rounded-xl p-4 shadow">
                    <div class="text-gray-500 text-sm">待办任务</div>
                    <div id="stat-todo" class="text-3xl font-bold text-blue-600">0</div>
                </div>
                <div class="card bg-white rounded-xl p-4 shadow">
                    <div class="text-gray-500 text-sm">进行中</div>
                    <div id="stat-doing" class="text-3xl font-bold text-amber-500">0</div>
                </div>
                <div class="card bg-white rounded-xl p-4 shadow">
                    <div class="text-gray-500 text-sm">已完成</div>
                    <div id="stat-done" class="text-3xl font-bold text-green-500">0</div>
                </div>
                <div class="card bg-white rounded-xl p-4 shadow">
                    <div class="text-gray-500 text-sm">今日番茄</div>
                    <div id="stat-pomodoro" class="text-3xl font-bold text-purple-500">0</div>
                </div>
            </div>

            <!-- 激励语 -->
            <div id="motivation" class="gradient-bg text-white rounded-xl p-4 mb-6 text-center text-lg">
                💪 加载中...
            </div>

            <div class="grid md:grid-cols-2 gap-6">
                <!-- 任务管理 -->
                <div class="card bg-white rounded-xl p-6 shadow">
                    <h2 class="text-xl font-bold mb-4">📋 任务管理</h2>
                    
                    <!-- 添加任务 -->
                    <div class="flex gap-2 mb-4">
                        <input id="task-input" type="text" placeholder="添加新任务..." 
                               class="flex-1 border rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500">
                        <select id="task-priority" class="border rounded-lg px-2 py-2">
                            <option value="low">低</option>
                            <option value="medium" selected>中</option>
                            <option value="high">高</option>
                            <option value="urgent">紧急</option>
                        </select>
                        <select id="task-category" class="border rounded-lg px-2 py-2">
                            <option value="other">其他</option>
                            <option value="work">工作</option>
                            <option value="study">学习</option>
                            <option value="health">健康</option>
                            <option value="life">生活</option>
                        </select>
                        <button onclick="addTask()" class="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600">
                            添加
                        </button>
                    </div>

                    <!-- 任务列表 -->
                    <div id="task-list" class="space-y-2 max-h-80 overflow-y-auto">
                        <div class="text-gray-400 text-center py-8">暂无任务</div>
                    </div>
                </div>

                <!-- 健康追踪 -->
                <div class="card bg-white rounded-xl p-6 shadow">
                    <h2 class="text-xl font-bold mb-4">🏃 健康追踪</h2>
                    
                    <div class="grid grid-cols-2 gap-4 mb-4">
                        <div>
                            <label class="text-sm text-gray-600">喝水量（杯）</label>
                            <input id="water-input" type="number" min="0" max="20" value="0" 
                                   class="w-full border rounded-lg px-3 py-2 mt-1">
                        </div>
                        <div>
                            <label class="text-sm text-gray-600">睡眠时长（小时）</label>
                            <input id="sleep-input" type="number" min="0" max="24" step="0.5" value="0"
                                   class="w-full border rounded-lg px-3 py-2 mt-1">
                        </div>
                        <div>
                            <label class="text-sm text-gray-600">运动时长（分钟）</label>
                            <input id="exercise-input" type="number" min="0" max="480" value="0"
                                   class="w-full border rounded-lg px-3 py-2 mt-1">
                        </div>
                        <div>
                            <label class="text-sm text-gray-600">心情（1-5）</label>
                            <select id="mood-input" class="w-full border rounded-lg px-3 py-2 mt-1">
                                <option value="1">😢 很差</option>
                                <option value="2">😕 较差</option>
                                <option value="3" selected>😐 一般</option>
                                <option value="4">🙂 不错</option>
                                <option value="5">😄 很好</option>
                            </select>
                        </div>
                    </div>
                    
                    <button onclick="logHealth()" class="w-full bg-green-500 text-white py-2 rounded-lg hover:bg-green-600">
                        记录健康数据
                    </button>

                    <!-- 健康提醒 -->
                    <div id="health-reminder" class="mt-4 p-3 bg-blue-50 rounded-lg text-blue-700 text-sm">
                        💡 点击记录后，我会给你健康建议
                    </div>
                </div>
            </div>

            <!-- 番茄钟 -->
            <div class="card bg-white rounded-xl p-6 shadow mt-6">
                <h2 class="text-xl font-bold mb-4">🍅 番茄钟</h2>
                <div class="flex items-center justify-center gap-8">
                    <div class="text-center">
                        <div id="pomodoro-timer" class="text-6xl font-bold text-purple-600">25:00</div>
                        <div id="pomodoro-status" class="text-gray-500 mt-2">准备开始</div>
                    </div>
                    <div class="flex gap-3">
                        <button id="pomodoro-start" onclick="startPomodoro()" 
                                class="bg-purple-500 text-white px-6 py-3 rounded-lg hover:bg-purple-600">
                            开始专注
                        </button>
                        <button id="pomodoro-complete" onclick="completePomodoro()" 
                                class="bg-green-500 text-white px-6 py-3 rounded-lg hover:bg-green-600 hidden">
                            完成
                        </button>
                    </div>
                </div>
            </div>

            <!-- 学习计划 -->
            <div class="card bg-white rounded-xl p-6 shadow mt-6">
                <h2 class="text-xl font-bold mb-4">📚 学习计划</h2>
                <div id="study-plans" class="space-y-3">
                    <div class="text-gray-400 text-center py-4">暂无学习计划</div>
                </div>
                <button onclick="showAddPlan()" class="mt-4 w-full border-2 border-dashed border-gray-300 rounded-lg py-3 text-gray-500 hover:border-gray-400">
                    + 添加学习计划
                </button>
            </div>
        </div>

        <script>
            const API = '/api';
            
            // 加载数据
            async function loadDashboard() {
                try {
                    const res = await fetch(API + '/dashboard');
                    const data = await res.json();
                    
                    document.getElementById('stat-todo').textContent = data.tasks.todo;
                    document.getElementById('stat-doing').textContent = data.tasks.in_progress;
                    document.getElementById('stat-done').textContent = data.tasks.done;
                    document.getElementById('stat-pomodoro').textContent = data.pomodoro.today_completed;
                    document.getElementById('motivation').textContent = data.motivation;
                    
                    const today = new Date().toLocaleDateString('zh-CN', {weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'});
                    document.getElementById('date').textContent = today;
                    
                    loadTasks();
                    loadHealth();
                    loadStudyPlans();
                } catch (e) {
                    console.error('加载失败', e);
                }
            }

            // 加载任务
            async function loadTasks() {
                try {
                    const res = await fetch(API + '/tasks');
                    const data = await res.json();
                    const tasks = data.tasks;
                    
                    const list = document.getElementById('task-list');
                    if (tasks.length === 0) {
                        list.innerHTML = '<div class="text-gray-400 text-center py-8">暂无任务</div>';
                        return;
                    }
                    
                    list.innerHTML = tasks.map(t => {
                        const priorityColors = {
                            low: 'bg-gray-100',
                            medium: 'bg-blue-100',
                            high: 'bg-orange-100',
                            urgent: 'bg-red-100'
                        };
                        const statusIcon = {
                            todo: '○',
                            in_progress: '◐',
                            done: '●'
                        };
                        return `
                            <div class="task-card p-3 bg-gray-50 rounded-lg ${t.status === 'in_progress' ? 'in-progress' : ''} ${t.status === 'done' ? 'done' : ''}">
                                <div class="flex justify-between items-center">
                                    <div class="flex items-center gap-2">
                                        <span class="cursor-pointer" onclick="updateTaskStatus('${t.id}')">${statusIcon[t.status]}</span>
                                        <span class="${t.status === 'done' ? 'line-through text-gray-400' : ''}">${t.title}</span>
                                    </div>
                                    <div class="flex items-center gap-2">
                                        <span class="text-xs px-2 py-1 rounded ${priorityColors[t.priority]}">${t.priority === 'urgent' ? '紧急' : t.priority === 'high' ? '高' : t.priority === 'medium' ? '中' : '低'}</span>
                                        <button onclick="deleteTask('${t.id}')" class="text-red-400 hover:text-red-600">×</button>
                                    </div>
                                </div>
                            </div>
                        `;
                    }).join('');
                } catch (e) {
                    console.error('加载任务失败', e);
                }
            }

            // 添加任务
            async function addTask() {
                const input = document.getElementById('task-input');
                const title = input.value.trim();
                if (!title) return;
                
                const priority = document.getElementById('task-priority').value;
                const category = document.getElementById('task-category').value;
                
                await fetch(API + '/tasks', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({title, priority, category})
                });
                
                input.value = '';
                loadDashboard();
            }

            // 更新任务状态
            async function updateTaskStatus(id) {
                await fetch(API + '/tasks/' + id + '/complete', {method: 'POST'});
                loadDashboard();
            }

            // 删除任务
            async function deleteTask(id) {
                await fetch(API + '/tasks/' + id, {method: 'DELETE'});
                loadDashboard();
            }

            // 记录健康
            async function logHealth() {
                const data = {
                    water_glasses: parseInt(document.getElementById('water-input').value) || 0,
                    sleep_hours: parseFloat(document.getElementById('sleep-input').value) || 0,
                    exercise_minutes: parseInt(document.getElementById('exercise-input').value) || 0,
                    mood: parseInt(document.getElementById('mood-input').value) || 3
                };
                
                await fetch(API + '/health/log', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                
                loadHealth();
            }

            // 加载健康数据
            async function loadHealth() {
                try {
                    const res = await fetch(API + '/health/stats');
                    const data = await res.json();
                    
                    const reminder = document.getElementById('health-reminder');
                    if (data.reminder) {
                        reminder.textContent = data.reminder;
                    } else {
                        reminder.innerHTML = `<strong>本周平均：</strong>睡眠${data.avg_sleep.toFixed(1)}h | 运动${data.total_exercise}分钟 | 心情${data.avg_mood.toFixed(1)}/5`;
                    }
                } catch (e) {
                    console.error('加载健康数据失败', e);
                }
            }

            // 番茄钟
            let pomodoroTimer = null;
            let pomodoroSeconds = 25 * 60;

            function startPomodoro() {
                document.getElementById('pomodoro-start').classList.add('hidden');
                document.getElementById('pomodoro-complete').classList.remove('hidden');
                document.getElementById('pomodoro-status').textContent = '专注中...';
                
                pomodoroTimer = setInterval(() => {
                    pomodoroSeconds--;
                    updatePomodoroDisplay();
                    
                    if (pomodoroSeconds <= 0) {
                        clearInterval(pomodoroTimer);
                        completePomodoro();
                    }
                }, 1000);
                
                fetch(API + '/pomodoro/start', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({duration: 25})
                });
            }

            function updatePomodoroDisplay() {
                const mins = Math.floor(pomodoroSeconds / 60);
                const secs = pomodoroSeconds % 60;
                document.getElementById('pomodoro-timer').textContent = 
                    `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
            }

            async function completePomodoro() {
                clearInterval(pomodoroTimer);
                pomodoroSeconds = 25 * 60;
                updatePomodoroDisplay();
                
                document.getElementById('pomodoro-start').classList.remove('hidden');
                document.getElementById('pomodoro-complete').classList.add('hidden');
                document.getElementById('pomodoro-status').textContent = '准备开始';
                
                loadDashboard();
                alert('🎉 恭喜！一个番茄钟完成！休息一下吧~');
            }

            // 学习计划
            async function loadStudyPlans() {
                try {
                    const res = await fetch(API + '/study/plans');
                    const data = await res.json();
                    const plans = data.plans;
                    
                    const container = document.getElementById('study-plans');
                    if (plans.length === 0) {
                        container.innerHTML = '<div class="text-gray-400 text-center py-4">暂无学习计划</div>';
                        return;
                    }
                    
                    container.innerHTML = plans.map(p => `
                        <div class="p-4 bg-blue-50 rounded-lg">
                            <div class="flex justify-between items-center">
                                <div>
                                    <strong>${p.title}</strong>
                                    <div class="text-sm text-gray-600">${p.subject}</div>
                                </div>
                                <div class="text-right">
                                    <div class="text-2xl font-bold text-blue-600">${p.progress_percent.toFixed(0)}%</div>
                                    <div class="text-xs text-gray-500">${p.completed_hours.toFixed(1)}/${p.total_hours}h</div>
                                </div>
                            </div>
                            <div class="mt-2 bg-blue-200 rounded-full h-2">
                                <div class="bg-blue-600 h-2 rounded-full" style="width: ${p.progress_percent}%"></div>
                            </div>
                        </div>
                    `).join('');
                } catch (e) {
                    console.error('加载学习计划失败', e);
                }
            }

            // 初始化
            loadDashboard();

            // Enter键添加任务
            document.getElementById('task-input').addEventListener('keypress', (e) => {
                if (e.key === 'Enter') addTask();
            });
        </script>
    </body>
    </html>
    """


if __name__ == "__main__":
    print("🚀 Productivity Hub 启动中...")
    print("📱 访问: http://localhost:8000/app")
    print("📚 API文档: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
