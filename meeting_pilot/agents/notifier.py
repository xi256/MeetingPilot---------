from crewai import Agent
from langchain_anthropic import ChatAnthropic
from config import load_config


class NotifierAgent:
    """任务通知员 Agent"""

    def __init__(self):
        config = load_config()
        self.llm = ChatAnthropic(
            model=config["claude"]["model"],
            anthropic_api_key=config["claude"]["api_key"],
            max_tokens_to_sample=config["claude"]["max_tokens"],
        )

    def create_agent(self):
        return Agent(
            role="任务通知员",
            goal="将任务准确通知给负责人，并生成友好的通知文案",
            backstory="你是一个可靠的通知专员，擅长生成清晰、友好的通知消息，"
                      "确保每个人都能及时收到任务并清楚了解自己的职责。",
            verbose=True,
            llm=self.llm,
        )

    def process(self, tasks: list, meeting_info: dict) -> list:
        """生成通知消息列表"""
        agent = self.create_agent()
        prompt = f"""
请为以下任务生成通知消息：

会议信息：
- 会议主题：{meeting_info.get('title', '未知')}
- 会议时间：{meeting_info.get('time', '未知')}

任务列表：
{tasks}

请为每个任务生成一条通知消息，格式如下：
[
    {{
        "assignee": "负责人",
        "message": "通知消息内容"
    }}
]

通知消息应该：
1. 简洁明了
2. 说明任务内容
3. 包含截止时间
4. 语气友好专业
"""
        result = agent.execute_task(prompt)
        return result