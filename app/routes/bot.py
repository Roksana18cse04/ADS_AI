# from fastapi import APIRouter
# from app.services.customer_support_bot import BusinessChatbot
# from app.config import PINECONE_API_KEY, GEMINI_API_KEY
# from app.Schema import ChatRequest
# import requests
# import json
# import time

# router = APIRouter()

# def format_history(history_data):
#     """
#     Convert the list of chat history entries (dicts) into a formatted string:
#     Human: question
#     Assistant: answer
#     """
#     if not history_data:
#         return ""

#     lines = []
#     for entry in history_data:
#         question = entry["userQuestion"].strip()
#         answer = entry["aiAnswer"].strip()
#         if question and answer:
#             lines.append(f"Human: {question}\nAssistant: {answer}")

#     return "\n".join(lines)


# @router.post("/chat")
# def chat(request: ChatRequest):
#     print("prompt------", request.prompt)
#     print("userId------", request.userId)
#     if not request.userId or not request.prompt:
#         return "userId and prompt are required"

#     history_url = f"https://zyaamali1-backend.onrender.com/api/v1/chatbot-history/get-single-history?userId={request.userId}"
#     headers = {"Authorization": f"Bearer {request.token}"}

#     max_attempts = 3
#     wait_time = 1

#     for attempt in range(max_attempts):
#         response = requests.get(history_url, headers=headers)
#         # print("response---------------", response.json())
#         if response.status_code == 200:
#             data = response.json()
#             break
#         elif response.status_code == 429:
#             print("Rate limit hit, retrying...")
#             time.sleep(wait_time)
#             wait_time *= 2  # exponential backoff
#         else:
#             print("Rate limit exceeded, try later")

#     try:
#         data = response.json()
#         history = format_history(data['data'][:10])  # get last 10 entries
#         # print("history---------------", history)
#         bot = BusinessChatbot()
#         ans = bot.get_answer(request.prompt, history, request.userId)
#         return ans
#     except requests.exceptions.JSONDecodeError as e:
#         print("Error decoding JSON:", e)
#         return {
#             "code": response.status_code,
#             "error": "Failed to decode JSON response",
#             "message": str(e)
#         }

from fastapi import APIRouter
from app.services.customer_support_bot import BusinessChatbot
from app.Schema import ChatRequest
import requests
import time

router = APIRouter()


def format_history(history_data):
    """
    Convert list of chat history entries (dicts) into a formatted string:
    Human: question
    Assistant: answer
    """
    if not history_data:
        return ""

    lines = []
    for entry in history_data:
        question = entry.get("userQuestion", "").strip()
        answer = entry.get("aiAnswer", "").strip()
        if question and answer:
            lines.append(f"Human: {question}\nAssistant: {answer}")

    return "\n".join(lines)


@router.post("/chat")
def chat(request: ChatRequest):
    """
    Chat endpoint: gets session-based history, sends prompt to LLM, and stores response
    """
    if not request.sessionId or not request.prompt:
        return {"status": "error", "message": "sessionId and prompt are required"}

    # Fetch last 10 messages for this session
    history_url = f"https://zyaamali1-backend.onrender.com/api/v1/chatbot/get-single?sessionId={request.sessionId}"
    headers = {"Authorization": f"Bearer {request.token}"}

    max_attempts = 3
    wait_time = 1
    data = {}

    for attempt in range(max_attempts):
        try:
            response = requests.get(history_url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                break
            elif response.status_code == 429:
                print("Rate limit hit, retrying...")
                time.sleep(wait_time)
                wait_time *= 2
            else:
                print(f"Error fetching history: {response.status_code}")
                return {"status": "error", "message": f"Failed to fetch history: {response.text}"}
        except requests.RequestException as e:
            print(f"Request error: {e}")
            return {"status": "error", "message": str(e)}

    # Format last 10 history items
    history_items = data.get("data", [])[-10:]
    history_str = format_history(history_items)

    # Call chatbot
    bot = BusinessChatbot()
    ans = bot.get_answer(question=request.prompt, session_id=request.sessionId)
    return ans
