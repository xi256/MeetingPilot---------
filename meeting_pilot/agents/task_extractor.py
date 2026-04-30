from crewai import Agent
from langchain_anthropic import ChatAnthropic
from config import load_config


class TaskExtractorAgent:
    """任务拆解员 Agent"""

    def __init__(self):
        config = load_config()
        self.llm = ChatAnthropic(
            model=config["claude"]["model"],
            anthropic_api_key=config["claude"]["api_key"],
            max_tokens_to_sample=config["claude"]["max_tokens"],
        )

    def create_agent(self):
        return Agent(
            role="任务拆解员",
            goal="从讨论中识别待办任务并分配负责人",
            backstory="你是一个高效的项目管理专家，擅长将口头讨论转化为"
                      "清晰、可执行的任务，并匹配合适的负责人。",
            verbose=True,
            llm=self.llm,
        )

    def process(self, transcription: str, summary: dict) -> list:
        """从会议内容中提取任务列表"""
        agent = self.create_agent()
        prompt = f"""
请分析以下会议内容，提取待办任务并分配负责人：

会议转录：
{transcription}

会议摘要：
{summary}

请为每个任务指定：
- 任务描述
- 负责人（从参会人员中选择或推断）
- 建议截止时间（根据上下文推断）

请以 JSON 数组格式输出：
[
    {{
        "task": "任务描述",
        "assignee": "负责人姓名",
        "deadline": "截止时间（如：本周五）"
    }}
]

如果会议中没有明确提到待办，请从讨论中推断合理的行动项。
"""
        result = agent.execute_task(prompt)
        return result