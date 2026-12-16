from fastapi import FastAPI
from pydantic import BaseModel

# 1. Initialize the app
app = FastAPI()

# 2. Define the expected JSON request body using Pydantic
class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

# 3. Create a GET endpoint (used to fetch data or check health)
@app.get("/")
def health_check():
    return {"status": "Agent server is running"}

# 4. Create a POST endpoint (used to send data/prompts to your AI)
@app.post("/chat")
async def chat_with_agent(request: ChatRequest):
    # Inside here, you would call: result = await agent.ainvoke(...)
    fake_ai_reply = f"You said '{request.message}' in session {request.session_id}"
    
    return {
        "reply": fake_ai_reply,
        "session_id": request.session_id
    }