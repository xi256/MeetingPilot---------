# MeetingPilot - 智能会议纪要与任务分发助手

基于 CrewAI + Claude 的多 Agent 会议处理系统

## 功能特性

- 🎙️ 多格式输入：支持文本、音频转录
- 📝 智能转录：自动识别发言人、观点、关键讨论
- 📊 会议摘要：提取决策点、关键议题、待解决问题
- ✅ 任务拆解：从讨论中自动识别待办并分配负责人
- ✉️ 自动通知：通过企业微信自动通知任务负责人
- 🔄 多 Agent 协作：转录 → 摘要 → 任务 → 通知 完整流程

## 项目结构

```
meeting_pilot/
├── agents/              # CrewAI Agent 定义
│   ├── transcriber.py   # 转录 Agent
│   ├── summarizer.py    # 摘要 Agent
│   ├── task_extractor.py # 任务提取 Agent
│   └── notifier.py      # 通知 Agent
├── tools/               # 工具函数
│   ├── wechat_work.py   # 企微 API
│   └── text_processor.py # 文本处理
├── config/              # 配置
│   └── settings.yaml    # 配置文件
├── services/            # 服务层
├── examples/            # 示例
├── main.py              # 命令行入口
└── api.py               # API 入口
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填入你的 API Key
```

需要配置：
- `CLAUDE_API_KEY` - Claude API Key
- `WECOM_CORP_ID` - 企业微信 Corp ID
- `WECOM_CORP_SECRET` - 企业微信 Secret
- `WECOM_AGENT_ID` - 企业微信 Agent ID

### 3. 运行

**命令行模式：**
```bash
python main.py examples/sample_meeting.txt
```

**API 模式：**
```bash
python api.py
```

## 使用示例

```python
from main import MeetingPilot

pilot = MeetingPilot()
result = pilot.process_meeting("会议内容...", notify=True)
```

## API 接口

- `POST /api/meeting/process` - 处理会议内容
- `GET /api/health` - 健康检查