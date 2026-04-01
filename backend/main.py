from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from datetime import datetime
from typing import Any
import random
import json
import os

app = FastAPI()

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- 本地持久化存储 ----------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
TRAINING_HISTORY_FILE = DATA_DIR / "training_history.json"
USER_SETTINGS_FILE = DATA_DIR / "user_settings.json"
USER_PROFILE_FILE = DATA_DIR / "user_profile.json"
CHAT_CONVERSATIONS_FILE = DATA_DIR / "chat_conversations.json"

DEFAULT_TRAINING_HISTORY = [
    {
        "id": 1,
        "date": "2023-10-27 10:30",
        "score": 88,
        "level": "轻度",
        "recommendation": "继续保持每日步态训练 20 分钟，加入踝背屈与髋稳定练习。",
        "note": "患侧摆动期略缩短，站立稳定性良好。",
    },
    {
        "id": 2,
        "date": "2023-10-26 15:00",
        "score": 82,
        "level": "轻度",
        "recommendation": "训练前增加热身，重点关注步幅对称和躯干控制。",
        "note": "中段训练出现轻度躯干代偿，建议降低速度。",
    },
    {
        "id": 3,
        "date": "2023-10-25 09:15",
        "score": 75,
        "level": "中度",
        "recommendation": "优先进行平衡与重心转移训练，必要时配合助行器。",
        "note": "患侧承重时间偏短，步态节律不稳定。",
    },
    {
        "id": 4,
        "date": "2023-10-24 16:40",
        "score": 72,
        "level": "中度",
        "recommendation": "增强核心稳定训练，适当降低步行速度。",
        "note": "摆动相左右对称性不足。",
    },
    {
        "id": 5,
        "date": "2023-10-23 08:50",
        "score": 69,
        "level": "中度",
        "recommendation": "优先进行负重转移和站立平衡训练。",
        "note": "患侧支撑期较短，建议分段训练。",
    },
]

DEFAULT_USER_PROFILE = {
    "id": 1,
    "username": "王大爷",
    "side_affected": "左侧",
    "stroke_date": "2023-09-10",
    "created_at": "2023-09-10T00:00:00",
}

DEFAULT_USER_SETTINGS = {
    "training_settings": {
        "resolution": "1280x720",
        "fps": 5,
        "quality": 75,
    },
    "notification_settings": {
        "trainingReminder": True,
        "reportReminder": True,
        "systemNotice": False,
    },
}

DEFAULT_CHAT_CONVERSATIONS = [
    {
        "id": "1",
        "title": "关于腿部僵硬的咨询",
        "messages": [
            {
                "id": 1,
                "role": "assistant",
                "content": "您好，我是您的康复助手。今天感觉患侧肢体力量怎么样？",
            },
            {"id": 2, "role": "user", "content": "今天早上感觉腿有点僵硬，不太舒服。"},
            {
                "id": 3,
                "role": "assistant",
                "content": "这是正常反应。建议先做轻柔踝泵练习，每次 15 下。",
            },
        ],
        "lastUpdated": datetime.now().isoformat(),
    }
]


def deep_copy(data: Any):
    return json.loads(json.dumps(data, ensure_ascii=False))


def load_training_history() -> list[dict[str, Any]]:
    if not TRAINING_HISTORY_FILE.exists():
        save_training_history(DEFAULT_TRAINING_HISTORY)
        return deep_copy(DEFAULT_TRAINING_HISTORY)

    try:
        raw = TRAINING_HISTORY_FILE.read_text(encoding="utf-8")
        data = json.loads(raw)
        if isinstance(data, list):
            return data
    except Exception:
        pass

    save_training_history(DEFAULT_TRAINING_HISTORY)
    return deep_copy(DEFAULT_TRAINING_HISTORY)


def save_training_history(history: list[dict[str, Any]]) -> None:
    TRAINING_HISTORY_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def compute_training_stats(history: list[dict[str, Any]]) -> list[int]:
    if not history:
        return []
    # 历史通常是最新在前，这里返回最近 7 条的 score
    return [int(item.get("score", 0)) for item in history[:7]]


def load_user_profile() -> dict[str, Any]:
    if not USER_PROFILE_FILE.exists():
        save_user_profile(DEFAULT_USER_PROFILE)
        return deep_copy(DEFAULT_USER_PROFILE)

    try:
        raw = USER_PROFILE_FILE.read_text(encoding="utf-8")
        data = json.loads(raw)
        if isinstance(data, dict):
            merged = {**DEFAULT_USER_PROFILE, **data}
            return merged
    except Exception:
        pass

    save_user_profile(DEFAULT_USER_PROFILE)
    return deep_copy(DEFAULT_USER_PROFILE)


