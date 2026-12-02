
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

    return response.content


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

    return response.content


def technician_agent(user_message):

    available = get_available_technicians()

    prompt = f"""
You are the Technician Assignment Agent.

Available technicians:

{available}

Customer request:

{user_message}

Select the most suitable available technician.

Return:

Technician:
Reason:
Priority:
"""

    response = llm.invoke(prompt)

    return response.content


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

    return response.content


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

    return response.content


def genserve_agent(user_message):

    category = classify_request(user_message)

    if "BREAKDOWN" in category:

        breakdown = breakdown_agent(user_message)

        technician = technician_agent(user_message)

        return f"""
🚨 BREAKDOWN AGENT

{breakdown}

👨‍🔧 TECHNICIAN AGENT

{technician}

Suggested Action:
Create a high-priority service ticket and
assign the recommended technician.
"""

    elif "MAINTENANCE" in category:

        return maintenance_agent(user_message)

    elif "AMC" in category:

        return amc_agent(user_message)

    elif "TECHNICIAN" in category:

        return technician_agent(user_message)

    elif "INVENTORY" in category:

        return inventory_agent(user_message)

    else:

        response = llm.invoke(user_message)

        return response.content
