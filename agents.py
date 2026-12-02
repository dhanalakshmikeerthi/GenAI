
import os

from langchain_google_genai import ChatGoogleGenerativeAI

from tools import (
    get_generator,
    get_available_technicians,
    check_maintenance,
    check_inventory,
    create_service_ticket
)

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def clean_response(response):
    """
    Extract only human-readable text from Gemini response.
    Removes Gemini content metadata/signatures.
    """

    # Best option: LangChain's text property
    try:
        text = response.text
        if isinstance(text, str) and text.strip():
            return text.strip()
    except Exception:
        pass

    content = response.content

    # Normal string
    if isinstance(content, str):
        return content.strip()

    # Gemini content blocks
    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    text = block.get("text", "")
                    if text:
                        text_parts.append(text)

        return "\n".join(text_parts).strip()

    return ""
    
def extract_text(response):
    content = response.content

    # Normal string response
    if isinstance(content, str):
        return content.strip()

    # Gemini may return a list of content blocks
    if isinstance(content, list):
        output = []

        for item in content:
            if isinstance(item, dict):
                if item.get("type") == "text":
                    output.append(item.get("text", ""))
                elif "text" in item:
                    output.append(item["text"])

        return "\n".join(output).strip()

        return str(content).strip()

def classify_request(user_message):
    prompt = f"""
You are the Supervisor Agent for GenServe AI.

Classify the user's request into exactly ONE of these categories:

BREAKDOWN
MAINTENANCE
AMC
TECHNICIAN
INVENTORY
GENERAL

User request:
{user_message}

Return ONLY the category name.
"""

    response = llm.invoke(prompt)

    content = response.content

    if isinstance(content, str):
        category = content.strip().upper()
    elif isinstance(content, list):
        category = " ".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict)
        ).strip().upper()
    else:
        category = ""

    valid_categories = [
        "BREAKDOWN",
        "MAINTENANCE",
        "AMC",
        "TECHNICIAN",
        "INVENTORY",
        "GENERAL"
    ]

    for valid in valid_categories:
        if valid in category:
            return valid

    return "GENERAL"


def breakdown_agent(user_message):

    prompt = f"""
You are the Breakdown Agent for GenServe AI.

Analyze this generator complaint:

{user_message}

Return:

Customer:
Generator:
Problem:
Priority:
Recommended business action:

Do not provide unsafe repair instructions.
"""

    response = llm.invoke(prompt)
    
    return extract_text(response)

    


def maintenance_agent(user_message):

    prompt = f"""
You are the Maintenance Agent.

Analyze this request:

{user_message}

Determine whether maintenance is:
- Due
- Urgent
- Routine
- Unknown

Recommend the next business action.

Do not provide unsafe repair instructions.
"""

    response = llm.invoke(prompt)
   
    return extract_text(response)



def technician_agent(user_message):
    available = get_available_technicians()

    prompt = f"""
You are the Technician Assignment Agent for GenServe AI.

Available technicians:
{available}

Customer request:
{user_message}

Select the most suitable available technician.

Return EXACTLY in this format:

Technician: <name>
Location: <location>
Availability: <status>
Priority: <priority>
Reason: <short reason>
Action: <recommended business action>

Do not give technical repair instructions.
"""

    response = llm.invoke(prompt)

    return extract_text(response)


def inventory_agent(user_message):

    prompt = f"""
You are the Inventory Agent.

Current inventory:

{check_inventory("Battery")}
{check_inventory("Air Filter")}
{check_inventory("Fuel Filter")}
{check_inventory("Starter Motor")}
{check_inventory("Engine Oil")}

User request:

{user_message}

Identify required parts and available quantities.
"""

    response = llm.invoke(prompt)
    
    return extract_text(response)




def amc_agent(user_message):

    prompt = f"""
You are the AMC Agent for GenServe AI.

Analyze:

{user_message}

Explain the AMC-related business action
that should be taken.

Do not invent AMC information.
"""

    response = llm.invoke(prompt)
   
    return extract_text(response)




def genserve_agent(user_message):

    category = classify_request(user_message)

    if category == "BREAKDOWN":

        breakdown = breakdown_agent(user_message)
        technician = technician_agent(user_message)

        return f"""
## 🚨 GenServe AI — Breakdown Alert

**Request Type:** BREAKDOWN

**Customer Request:**
{user_message}

### 🔧 Breakdown Analysis
{breakdown}

### 👨‍🔧 Technician Assignment
{technician}

### ✅ Recommended Action
Dispatch the assigned technician for urgent inspection and create a service ticket.

**Status:** High Priority
"""

    elif category == "MAINTENANCE":

        result = maintenance_agent(user_message)

        return f"""
## 🛠️ GenServe AI — Maintenance Request

**Request Type:** MAINTENANCE

{result}

### ✅ Recommended Action
Schedule the required maintenance service.
"""

    elif category == "AMC":

        result = amc_agent(user_message)

        return f"""
## 📄 GenServe AI — AMC Management

**Request Type:** AMC

{result}

### ✅ Recommended Action
Review the AMC status and initiate follow-up where required.
"""

    elif category == "TECHNICIAN":

        result = technician_agent(user_message)

        return f"""
## 👨‍🔧 GenServe AI — Technician Assignment

**Request Type:** TECHNICIAN

{result}
"""

    elif category == "INVENTORY":

        result = inventory_agent(user_message)

        return f"""
## 📦 GenServe AI — Inventory Check

**Request Type:** INVENTORY

{result}
"""

    else:

        return f"""
## 🤖 GenServe AI

**Request Type:** GENERAL

**Request:**
{user_message}

Please provide more details about the generator service requirement.
"""

