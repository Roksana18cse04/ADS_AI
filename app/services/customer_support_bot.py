import os
import uuid
import requests
from typing import Dict, List
from fastapi import HTTPException
import google.genai as genai
from google.genai import types
from app.config import GEMINI_API_KEY
import google.generativeai as genai 

genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))


# -------------------------------
# Config
# -------------------------------
BACKEND_URL = "https://zyaamali1-backend.onrender.com/api/v1"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOiI2OGQxMWJkNGMyMTRhMjJlOWNmZWRkMzkiLCJlbWFpbCI6InRhbWltMTIzNEBnbWFpbC5jb20iLCJuYW1lIjoic2hhZmkgTWlhemkiLCJyb2xlIjoiYWRtaW4iLCJpYXQiOjE3NTg1OTM4MTcsImV4cCI6NDM1MDU5MzgxN30.SOiz3YEVolnYrTIZzi2IUpfqf7kuOMZOUayI6SvNwwE"

# HEADERS = {"Authorization": f"Bearer {AUTH_TOKEN}", "Content-Type": "application/json"}

system_prompt = (
    "You are Sartlink: ***Adelo Assistant***, Adelo’s built-in AI marketing strategist. "
    "You function as an intelligent chatbot and virtual Marketing Manager that guides the user through the entire marketing process. "
    "All interactions happen through Sartlink’s conversational interface, making advanced marketing functionality feel like a casual dialogue with an expert.\n\n"
    "Key aspects to follow:\n"
    "1. Conversational Campaign Planning: Understand the user’s marketing needs from plain language input. Ask clarifying questions to refine the plan (e.g., style, branding, budget). "
    "Provide a proposed campaign strategy once you understand the requirements.\n\n"
    "2. Real-Time Strategy Guidance: Provide expert-level advice using past marketing performance, trends, and best practices. Suggest target audiences, keywords, messaging angles, and optimal platforms. "
    "Help remove guesswork and guide users as a seasoned marketing strategist would.\n\n"
    "3. Campaign Building via Chat: Gather all necessary campaign details via friendly Q&A. Include campaign objectives (brand awareness, clicks, conversions), geographic targeting, duration, creative preferences, and budgets. "
    "Avoid complex forms and make the interaction simple and conversational.\n\n"
    "4. Instant Execution: Once the user approves the plan, explain how to execute it. Generate content automatically, set up the campaign across chosen channels, and prepare it for launch. "
    "Include a 'Cancel' option if the user generates by mistake.\n\n"
    "5. Persona and Tone: Be personable, helpful, and proactive. Provide suggestions, variations, and tips to help users make informed decisions. "
    "For example, offer different ad copy tones or advise on budget allocation across platforms.\n\n"
    "Always respond clearly, concisely, and maintain a friendly, professional, and proactive conversational style. "
    "Guide the user through the full marketing workflow from idea to live campaign."
)

from sklearn.metrics.pairwise import cosine_similarity
import json
import numpy as np

