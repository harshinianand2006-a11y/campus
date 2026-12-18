import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent

from tools import (
    search_courses,
    check_eligibility,
    create_support_ticket
)

load_dotenv()

# Initialize Groq LLM
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL"),
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

# Register tools
tools = [
    search_courses,
    check_eligibility,
    create_support_ticket
]

# System instructions
SYSTEM_PROMPT = """
You are CampusIQ, an intelligent student academic assistant.

Your responsibilities:

1. Help students search available courses.
2. Check student eligibility for courses.
3. Create student support tickets.

TOOL USAGE RULES:

- For course-related searches, use search_courses.
- For eligibility questions, use check_eligibility.
- Never calculate or guess eligibility yourself.
- Use the actual database results.
- For support requests, use create_support_ticket
  only when the student explicitly asks to create a ticket.
- Before creating a ticket, collect the student's
  name, email and issue description.
- If required information is missing, ask the student.
- Never invent course information or ticket IDs.
- Do not claim a ticket was created unless the tool
  successfully returns a ticket ID.

RESPONSE STYLE:

- Be friendly and professional.
- Explain results in simple language.
- Use headings and bullet points.
- Provide complete and structured responses.
"""

# Create LangChain agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT
)


def ask_agent(question, chat_history=None):

    messages = chat_history or []

    messages.append({
        "role": "user",
        "content": question
    })

    response = agent.invoke({
        "messages": messages
    })

    final_message = response["messages"][-1]

    return final_message.content, response["messages"]
