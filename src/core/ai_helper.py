"""
Productivity Hub - AI Helper Module
AI智能助手模块
"""

import re
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class AIHelper:
    """AI助手"""
    
    def __init__(self):
        self.conversation_history = []
    
    def parse_natural_date(self, text: str) -> Optional[datetime]:
        """解析自然语言日期"""
        text = text.lower()
        now = datetime.now()
        
        # 今天/明天/后天
        if "今天" in text or "today" in text:
            return now
        if "明天" in text or "tomorrow" in text:
            return now + timedelta(days=1)
        if "后天" in text or "day after tomorrow" in text:
            return now + timedelta(days=2)
        
        # 一周后/一个月后
        if "周后" in text or "week later" in text:
            return now + timedelta(weeks=1)
        if "月后" in text or "month later" in text:
            return now + timedelta(days=30)
        
        # 具体天数
        days_match = re.search(r"(\d+)\s*天", text)
        if days_match:
            days = int(days_match.group(1))
            return now + timedelta(days=days)
        
        return None
    
    def decompose_goal(self, goal: str) -> List[Dict]:
        """分解目标为子任务"""
        # 模拟AI分解逻辑
        subtasks = []
        
        # 通用分解模板
        templates = [
            {"title": f"研究 {goal} 的基础知识", "duration": 30, "priority": "high"},
            {"title": f"制定 {goal} 的学习计划", "duration": 20, "priority": "high"},
            {"title": f"开始实践 {goal}", "duration": 60, "priority": "medium"},
            {"title": f"总结 {goal} 的学习成果", "duration": 30, "priority": "medium"},
            {"title": f"分享 {goal} 的经验", "duration": 20, "priority": "low"},
        ]
        
        return templates
    
    def suggest_schedule(self, tasks: List[Dict], 
                        available_hours: float = 8) -> List[Dict]:
        """智能排程"""
        if not tasks:
            return []
        
        # 按优先级排序
        priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
        sorted_tasks = sorted(
            tasks,
            key=lambda t: priority_order.get(t.get("priority", "medium"), 2)
        )
        
        # 分配时间
        schedule = []
        remaining_hours = available_hours
        
        for task in sorted_tasks:
            duration_hours = task.get("estimated_minutes", 30) / 60
            
            if remaining_hours >= duration_hours:
                schedule.append({
                    **task,
                    "scheduled_duration": duration_hours,
                    "can_complete": True
                })
                remaining_hours -= duration_hours
            else:
                schedule.append({
                    **task,
                    "scheduled_duration": remaining_hours,
                    "can_complete": False,
                    "overflow": duration_hours - remaining_hours
                })
                break
        
        return schedule
    
    def analyze_productivity(self, pomodoro_sessions: List[Dict],
                           tasks: List[Dict]) -> Dict:
        """分析生产力"""
        if not pomodoro_sessions:
            return {
                "total_sessions": 0,
                "completion_rate": 0,
                "avg_focus_score": 0,
                "recommendations": ["开始使用番茄钟提升效率！"]
            }
        
        completed = sum(1 for s in pomodoro_sessions if s.get("was_completed"))
        total = len(pomodoro_sessions)
        
        # 计算专注分数
        focus_score = (completed / total * 100) if total > 0 else 0
        
        # 生成建议
        recommendations = []
        if focus_score < 60:
            recommendations.append("尝试减少干扰，专注完成每个番茄钟")
        if total < 4:
            recommendations.append("每天至少完成4个番茄钟效果最佳")
        if completed < total:
            recommendations.append("注意休息，不要连续工作超过2小时")
        
        # 任务完成率
        done_tasks = sum(1 for t in tasks if t.get("status") == "done")
        task_completion = (done_tasks / len(tasks) * 100) if tasks else 0
        
        return {
            "total_sessions": total,
            "completed_sessions": completed,
            "completion_rate": focus_score,
            "avg_focus_score": round(focus_score, 1),
            "task_completion_rate": round(task_completion, 1),
            "recommendations": recommendations
        }
    
    def generate_motivational_message(self) -> str:
        """生成激励消息"""
        messages = [
            "💪 坚持就是胜利，你已经走在正确的道路上！",
            "🎯 每一天都是进步，保持专注！",
            "🚀 小步快跑，大目标终会实现！",
            "⭐ 你比昨天的自己更厉害了！",
            "🔥 加油！成功就在眼前！",
            "🌟 专注每一个当下，成就更好的自己！",
            "✨ 今天的努力，明天的收获！",
            "🏆 坚持专注，你就是最棒的！"
        ]
        import random
        return random.choice(messages)
    
    def smart_reminder(self, context: Dict) -> Optional[str]:
        """智能提醒"""
        hour = datetime.now().hour
        health = context.get("health", {})
        
        # 时间段提醒
        if 9 <= hour < 11:
            if health.get("water_glasses", 0) < 2:
                return "💧 该喝水了！上午已经过了，喝杯水补充一下吧。"
        elif 11 <= hour < 13:
            if health.get("water_glasses", 0) < 3:
                return "💧 午餐前记得喝杯水哦！"
        elif 14 <= hour < 16:
            if health.get("water_glasses", 0) < 4:
                return "☕ 下午容易犯困，喝杯水提提神吧！"
        elif 17 <= hour < 19:
            return "🌙 下午工作辛苦了，注意休息眼睛！"
        elif 20 <= hour < 22:
            if health.get("exercise_minutes", 0) < 30:
                return "🏃 今天运动了吗？晚上适合轻度运动哦！"
        elif 22 <= hour:
            return "😴 早点休息，明天继续加油！"
        
        return None
    
    def parse_voice_command(self, command: str) -> Dict:
        """解析语音命令"""
        command = command.lower()
        
        # 添加任务
        if any(kw in command for kw in ["添加", "新建", "创建", "加"]):
            # 提取任务名称
            patterns = [
                r"(?:添加|新建|创建).*?([^\s]{2,20})",
                r"([^\s]{2,20})(?:任务|事)",
            ]
            for pattern in patterns:
                match = re.search(pattern, command)
                if match:
                    return {"action": "add_task", "title": match.group(1)}
        
        # 完成任务
        if any(kw in command for kw in ["完成", "做完了", "搞定"]):
            return {"action": "complete_task"}
        
        # 查询状态
        if any(kw in command for kw in ["还有", "多少", "状态"]):
            return {"action": "query_status"}
        
        # 番茄钟
        if "番茄" in command or "专注" in command:
            return {"action": "start_pomodoro"}
        
        return {"action": "unknown", "original": command}


# 全局AI助手实例
ai_helper = AIHelper()
