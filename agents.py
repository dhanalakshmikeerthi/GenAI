import os
import re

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

    try:
        text = response.text

        if isinstance(text, str) and text.strip():
            return text.strip()

    except Exception:
        pass

    content = response.content

    if isinstance(content, str):
        return content.strip()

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


def classify_request(user_message):

    prompt = f"""
You are the Supervisor Agent for GenServe AI.

Classify the request into exactly ONE category:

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

    result = clean_response(response).upper()

    categories = [
        "BREAKDOWN",
        "MAINTENANCE",
        "AMC",
        "TECHNICIAN",
        "INVENTORY",
        "GENERAL"
    ]

    for category in categories:

        if category in result:
            return category

    return "GENERAL"


def extract_generator_id(message):

    match = re.search(
        r"\bDG[- ]?\d{3}\b",
        message.upper()
    )

    if match:

        return match.group(0).replace(" ", "-")

    return "Not specified"


def breakdown_agent(user_message):

    generator_id = extract_generator_id(user_message)

    generator = get_generator(generator_id)

    prompt = f"""
You are the Breakdown Agent for GenServe AI.

User request:
{user_message}

Generator information:
{generator}

Return ONLY these fields:

Problem:
Priority:
Recommended Action:

Do not provide physical repair instructions.
"""

    response = llm.invoke(prompt)

    return {
        "generator": generator_id,
        "analysis": clean_response(response)
    }


def technician_agent(user_message):

    available = get_available_technicians()

    prompt = f"""
You are the Technician Assignment Agent.

Available technicians:
{available}

Customer request:
{user_message}

Select the best available technician.

Return ONLY:

Technician:
Location:
Availability:
Reason:
Priority:

Do not provide repair instructions.
"""

    response = llm.invoke(prompt)

    return clean_response(response)


def maintenance_agent(user_message):

    prompt = f"""
You are the Maintenance Agent.

User request:
{user_message}

Return ONLY:

Priority:
Analysis:
Recommended Action:

Do not provide physical repair instructions.
"""

    response = llm.invoke(prompt)

    return clean_response(response)


def amc_agent(user_message):

    prompt = f"""
You are the AMC Agent.

User request:
{user_message}

Return ONLY:

Customer:
Generator:
AMC Status:
Recommended Action:

Do not invent information.
"""

    response = llm.invoke(prompt)

    return clean_response(response)


def inventory_agent(user_message):

    current_inventory = check_inventory()

    prompt = f"""
You are the Inventory Agent.

Current inventory:
{current_inventory}

User request:
{user_message}

Return ONLY:

Required Part:
Available Quantity:
Action:

Do not invent stock quantities.
"""

    response = llm.invoke(prompt)

    return clean_response(response)


def genserve_agent(user_message):

    category = classify_request(user_message)

    if category == "BREAKDOWN":

        breakdown = breakdown_agent(user_message)

        technician = technician_agent(user_message)

        generator_id = breakdown["generator"]

        generator = get_generator(generator_id)

        customer = (
            generator["customer"]
            if generator
            else "Not identified"
        )

        ticket = create_service_ticket(
            customer=customer,
            generator_id=generator_id,
            issue=breakdown["analysis"],
            priority="URGENT",
            technician=technician
        )

        return {
            "category": "BREAKDOWN",
            "generator": generator_id,
            "customer": customer,
            "breakdown": breakdown["analysis"],
            "technician": technician,
            "ticket": ticket
        }

    elif category == "MAINTENANCE":

        result = maintenance_agent(user_message)

        return {
            "category": "MAINTENANCE",
            "result": result
        }

    elif category == "AMC":

        result = amc_agent(user_message)

        return {
            "category": "AMC",
            "result": result
        }

    elif category == "TECHNICIAN":

        result = technician_agent(user_message)

        return {
            "category": "TECHNICIAN",
            "result": result
        }

    elif category == "INVENTORY":

        result = inventory_agent(user_message)

        return {
            "category": "INVENTORY",
            "result": result
        }

    else:

        return {
            "category": "GENERAL",
            "result": (
                "Please provide more details about "
                "the generator service requirement."
            )
        }



    

    

