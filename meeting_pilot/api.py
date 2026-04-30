import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from main import MeetingPilot

app = FastAPI(title="MeetingPilot API", version="1.0.0")

pilot = MeetingPilot()


class MeetingRequest(BaseModel):
    content: str
    notify: bool = True


class Task(BaseModel):
    task: str
    assignee: str
    deadline: str


class MeetingResponse(BaseModel):
    transcription: str
    summary: dict
    tasks: List[Task]
    notify_result: Optional[dict] = None


@app.post("/api/meeting/process", response_model=MeetingResponse)
async def process_meeting(request: MeetingRequest):
    """处理会议内容"""
    try:
        result = pilot.process_meeting(request.content, request.notify)

        # 解析 tasks
        import json
        try:
            tasks = json.loads(result["tasks"]) if isinstance(result["tasks"], str) else result["tasks"]
            if isinstance(tasks, dict) and "tasks" in tasks:
                tasks = tasks["tasks"]
        except:
            tasks = result["tasks"] if isinstance(result["tasks"], list) else []

        return MeetingResponse(
            transcription=result["transcription"],
            summary=result["summary"],
            tasks=tasks,
            notify_result=result.get("notify_result"),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": "MeetingPilot"}


if __name__ == "__main__":
    import uvicorn
    config = __import__("config")
    cfg = config.load_config()
    uvicorn.run(
        app,
        host=cfg["app"]["host"],
        port=cfg["app"]["port"],
    )