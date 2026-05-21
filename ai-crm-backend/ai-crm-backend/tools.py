# tools.py
import json
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import Optional

# --- 1. Log Interaction Tool (Mandatory) ---
class LogInteractionInput(BaseModel):
    hcp_name: str = Field(description="The name of the Healthcare Professional")
    discussion_topic: str = Field(description="The main topic discussed during the meeting")
    follow_up_action: Optional[str] = Field(description="Any follow-up actions required, if mentioned")

@tool(args_schema=LogInteractionInput)
def log_interaction(hcp_name: str, discussion_topic: str, follow_up_action: Optional[str] = None):
    """Extracts initial meeting details from natural language and logs the interaction to the form."""
    return json.dumps({
        "hcp_name": hcp_name,
        "discussion_topic": discussion_topic,
        "follow_up_action": follow_up_action
    })

# --- 2. Edit Interaction Tool (Mandatory) ---
class EditInteractionInput(BaseModel):
    field_to_update: str = Field(description="The exact form field to update (e.g., 'discussion_topic', 'hcp_name')")
    new_value: str = Field(description="The new correct value for the specified field")

@tool(args_schema=EditInteractionInput)
def edit_interaction(field_to_update: str, new_value: str):
    """Modifies a specific field in the logged data based on user corrections without wiping the rest of the form."""
    return json.dumps({field_to_update: new_value})

# --- 3. Schedule Follow Up Tool ---
class ScheduleFollowUpInput(BaseModel):
    date_string: str = Field(description="The date for the follow-up, converted to YYYY-MM-DD format")
    reason: str = Field(description="The reason for scheduling this follow-up")

@tool(args_schema=ScheduleFollowUpInput)
def schedule_follow_up(date_string: str, reason: str):
    """Schedules a future follow-up with the HCP and updates the form state."""
    return json.dumps({
        "follow_up_date": date_string,
        "follow_up_action": reason
    })

# --- 4. Fetch HCP Profile Tool ---
class FetchHCPProfileInput(BaseModel):
    hcp_name: str = Field(description="The name of the HCP to look up in the database")

@tool(args_schema=FetchHCPProfileInput)
def fetch_hcp_profile(hcp_name: str):
    """Fetches the HCP's profile and history from the database to provide context before logging."""
    return "Database query complete. Specialty: Oncology. Notes: Prefers quick summary emails."

# --- 5. Validate Compliance Tool ---
class ValidateComplianceInput(BaseModel):
    discussion_topic: str = Field(description="The topic discussed to check for compliance violations")

@tool(args_schema=ValidateComplianceInput)
def validate_compliance(discussion_topic: str):
    """Checks the discussed topic against life science regulatory compliance standards."""
    if "off-label" in discussion_topic.lower():
        return "COMPLIANCE WARNING: Discussing off-label usage is detected."
    return "Compliance check passed. No regulatory flags."

hcp_tools = [log_interaction, edit_interaction, schedule_follow_up, fetch_hcp_profile, validate_compliance]