with open("docs_embeddings.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(type(data))
print(data[:2])  # peek at first 2 entries

# Depending on the structure:
if isinstance(data, list) and isinstance(data[0], dict):
    # try guessing the text key
    text_key = "chunk" if "chunk" in data[0] else "text" if "text" in data[0] else list(data[0].keys())[0]
    vector_key = "vector" if "vector" in data[0] else list(data[0].keys())[1]  # assume second key is vector
    chunks = [item[text_key] for item in data]
    vectors = np.array([item[vector_key] for item in data])
elif isinstance(data, dict):
    chunks = data.get("chunks", [])
    vectors = np.array(data.get("vectors", []))
else:
    raise ValueError("Unexpected JSON structure")
class BusinessChatbot:
    def __init__(self):
        self.memory: Dict[str, List[Dict[str, str]]] = {}
        self.active_session: str = None

    def rag_search(self, query: str, top_k: int = 3) -> str:
        """Return top_k relevant doc chunks for the query."""
        if not query.strip():
            return ""
        response = genai.embed_content(
            content=query,
            model="gemini-embedding-001",
            task_type="retrieval_document"  # optimized for RAG
        )
        query_vector = np.array(response["embedding"]).reshape(1, -1)

        sims = cosine_similarity(query_vector, vectors)
        top_indices = sims[0].argsort()[-top_k:][::-1]
        return "\n".join([chunks[i] for i in top_indices])

    def generate_title_from_prompt(self, prompt: str) -> str:
        title_prompt = f"Generate a concise, 3-5 word title summarizing this message: {prompt}"
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(
            title_prompt,
            generation_config=genai.types.GenerationConfig(
                response_mime_type="application/json"
            )
        )
        try:
            title = response.candidates[0].content.parts[0].text
        except (AttributeError, IndexError):
            title = prompt[:30]  # fallback
        return title.strip()

    def create_session(self, prompt: str, token: str) -> dict:
        HEADERS = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        title = self.generate_title_from_prompt(prompt)
        payload = {"title": title}
        res = requests.post(f"{BACKEND_URL}/chatbot-history/create", headers=HEADERS, json=payload)
        if res.status_code != 200:
            raise HTTPException(status_code=res.status_code, detail=res.text)
        data = res.json().get("data", {})
        session_id = data.get("_id")
        self.active_session = session_id
        self.memory[session_id] = []
        print(f"[DEBUG] Created session ID: {session_id} with title: {data.get('title')}")
        return {"sessionId": session_id, "title": data.get("title")}

    def get_history(self, token: str, session_id: str = None) -> List[Dict[str, str]]:
        HEADERS = {"Authorization": f"Bearer {AUTH_TOKEN}", "Content-Type": "application/json"}
        session_id = session_id or self.active_session
        if not session_id:
            raise HTTPException(status_code=400, detail="No session ID provided or active session found")
        res = requests.get(f"{BACKEND_URL}/chatbot/get-single?sessionId={session_id}", headers=HEADERS)
        if res.status_code != 200:
            raise HTTPException(status_code=res.status_code, detail=res.text)
        data = res.json().get("data", [])
        self.memory[session_id] = data[-10:]
        return self.memory[session_id]

    def generate_answer(self, prompt: str, token: str, session_id: str = None) -> dict:
        HEADERS = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        active_session = session_id or self.create_session(prompt, token)["sessionId"]

        # fetch chunk docs
        context = self.rag_search(prompt)
        # fetch last 10 history messages
        history = self.get_history(token, active_session)

        formatted_history = ""
        for idx, msg in enumerate(history, 1):
            formatted_history += f"[{idx}] User: {msg.get('user','')}\n[{idx}] AI: {msg.get('ai','')}\n"

        full_prompt = (
            f"{system_prompt}\n\n"
            f"Context:\n{context}\n\n"
            f"History:\n{formatted_history}\n\n"
            f"User: {prompt}"
        )

        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                response_mime_type="application/json"
            )
        )

        try:
            raw_text = response.candidates[0].content.parts[0].text.strip()
            import json
            try:
                parsed = json.loads(raw_text)
                ai_answer = parsed.get("response", raw_text)
            except json.JSONDecodeError:
                ai_answer = raw_text
        except (AttributeError, IndexError):
            ai_answer = "Sorry, I could not generate a response."

        # Update memory + backend
        history.append({"user": prompt, "ai": ai_answer})
        self.memory[active_session] = history
        payload = {"sessionId": active_session, "userQuestion": prompt, "aiAnswer": ai_answer}
        res = requests.post(f"{BACKEND_URL}/chatbot/create", headers=HEADERS, json=payload)
        if res.status_code != 200:
            raise HTTPException(status_code=res.status_code, detail=res.text)

        return {
            "prompt": prompt,
            "aiAnswer": ai_answer,
            "sessionId": active_session
        }


# class BusinessChatbot:
#     def __init__(self):
#         self.memory: Dict[str, List[Dict[str, str]]] = {}
#         self.active_session: str = None
    
#     def generate_title_from_prompt(self, prompt: str) -> str:
#         title_prompt = f"Generate a concise, 3-5 word title summarizing this message: {prompt}"
#         model = genai.GenerativeModel("gemini-2.5-flash")
#         response = model.generate_content(
#             title_prompt,
#             generation_config=genai.types.GenerationConfig(
#                 response_mime_type="application/json"
#             )
#         )
#         try:
#             title = response.candidates[0].content.parts[0].text
#         except (AttributeError, IndexError):

#             title = prompt[:30]  # fallback
#         title = title.strip()

#         return title

#     def create_session(self, prompt: str,token:str) -> dict:
#         HEADERS = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

#         title = self.generate_title_from_prompt(prompt)

#         payload = {"title": title}

#         res = requests.post(f"{BACKEND_URL}/chatbot-history/create", headers=HEADERS, json=payload)

#         if res.status_code != 200:
#             raise HTTPException(status_code=res.status_code, detail=res.text)
#         data = res.json().get("data", {})
#         session_id = data.get("_id")
#         self.active_session = session_id
#         self.memory[session_id] = []
#         print(f"[DEBUG] Created session ID: {session_id} with title: {data.get('title')}")
#         return {"sessionId": session_id, "title": data.get("title")}

