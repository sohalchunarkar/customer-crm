# main.py
import traceback
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from agent import graph
import models
from database import engine, get_db

# Auto-initialize database tables on launch
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First CRM HCP Module")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/chat")
async def chat_endpoint(request: Request):
    try:
        # 1. Safely parse the raw body into a standard python dictionary
        body = await request.json()
        
        user_message = body.get("message", "")
        history = body.get("history", [])
        current_form = body.get("current_form", {})

        if not user_message:
            raise ValueError("Incoming message body cannot be empty.")

        # 2. Map history strings into strict LangChain schema objects
        formatted_messages = []
        for msg in history:
            role = msg.get("role")
            content = msg.get("content", "")
            if role == "user":
                formatted_messages.append(HumanMessage(content=content))
            elif role in ["assistant", "ai"]:
                formatted_messages.append(AIMessage(content=content))
            elif role == "system":
                formatted_messages.append(SystemMessage(content=content))

        # 3. Append the active prompt
        formatted_messages.append(HumanMessage(content=user_message))

        # 4. Construct graph processing inputs (Defaults to "" instead of None to prevent LangGraph validation crashes)
        inputs = {
            "messages": formatted_messages,
            "hcp_name": current_form.get("hcp_name") if current_form.get("hcp_name") is not None else "",
            "discussion_topic": current_form.get("discussion_topic") if current_form.get("discussion_topic") is not None else "",
            "follow_up_action": current_form.get("follow_up_action") if current_form.get("follow_up_action") is not None else "",
            "follow_up_date": current_form.get("follow_up_date") if current_form.get("follow_up_date") is not None else "",
            "compliance_notes": current_form.get("compliance_notes") if current_form.get("compliance_notes") is not None else "",
        }
        
        # 5. Invoke LangGraph
        result = await graph.ainvoke(inputs)
        
        # 6. Isolate the conversational string response text
        reply_text = "Form state processed and updated successfully."
        if result.get("messages"):
            last_msg = result["messages"][-1]
            if hasattr(last_msg, "content"):
                reply_text = last_msg.content
            elif isinstance(last_msg, dict):
                reply_text = last_msg.get("content", reply_text)

        # 7. Ship data state package back to React UI view components
        return {
            "reply": reply_text,
            "form_state": {
                "hcp_name": result.get("hcp_name") or "",
                "discussion_topic": result.get("discussion_topic") or "",
                "follow_up_action": result.get("follow_up_action") or "",
                "follow_up_date": result.get("follow_up_date") or "",
                "compliance_notes": result.get("compliance_notes") or "",
            }
        }
    except Exception as e:
        print("\n=== CRITICAL BACKEND ERROR TRACEBACK ===")
        traceback.print_exc()
        print("========================================\n")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/interactions")
async def save_interaction(request: Request, db: Session = Depends(get_db)):
    try:
        data = await request.json()
        new_log = models.InteractionLog(
            hcp_name=data.get("hcp_name"),
            discussion_topic=data.get("discussion_topic"),
            follow_up_action=data.get("follow_up_action"),
            follow_up_date=data.get("follow_up_date"),
            compliance_notes=data.get("compliance_notes")
        )
        db.add(new_log)
        db.commit()
        db.refresh(new_log)
        return {"status": "success", "id": new_log.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def health_check():
    return {"status": "Backend Server is live"}