import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents import (
    TranscriberAgent,
    SummarizerAgent,
    TaskExtractorAgent,
    NotifierAgent,
)
from tools import send_task_notification, extract_meeting_info


class MeetingPilot:
    """会议助手主类"""

    def __init__(self):
        self.transcriber = TranscriberAgent()
        self.summarizer = SummarizerAgent()
        self.task_extractor = TaskExtractorAgent()
        self.notifier = NotifierAgent()

    def process_meeting(self, content: str, notify: bool = True) -> dict:
        """处理会议内容"""
        print("=" * 50)
        print("🚀 开始处理会议内容...")
        print("=" * 50)

        # Step 1: 转录
        print("\n📝 Step 1: 转录会议内容...")
        transcription = self.transcriber.process(content)
        print(transcription)

        # Step 2: 摘要
        print("\n📊 Step 2: 生成会议摘要...")
        summary = self.summarizer.process(transcription)
        print(summary)

        # Step 3: 提取任务
        print("\n📋 Step 3: 提取任务列表...")
        meeting_info = extract_meeting_info(content)
        tasks_result = self.task_extractor.process(transcription, summary)
        print(tasks_result)

        # Step 4: 生成通知
        print("\n✉️  Step 4: 生成通知消息...")
        notifications = self.notifier.process(tasks_result, meeting_info)
        print(notifications)

        # Step 5: 发送通知
        if notify:
            print("\n📤 Step 5: 发送企微通知...")
            # 解析 tasks_result 为任务列表
            import json
            try:
                # 尝试解析为 JSON
                tasks_list = json.loads(tasks_result) if isinstance(tasks_result, str) else tasks_result
                if isinstance(tasks_list, dict) and "tasks" in tasks_list:
                    tasks_list = tasks_list["tasks"]
            except:
                tasks_list = tasks_result if isinstance(tasks_result, list) else []

            result = send_task_notification(tasks_list, meeting_info)
            print(f"发送结果: {result}")
        else:
            result = None

        return {
            "transcription": transcription,
            "summary": summary,
            "tasks": tasks_result,
            "notifications": notifications,
            "notify_result": result,
        }


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法: python main.py <会议内容文件路径>")
        print("或使用管道输入: cat meeting.txt | python main.py")
        sys.exit(1)

    file_path = sys.argv[1]

    # 支持文件路径或管道输入
    if file_path == "-":
        # 管道输入
        content = sys.stdin.read()
    else:
        # 读取文件
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

    pilot = MeetingPilot()
    result = pilot.process_meeting(content)

    print("\n" + "=" * 50)
    print("✅ 处理完成！")
    print("=" * 50)


if __name__ == "__main__":
    main()