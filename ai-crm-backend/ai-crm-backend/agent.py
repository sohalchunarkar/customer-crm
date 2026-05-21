# agent.py
import os
import json
from typing import Annotated, TypedDict, Optional
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from tools import hcp_tools

load_dotenv()

# ==========================================
# 1. DEFINE THE UNIFIED APPLICATION STATE
# ==========================================
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    hcp_name: Optional[str]
    discussion_topic: Optional[str]
    follow_up_action: Optional[str]
    follow_up_date: Optional[str]
    compliance_notes: Optional[str]

# ==========================================
# 2. INITIALIZE GROQ LLM WITH BOUND TOOLS
# ==========================================
llm = ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=os.getenv("GROQ_API_KEY"))
llm_with_tools = llm.bind_tools(hcp_tools)

# ==========================================
# 3. DEFINE THE CORE AGENT LOGIC NODE
# ==========================================
def call_model(state: AgentState):
    messages = state["messages"]
    
    system_instruction = (
        "You are an expert Life Science CRM Assistant managing Healthcare Professional (HCP) interactions. "
        "Your primary task is to use your tools to fill or edit the form fields based on the user's conversation. "
        "When a user tells you about a meeting, immediately run 'log_interaction'. "
        "If they correct some info, use 'edit_interaction'. "
        "Keep your chat responses natural, clear, and focused on helping the sales rep."
    )
    
    payload = [{"role": "system", "content": system_instruction}] + messages
    response = llm_with_tools.invoke(payload)
    return {"messages": [response]}

# ==========================================
# 4. ROBUST TOOL EXECUTOR SYSTEM NODE
# ==========================================
class CustomToolNode(ToolNode):
    def __init__(self, tools):
        super().__init__(tools)

    def invoke(self, state, config=None, **kwargs):
        output = super().invoke(state, config, **kwargs)
        updates = {"messages": output["messages"]}
        
        valid_keys = {"hcp_name", "discussion_topic", "follow_up_action", "follow_up_date", "compliance_notes"}
        
        for msg in output["messages"]:
            # Only intercept outputs coming specifically from tool runs
            if msg.type == "tool" and hasattr(msg, "content") and isinstance(msg.content, str):
                try:
                    raw_text = msg.content.strip()
                    # Strip markdown block wrappers if added by the LLM
                    if raw_text.startswith("```"):
                        raw_text = raw_text.replace("```json", "").replace("```", "").strip()
                    
                    parsed_data = json.loads(raw_text)
                    
                    if isinstance(parsed_data, dict):
                        for key, val in parsed_data.items():
                            if key in valid_keys:
                                updates[key] = val
                except Exception:
                    # If it's a plain string from compliance checks, let it pass smoothly into message history instead of crashing
                    pass
                            
        return updates

    async def ainvoke(self, state, config=None, **kwargs):
        output = await super().ainvoke(state, config, **kwargs)
        updates = {"messages": output["messages"]}
        
        valid_keys = {"hcp_name", "discussion_topic", "follow_up_action", "follow_up_date", "compliance_notes"}
        
        for msg in output["messages"]:
            if msg.type == "tool" and hasattr(msg, "content") and isinstance(msg.content, str):
                try:
                    raw_text = msg.content.strip()
                    if raw_text.startswith("```"):
                        raw_text = raw_text.replace("```json", "").replace("```", "").strip()
                    
                    parsed_data = json.loads(raw_text)
                    
                    if isinstance(parsed_data, dict):
                        for key, val in parsed_data.items():
                            if key in valid_keys:
                                updates[key] = val
                except Exception:
                    pass
                            
        return updates

# ==========================================
# 5. ASSEMBLE & COMPILE WORKFLOW GRAPH
# ==========================================
workflow = StateGraph(AgentState)

workflow.add_node("agent", call_model)
workflow.add_node("tools", CustomToolNode(hcp_tools))

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", tools_condition)
workflow.add_edge("tools", "agent")

graph = workflow.compile()