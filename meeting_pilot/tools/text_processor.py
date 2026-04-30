import re
from datetime import datetime, timedelta
from typing import Optional


def extract_meeting_info(text: str) -> dict:
    """从文本中提取会议基本信息"""
    info = {
        "title": None,
        "time": None,
        "participants": [],
    }

    # 提取标题（通常在第一行或以特定格式）
    lines = text.strip().split("\n")
    if lines:
        info["title"] = lines[0].strip()

    # 提取时间模式
    time_patterns = [
        r"(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}[日]?\s*[周上下午晚早午]*[\d:：]+[\-~至]+\d{1,2}[\d:：]+)",
        r"(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}[日]?)",
        r"((?:周|星期)[一二三四五六日]?\s*\d{1,2}[号日]?)",
    ]

    for pattern in time_patterns:
        match = re.search(pattern, text)
        if match:
            info["time"] = match.group(1)
            break

    # 提取参会人员（简单模式：@某人 或 "XX说"）
    participant_patterns = [
        r"@(\w+)",
        r"(\w+)（.*?）",  # 姓名（职位）
        r"(\w+):\s*",  # 姓名:
    ]

    all_matches = set()
    for pattern in participant_patterns:
        matches = re.findall(pattern, text)
        all_matches.update(matches)

    info["participants"] = list(all_matches)[:20]  # 限制人数

    return info


def parse_relative_deadline(deadline_text: str) -> Optional[str]:
    """解析相对截止时间，返回具体日期"""
    today = datetime.now()

    if "今天" in deadline_text or "今日" in deadline_text:
        return today.strftime("%Y-%m-%d")
    elif "明天" in deadline_text or "明日" in deadline_text:
        return (today + timedelta(days=1)).strftime("%Y-%m-%d")
    elif "后天" in deadline_text:
        return (today + timedelta(days=2)).strftime("%Y-%m-%d")
    elif "本周" in deadline_text:
        weekday = deadline_text.replace("本周", "").strip()
        weekday_map = {"一": 0, "二": 1, "三": 2, "四": 3, "五": 4, "六": 5, "日": 6, "天": 6}
        target_weekday = weekday_map.get(weekday, 0)
        days_ahead = (target_weekday - today.weekday()) % 7
        if days_ahead == 0:
            days_ahead = 7
        return (today + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
    elif "下周" in deadline_text:
        return (today + timedelta(weeks=1)).strftime("%Y-%m-%d")

    return None


def clean_text(text: str) -> str:
    """清理文本，去除多余空白"""
    # 去除多余空格
    text = re.sub(r"\s+", " ", text)
    # 去除特殊字符
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", text)
    return text.strip()