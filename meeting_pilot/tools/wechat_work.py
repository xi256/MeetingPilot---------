import json
import requests
from config import load_config


class WeComClient:
    """企业微信客户端"""

    def __init__(self):
        self.config = load_config()["wechat_work"]
        self.access_token = None

    def get_access_token(self) -> str:
        """获取 Access Token"""
        if self.access_token:
            return self.access_token

        url = "https://qyapi.weixin.qq.com/cgi-bin/gettoken"
        params = {
            "corpid": self.config["corp_id"],
            "corpsecret": self.config["corp_secret"],
        }
        response = requests.get(url, params=params)
        data = response.json()

        if data.get("errcode") == 0:
            self.access_token = data["access_token"]
            return self.access_token
        else:
            raise Exception(f"获取 Access Token 失败: {data}")

    def send_message(self, content: str, user_ids: list = None) -> dict:
        """发送文本消息到企业微信"""
        access_token = self.get_access_token()
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={access_token}"

        message = {
            "touser": "|".join(user_ids) if user_ids else "@all",
            "msgtype": "text",
            "agentid": self.config["agent_id"],
            "text": {"content": content},
        }

        response = requests.post(url, json=message)
        return response.json()

    def send_markdown(self, content: str, user_ids: list = None) -> dict:
        """发送 Markdown 消息到企业微信"""
        access_token = self.get_access_token()
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={access_token}"

        message = {
            "touser": "|".join(user_ids) if user_ids else "@all",
            "msgtype": "markdown",
            "agentid": self.config["agent_id"],
            "markdown": {"content": content},
        }

        response = requests.post(url, json=message)
        return response.json()


def send_task_notification(tasks: list, meeting_info: dict) -> dict:
    """发送任务通知到企业微信"""
    client = WeComClient()

    # 构建 Markdown 格式通知
    markdown_content = f"### 📋 {meeting_info.get('title', '会议纪要')}\n\n"
    markdown_content += f"**会议时间**: {meeting_info.get('time', '未知')}\n\n"
    markdown_content += "---\n\n"

    for i, task in enumerate(tasks, 1):
        task_text = task if isinstance(task, str) else task.get("task", str(task))
        assignee = task.get("assignee", "待分配") if isinstance(task, dict) else "待分配"
        deadline = task.get("deadline", "尽快") if isinstance(task, dict) else "尽快"

        markdown_content += f"**任务 {i}**: {task_text}\n"
        markdown_content += f"- 👤 负责人: {assignee}\n"
        markdown_content += f"- ⏰ 截止: {deadline}\n\n"

    try:
        result = client.send_markdown(markdown_content)
        return result
    except Exception as e:
        # 如果 Markdown 发送失败，尝试文本格式
        text_content = f"{meeting_info.get('title', '会议')}\n"
        for i, task in enumerate(tasks, 1):
            task_text = task if isinstance(task, str) else task.get("task", str(task))
            text_content += f"{i}. {task_text}\n"
        return client.send_message(text_content)