def save_user_profile(profile: dict[str, Any]) -> None:
    USER_PROFILE_FILE.write_text(
        json.dumps(profile, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_user_settings() -> dict[str, Any]:
    if not USER_SETTINGS_FILE.exists():
        save_user_settings(DEFAULT_USER_SETTINGS)
        return deep_copy(DEFAULT_USER_SETTINGS)

    try:
        raw = USER_SETTINGS_FILE.read_text(encoding="utf-8")
        data = json.loads(raw)
        if isinstance(data, dict):
            merged = {
                "training_settings": {
                    **DEFAULT_USER_SETTINGS["training_settings"],
                    **data.get("training_settings", {}),
                },
                "notification_settings": {
                    **DEFAULT_USER_SETTINGS["notification_settings"],
                    **data.get("notification_settings", {}),
                },
            }
            return merged
    except Exception:
        pass

    save_user_settings(DEFAULT_USER_SETTINGS)
    return deep_copy(DEFAULT_USER_SETTINGS)


def save_user_settings(settings: dict[str, Any]) -> None:
    USER_SETTINGS_FILE.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def normalize_chat_conversations(conversations: Any) -> list[dict[str, Any]]:
    if not isinstance(conversations, list):
        return deep_copy(DEFAULT_CHAT_CONVERSATIONS)

    normalized: list[dict[str, Any]] = []
    for item in conversations:
        if not isinstance(item, dict):
            continue

        cid = str(item.get("id", "")) or str(random.randint(100000, 999999))
        title = str(item.get("title", "新对话"))
        last_updated = str(item.get("lastUpdated", datetime.now().isoformat()))

        raw_messages = item.get("messages", [])
        messages: list[dict[str, Any]] = []
        if isinstance(raw_messages, list):
            for msg in raw_messages:
                if not isinstance(msg, dict):
                    continue
                role = msg.get("role")
                if role not in ["user", "assistant"]:
                    continue
                messages.append(
                    {
                        "id": msg.get("id", random.randint(100000, 999999)),
                        "role": role,
                        "content": str(msg.get("content", "")),
                    }
                )

        normalized.append(
            {
                "id": cid,
                "title": title,
                "messages": messages,
                "lastUpdated": last_updated,
            }
        )

    normalized.sort(key=lambda x: x.get("lastUpdated", ""), reverse=True)
    return normalized[:5]


def load_chat_conversations() -> list[dict[str, Any]]:
    if not CHAT_CONVERSATIONS_FILE.exists():
        save_chat_conversations(DEFAULT_CHAT_CONVERSATIONS)
        return deep_copy(DEFAULT_CHAT_CONVERSATIONS)

    try:
        raw = CHAT_CONVERSATIONS_FILE.read_text(encoding="utf-8")
        data = json.loads(raw)
        return normalize_chat_conversations(data)
    except Exception:
        save_chat_conversations(DEFAULT_CHAT_CONVERSATIONS)
        return deep_copy(DEFAULT_CHAT_CONVERSATIONS)


def save_chat_conversations(conversations: list[dict[str, Any]]) -> None:
    normalized = normalize_chat_conversations(conversations)
    CHAT_CONVERSATIONS_FILE.write_text(
        json.dumps(normalized, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


# 持久化数据加载
mock_user = load_user_profile()
mock_training_history = load_training_history()
mock_user_settings = load_user_settings()
mock_chat_conversations = load_chat_conversations()


# ---------- LLM 配置（硅基流动） ----------
SILICONFLOW_API_URL = os.getenv("SILICONFLOW_API_URL", "https://api.siliconflow.cn/v1/chat/completions")
SILICONFLOW_API_KEY = os.getenv("SILICONFLOW_API_KEY", "sk-csctvcjmqydtzpllnvxtzsfjuxyaurtfupkwzekrjgjabcpj")
# 默认模型改为 DeepSeek-V3.2；可通过环境变量覆盖
SILICONFLOW_MODEL = os.getenv("SILICONFLOW_MODEL", "deepseek-ai/DeepSeek-V3.2")
# 仅保留后端请求超时，避免请求长时间挂起
SILICONFLOW_TIMEOUT_SECONDS = int(os.getenv("SILICONFLOW_TIMEOUT_SECONDS", "60"))


# API路由
@app.get("/api/v1/user/profile")
async def get_user_profile():
    return mock_user


@app.post("/api/v1/user/profile")
async def update_user_profile(request: Request):
    data = await request.json()
    mock_user.update(data)
    save_user_profile(mock_user)
    return mock_user


@app.get("/api/v1/training/history")
async def get_training_history(limit: int = 10, offset: int = 0):
    return mock_training_history[offset : offset + limit]


@app.post("/api/v1/training/history")
async def add_training_history(request: Request):
    data = await request.json()

    next_id = max((item.get("id", 0) for item in mock_training_history), default=0) + 1
    new_record = {
        "id": next_id,
        "date": data.get("date") or datetime.now().strftime("%Y-%m-%d %H:%M"),
        "score": int(data.get("score", 0)),
        "level": data.get("level", "未评估"),
        "recommendation": data.get("recommendation", "请继续按治疗师建议完成训练。"),
        "note": data.get("note", ""),
    }

    # 最新记录放在最前
    mock_training_history.insert(0, new_record)
    save_training_history(mock_training_history)
    return new_record


@app.get("/api/v1/training/stats")
async def get_training_stats():
    return {"stats": compute_training_stats(mock_training_history)}


@app.get("/api/v1/settings")
async def get_user_settings():
    return mock_user_settings


@app.post("/api/v1/settings")
async def update_user_settings(request: Request):
    data = await request.json()

    training_settings = data.get("training_settings", {})
    notification_settings = data.get("notification_settings", {})

    mock_user_settings["training_settings"] = {
        **mock_user_settings.get("training_settings", {}),
        **training_settings,
    }
    mock_user_settings["notification_settings"] = {
        **mock_user_settings.get("notification_settings", {}),
        **notification_settings,
    }

    save_user_settings(mock_user_settings)
    return mock_user_settings


@app.get("/api/v1/chat/conversations")
async def get_chat_conversations():
    return mock_chat_conversations


@app.post("/api/v1/chat/conversations")
async def upsert_chat_conversations(request: Request):
    data = await request.json()
    conversations = normalize_chat_conversations(data.get("conversations", []))

    mock_chat_conversations.clear()
    mock_chat_conversations.extend(conversations)
    save_chat_conversations(mock_chat_conversations)

    return {"conversations": mock_chat_conversations}


@app.post("/api/v1/chat/message")
async def chat_message(request: Request):
    import requests

    data = await request.json()
    content = str(data.get("content", "")).strip()

    if not content:
        return {
            "id": random.randint(1000, 9999),
            "role": "assistant",
            "content": "请先输入您的问题，我会尽快为您提供康复建议。",
        }

    if not SILICONFLOW_API_KEY:
        return {
            "id": random.randint(1000, 9999),
            "role": "assistant",
            "content": "AI 服务未配置 API Key，请在后端环境变量中设置 SILICONFLOW_API_KEY。",
        }

    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
        }

        candidate_models = [SILICONFLOW_MODEL]

        last_error = None
        last_trace_id = None

        for model_name in candidate_models:
            payload = {
                "model": model_name,
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一位专业的康复治疗师，专注于卒中偏瘫患者的康复指导。请提供专业、耐心、温暖的康复建议和心理支持。",
                    },
                    {"role": "user", "content": content},
                ],
                "stream": False,
                "temperature": 0.7,
            }

            response = requests.post(
                SILICONFLOW_API_URL,
                headers=headers,
                json=payload,
                timeout=SILICONFLOW_TIMEOUT_SECONDS,
            )
            trace_id = response.headers.get("x-siliconcloud-trace-id")
            if trace_id:
                last_trace_id = trace_id

            if response.status_code >= 400:
                last_error = f"model={model_name}, status={response.status_code}, body={response.text[:220]}"
                print(f"[SiliconFlow] 请求失败: {last_error}, trace_id={last_trace_id}")
                continue

            result = response.json()
            assistant_message = result.get("choices", [{}])[0].get("message", {}).get("content", "")
            if assistant_message:
                return {
                    "id": random.randint(1000, 9999),
                    "role": "assistant",
                    "content": assistant_message,
                }

            last_error = f"model={model_name}, 模型返回为空"
            print(f"[SiliconFlow] 空响应: {last_error}, trace_id={last_trace_id}")

        trace_part = f"（trace_id: {last_trace_id}）" if last_trace_id else ""
        return {
            "id": random.randint(1000, 9999),
            "role": "assistant",
            "content": f"AI 服务调用失败：{last_error or '未知错误'}{trace_part}",
        }
    except requests.Timeout:
        return {
            "id": random.randint(1000, 9999),
            "role": "assistant",
            "content": "后端请求模型超时，请稍后重试，或调大 SILICONFLOW_TIMEOUT_SECONDS。",
        }
    except Exception as e:
        print(f"API调用失败: {e}")
        return {
            "id": random.randint(1000, 9999),
            "role": "assistant",
            "content": f"当前 AI 服务暂时不可用：{str(e)}",
        }


# WebSocket处理
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)


manager = ConnectionManager()


@app.websocket("/api/v1/ws/training/stream")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            _ = await websocket.receive_text()
            score = random.randint(70, 95)
            feedback = "采集正常，请继续按电脑端提示训练。"
            response = json.dumps(
                {"type": "score", "score": score, "feedback": feedback},
                ensure_ascii=False,
            )
            await manager.send_personal_message(response, websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
