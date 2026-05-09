# 🎯 Productivity Hub - AI Personal Productivity Center

> 工作 + 生活 + 学习 一站式效率管理系统 | 考研/工作/健康全覆盖

[![Stars](https://img.shields.io/github/stars/ENDcodeworld/productivity-hub?style=social)](https://github.com/ENDcodeworld/productivity-hub/stargazers)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 🎯 项目简介

Productivity Hub 是一个 AI 驱动的个人生产力管理系统，帮助用户：

- 📊 **工作管理** — 任务追踪、项目管理、番茄工作法
- 🏃 **健康管理** — 喝水提醒、休息提醒、运动追踪
- 📚 **学习提升** — 考研计划、技能学习、知识库
- 🎯 **目标达成** — 目标拆解、进度追踪、成就系统

---

## ✨ 核心功能

### 🖥️ 工作模块
| 功能 | 说明 |
|------|------|
| 任务看板 | 拖拽式任务管理（Todo/In Progress/Done） |
| 番茄钟 | 25分钟专注计时 + 休息提醒 |
| 项目管理 | 多项目管理 + 里程碑追踪 |
| 简历助手 | 简历生成 + 一键投递追踪 |

### 🏃 生活模块
| 功能 | 说明 |
|------|------|
| 健康提醒 | 喝水/吃饭/休息定时提醒 |
| 作息追踪 | 睡眠时间 + 起床时间记录 |
| 运动记录 | 每日步数/运动时长记录 |
| 情绪日志 | 每日心情记录 + 趋势分析 |

### 📚 学习模块
| 功能 | 说明 |
|------|------|
| 考研倒计时 | 目标日期倒计时 + 每日提醒 |
| 学习计划 | 科目计划 + 复习周期管理 |
| 专注计时 | 学习专注计时 + 效率统计 |
| 知识卡片 | 知识点收藏 + 间隔重复复习 |

---

## 🛠️ 技术栈

```
后端: Python 3.9+ | FastAPI | SQLAlchemy
数据库: SQLite (开发) | PostgreSQL (生产)
前端: HTML5 + TailwindCSS + JavaScript
AI集成: OpenAI API / 本地模型
通知: 邮件通知 / Web推送
```

---

## 🚀 快速开始

### 安装

```bash
git clone https://github.com/ENDcodeworld/productivity-hub.git
cd productivity-hub
pip install -r requirements.txt
```

### 运行

```bash
# 启动后端
python src/api/main.py

# 访问
# 前端: http://localhost:8000
# API文档: http://localhost:8000/docs
```

---

## 📂 项目结构

```
productivity-hub/
├── src/
│   ├── api/           # FastAPI 后端
│   ├── core/          # 核心逻辑
│   ├── models/        # 数据模型
│   └── templates/     # 前端模板
├── static/            # 静态资源
├── data/              # 数据存储
├── tests/             # 测试
└── README.md
```

---

## 🤖 AI 功能

### 智能任务分解
输入大目标，AI 自动拆解为可执行的小任务

### 智能提醒
根据您的习惯，AI 推荐最佳作息时间

### 学习助手
考研/学习问题 AI 随时解答

---

## 📊 数据面板预览

```
┌─────────────────────────────────────────────────────┐
│  🎯 今日目标                    📊 本周数据          │
├─────────────────────────────────────────────────────┤
│  ✓ 完成算法题 3/5              任务完成率: 85%     │
│  ✓ 复习单词 50/100            专注时长: 4.5h     │
│  ○ 面试练习 0/2                运动时长: 45min    │
│  ○ 论文进度 1/1                睡眠质量: 7.5h     │
└─────────────────────────────────────────────────────┘
```

---

## 🤝 贡献

欢迎提交 Issue 和 PR！

---

## 📜 许可证

MIT License — 详见 [LICENSE](LICENSE)

---

<p align="center">
  <strong>⭐ 如果对你有帮助，请给我们一个 Star！</strong>
</p>