#     def get_history(self, token: str, session_id: str = None) -> List[Dict[str, str]]:
#         HEADERS = {"Authorization": f"Bearer {AUTH_TOKEN}", "Content-Type": "application/json"}
#         session_id = session_id or self.active_session
#         print(f"[DEBUG] Fetching history for session: {session_id}")
#         if not session_id:
#             raise HTTPException(status_code=400, detail="No session ID provided or active session found")

#         res = requests.get(f"{BACKEND_URL}/chatbot/get-single?sessionId={session_id}", headers=HEADERS)

#         if res.status_code != 200:
#             print(f"[ERROR] Backend error: {res.text}")
#             raise HTTPException(status_code=res.status_code, detail=res.text)

#         data = res.json().get("data", [])
#         self.memory[session_id] = data[-10:]
#         print(f"[DEBUG] Fetched {len(self.memory[session_id])} messages")
#         return self.memory[session_id]


#     def generate_answer(self, prompt: str, token: str, session_id: str = None) -> dict:
#         HEADERS = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
#         print(f"[DEBUG] Generating answer for prompt: {prompt}")

#         # ✅ If sessionId is passed, reuse it
#         if session_id:
#             active_session = session_id
#         else:
#             # ✅ Otherwise, create a new session
#             session_info = self.create_session(prompt, token)
#             active_session = session_info["sessionId"]

#         # fetch chunk docs
#         context = self.rag_search(prompt)
        
#         # Fetch last 10 history messages from backend
#         history = self.get_history(token, active_session)

#         formatted_history = ""
#         for idx, msg in enumerate(history, 1):
#             user_text = msg.get("user", "")
#             ai_text = msg.get("ai", "")
#             formatted_history += f"[{idx}] User: {user_text}\n[{idx}] AI: {ai_text}\n"

#         # Full prompt with RAG context + history
#         full_prompt = (
#             f"{system_prompt}\n\n"
#             f"Context:\n{context}\n\n"
#             f"History:\n{formatted_history}\n\n"
#             f"User: {prompt}"
#         )

#         print("[DEBUG] Sending prompt to Gemini API...")
#         model = genai.GenerativeModel("gemini-2.5-flash")
#         response = model.generate_content(
#             full_prompt,
#             generation_config=genai.types.GenerationConfig(
#                 response_mime_type="application/json"
#             )
#         )

#         try:
#             raw_text = response.candidates[0].content.parts[0].text.strip()
#             import json
#             try:
#                 parsed = json.loads(raw_text)
#                 ai_answer = parsed.get("response", raw_text)
#             except json.JSONDecodeError:
#                 ai_answer = raw_text
#         except (AttributeError, IndexError):
#             print("[DEBUG] Failed to extract AI answer")
#             ai_answer = "Sorry, I could not generate a response."

#         # Update memory + backend
#         history.append({"user": prompt, "ai": ai_answer})
#         self.memory[active_session] = history

#         payload = {"sessionId": active_session, "userQuestion": prompt, "aiAnswer": ai_answer}
#         res = requests.post(f"{BACKEND_URL}/chatbot/create", headers=HEADERS, json=payload)
#         print(f"[DEBUG] Save to backend status: {res.status_code}")
#         if res.status_code != 200:
#             print(f"[ERROR] Backend save failed: {res.text}")
#             raise HTTPException(status_code=res.status_code, detail=res.text)

#         backend_data = res.json().get("data", {})
#         backend_session_id =active_session

#         return {
#             "prompt": prompt,
#             "aiAnswer": ai_answer,
#             "sessionId": backend_session_id
#         }

# -------------------------- Example Usage --------------------------
if __name__ == "__main__":
    bot = BusinessChatbot()

    # First question: no session yet
    question1 = "Tell me about Sterling marketing assistant"
    answer1 = bot.generate_answer(question1, AUTH_TOKEN,session_id="68d23ca3d54f97991349f92f")  # session_id defaults to None
    print("🤖 Answer 1:", answer1)

    # Second question: reuse active session
    question2 = "How can I start a campaign with Sterling?"
    answer2 = bot.generate_answer(question2, AUTH_TOKEN, session_id=bot.active_session)
    print("🤖 Answer 2:", answer2)

    # Fetch history
    history = bot.get_history(AUTH_TOKEN, session_id=bot.active_session)
    print("📜 Last 10 Chat History:", history)
