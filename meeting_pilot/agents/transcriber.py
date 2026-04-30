from crewai import Agent
from langchain_anthropic import ChatAnthropic
from config import load_config


class TranscriberAgent:
    """会议转录员 Agent"""

    def __init__(self):
        config = load_config()
        self.llm = ChatAnthropic(
            model=config["claude"]["model"],
            anthropic_api_key=config["claude"]["api_key"],
            max_tokens_to_sample=config["claude"]["max_tokens"],
        )

    def create_agent(self):
        return Agent(
            role="会议转录员",
            goal="将音频或文字转换为结构化会议记录",
            backstory="你是一个专业的会议记录助手，擅长从原始输入中提取关键信息，"
                      "包括发言人、观点、讨论内容等。",
            verbose=True,
            llm=self.llm,
        )

    def process(self, content: str) -> str:
        """处理输入内容，返回结构化转录"""
        agent = self.create_agent()
        prompt = f"""
请将以下会议内容转换为结构化转录格式：

原始内容：
{content}

请按以下格式输出：
1. 会议基本信息（时间、参会人员）
2. 发言人及其观点
3. 关键讨论点
4. 会议结论

只输出结构化内容，不要额外解释。
"""
        result = agent.execute_task(prompt)
        return result