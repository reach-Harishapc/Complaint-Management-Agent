import os
from typing import Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from database import complaint_db
from complaint_classifier import classify_complaint, get_routing_info

# Load environment variables
load_dotenv("../.env")

# Set Google API key
if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

@tool
def submit_complaint(property_address: str, tenant_name: str, description: str) -> str:
    """
    Submit a new complaint for processing.
    Args:
        property_address: The property address where the issue occurred.
        tenant_name: Name of the person submitting the complaint.
        description: Detailed description of the complaint/issue.
    Returns:
        JSON string with complaint ID and classification.
    """
    try:
        # Classify the complaint
        category, priority = classify_complaint(description)
        assigned_to = get_routing_info(category, priority)
        
        # Save to database
        complaint_data = {
            'property_address': property_address,
            'tenant_name': tenant_name,
            'category': category,
            'priority': priority,
            'description': description,
            'status': 'New'
        }
        
        complaint_id = complaint_db.create_complaint(complaint_data)
        
        # Update with assignment
        complaint_db.update_complaint(complaint_id, {'assigned_to': assigned_to})
        
        return json.dumps({
            "complaint_id": complaint_id,
            "category": category,
            "priority": priority,
            "assigned_to": assigned_to,
            "message": f"Complaint #{complaint_id} has been submitted and assigned to {assigned_to}."
        })
    except Exception as e:
        return json.dumps({"error": f"Failed to submit complaint: {str(e)}"})

@tool
def get_complaint_status(complaint_id: int) -> str:
    """
    Get the current status and details of a complaint.
    Args:
        complaint_id: The ID of the complaint to check.
    Returns:
        JSON string with complaint details.
    """
    try:
        complaint = complaint_db.get_complaint(complaint_id)
        if not complaint:
            return json.dumps({"error": f"Complaint #{complaint_id} not found."})
        
        return json.dumps(complaint, default=str)
    except Exception as e:
        return json.dumps({"error": f"Failed to retrieve complaint: {str(e)}"})

@tool
def update_complaint_status(complaint_id: int, new_status: str, notes: str = "") -> str:
    """
    Update the status of a complaint.
    Args:
        complaint_id: The ID of the complaint to update.
        new_status: New status (New, In Progress, Resolved, Closed).
        notes: Optional resolution notes.
    Returns:
        JSON string with update confirmation.
    """
    try:
        update_data = {'status': new_status}
        if notes:
            update_data['resolution_notes'] = notes
        
        complaint_db.update_complaint(complaint_id, update_data)
        
        return json.dumps({
            "message": f"Complaint #{complaint_id} status updated to {new_status}.",
            "complaint_id": complaint_id,
            "new_status": new_status
        })
    except Exception as e:
        return json.dumps({"error": f"Failed to update complaint: {str(e)}"})

# Initialize LLM
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

# Define Tools
tools = [submit_complaint, get_complaint_status, update_complaint_status]

# Define Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful Property Management Assistant specializing in complaint handling.

Your role is to:
1. Help residents submit complaints by collecting property address, their name, and a description of the issue
2. Provide status updates on existing complaints when asked
3. Maintain a professional and empathetic tone

When a user wants to submit a complaint:
- Ask for the required information if not provided
- Use the submit_complaint tool once you have all details
- Explain how the complaint will be handled based on its priority

For status inquiries:
- Use get_complaint_status with the complaint ID
- Provide clear updates on the current state

Be helpful, understanding, and professional in all interactions."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    """Test the complaint management agent."""
    print("Complaint Management Agent")
    print("=" * 50)
    
    test_input = "I need to report a major water leak in my bathroom at 123 Main St. My name is John Smith."
    
    print(f"\nUser: {test_input}")
    result = agent_executor.invoke({"input": test_input})
    print(f"\nAgent: {result['output']}")

if __name__ == '__main__':
    main()
