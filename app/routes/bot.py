from fastapi import APIRouter, HTTPException, Query
from app.services.customer_support_bot import BusinessChatbot
from app.Schema import ChatRequest, ChatResponse

router = APIRouter()
bot = BusinessChatbot()  # singleton bot instance

# -------------------- Routes --------------------
@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    """
    Generate an AI answer for the given prompt.
    """
    try:
        result = bot.generate_answer(
            prompt=request.prompt,
            token=request.token,
            session_id=request.sessionId
        )

        return ChatResponse(
            prompt=result["prompt"],
            answer=result["aiAnswer"],  # map aiAnswer -> answer
            sessionId=result["sessionId"]
        )

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# @router.get("/chat/history/{session_id}")
# def get_chat_history(session_id: str, token: str = Query(..., description="Bearer token for authorization")):
#     """
#     Fetch the last 10 chat history messages for a session.
#     """
#     try:
#         history = bot.get_history(token=token, session_id=session_id)
#         return {"sessionId": session_id, "history": history}
#     except HTTPException as e:
#         raise e
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
