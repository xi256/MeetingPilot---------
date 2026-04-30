from crewai import Agent
from langchain_anthropic import ChatAnthropic
from config import load_config


class SummarizerAgent:
    """会议摘要员 Agent"""

    def __init__(self):
        config = load_config()
        self.llm = ChatAnthropic(
            model=config["claude"]["model"],
            anthropic_api_key=config["claude"]["api_key"],
            max_tokens_to_sample=config["claude"]["max_tokens"],
        )

    def create_agent(self):
        return Agent(
            role="会议摘要员",
            goal="从转录内容中提取决策点和关键讨论",
            backstory="你是一个经验丰富的会议分析师，擅长识别重要决策、"
                      "共识达成点以及需要关注的议题。",
            verbose=True,
            llm=self.llm,
        )

    def process(self, transcription: str) -> dict:
        """分析转录内容，提取决策点和关键议题"""
        agent = self.create_agent()
        prompt = f"""
请分析以下会议转录内容，提取：

1. 决策点（会议做出了什么决定）
2. 关键讨论议题
3. 达成的共识
4. 待解决问题

会议转录内容：
{transcription}

请以 JSON 格式输出：
{{
    "decisions": ["决策1", "决策2"],
    "key_topics": ["议题1", "议题2"],
    "agreements": ["共识1", "共识2"],
    "pending_issues": ["待解决1", "待解决2"]
}}
"""
        result = agent.execute_task(prompt)
        return result