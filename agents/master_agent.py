import json
import re

from typing import TypedDict
 
from langgraph.graph import StateGraph, END
 

 

from graph.employee_graph import ask_employee_assistant
from rag.retriever import ask_hr_question






# from langchain_ollama import ChatOllama

 
# from config import (
#     OLLAMA_MODEL,
#     OLLAMA_BASE_URL
# )
 


 
# ----------------------------------
# 1. Initialize LLM
# ----------------------------------




# Initialize Qwen3
# llm = ChatOllama(
#     model=OLLAMA_MODEL,
#     base_url=OLLAMA_BASE_URL,
#     temperature=0
# )

# ----------------------------------
# 1. Initialize LLM
# ----------------------------------
from config import GROQ_API_KEY, GROQ_MODEL

from langchain_groq import ChatGroq



llm = ChatGroq(
    model=GROQ_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0
)

 

# ----------------------------------
# 2. Define Graph State
# ----------------------------------

class MasterState(TypedDict):

    question: str
    chat_history: list

    standalone_question: str
    route: str

    answer: str
    sources: list


# ----------------------------------
# 3. Contextualize Question
# ----------------------------------

def contextualize_node(state: MasterState):

    question = state["question"]

    history = state.get("chat_history", [])

    # No history means this is a new question
    if not history:

        return {
            "standalone_question": question
        }

    # Use only the most recent 6 messages
    recent_history = history[-6:]

    conversation = ""

    for message in recent_history:

        role = message["role"]

        content = message["content"]

        conversation += (
            f"{role.upper()}: {content}\n"
        )

    prompt = f"""
    /no_think

    You are a conversation context assistant.

    Your task is to understand the latest user question
    using the previous conversation.

    Previous Conversation:

    {conversation}

    Latest User Question:

    {question}

    Instructions:

    1. If the latest question is a follow-up,
       convert it into a complete standalone question.

    2. Use previous conversation to understand
       names, departments and other references.

    3. If it is already a complete question,
       keep it unchanged.

    4. Do not answer the question.

    5. Return only the rewritten question.
    """

    response = llm.invoke(prompt)

    standalone_question = response.content.strip()

    if not standalone_question:
        standalone_question = question

    print("\nORIGINAL QUESTION:", question)

    print(
        "CONTEXTUALIZED QUESTION:",
        standalone_question
    )

    return {
        "standalone_question": standalone_question
    }


# ----------------------------------
# 4. Router Node
# ----------------------------------

def router_node(state: MasterState):

    question = state["standalone_question"]

    prompt = f"""
    /no_think

    Classify the question into one category.

    employee_db:
    Employee names, salaries, departments,
    cities, employee count and employee details.

    hr_policy:
    Annual leave, sick leave, casual leave,
    work from home, maternity leave,
    reimbursement and HR policies.

    unknown:
    Other unrelated questions.

    User Question:
    {question}

    Return only valid JSON.

    Example:
    {{"route": "employee_db"}}
    """

    response = llm.invoke(prompt)

    result = response.content.strip()

    result = result.replace("```json", "").replace("```", "").strip()

    match = re.search(r"\{.*\}", result, re.DOTALL)

    route = "unknown"

    if match:

        try:

            data = json.loads(match.group())

            route = data.get("route", "unknown")

        except json.JSONDecodeError:

            route = "unknown"

    if route not in [
        "employee_db",
        "hr_policy",
        "unknown"
    ]:

        route = "unknown"

    print("SELECTED ROUTE:", route)

    return {
        "route": route
    }


# ----------------------------------
# 5. Employee Agent Node
# ----------------------------------

def employee_node(state: MasterState):

    question = state["standalone_question"]

    result = ask_employee_assistant(question)

    return {
        "answer": result["answer"],
        "sources": []
    }


# ----------------------------------
# 6. HR RAG Agent Node
# ----------------------------------

def hr_node(state: MasterState):

    question = state["standalone_question"]

    result = ask_hr_question(question)

    return {
        "answer": result["answer"],
        "sources": result["sources"]
    }


# ----------------------------------
# 7. Unknown Node
# ----------------------------------

def unknown_node(state: MasterState):

    return {
        "answer": (
            "I can answer questions about employee "
            "records and HR policies. Please ask "
            "a relevant question."
        ),
        "sources": []
    }


# ----------------------------------
# 8. Conditional Routing
# ----------------------------------

def select_agent(state: MasterState):

    if state["route"] == "employee_db":

        return "employee"

    elif state["route"] == "hr_policy":

        return "hr"

    return "unknown"


# ----------------------------------
# 9. Build LangGraph
# ----------------------------------

workflow = StateGraph(MasterState)

workflow.add_node(
    "contextualize",
    contextualize_node
)

workflow.add_node(
    "router",
    router_node
)

workflow.add_node(
    "employee",
    employee_node
)

workflow.add_node(
    "hr",
    hr_node
)

workflow.add_node(
    "unknown",
    unknown_node
)


workflow.set_entry_point("contextualize")


workflow.add_edge(
    "contextualize",
    "router"
)


workflow.add_conditional_edges(
    "router",
    select_agent,
    {
        "employee": "employee",
        "hr": "hr",
        "unknown": "unknown"
    }
)


workflow.add_edge("employee", END)

workflow.add_edge("hr", END)

workflow.add_edge("unknown", END)


master_graph = workflow.compile()


# ----------------------------------
# 10. Public Function
# ----------------------------------

def ask_master_assistant(
    question,
    chat_history=None
):

    result = master_graph.invoke({

        "question": question,

        "chat_history": chat_history or [],

        "standalone_question": "",

        "route": "",

        "answer": "",

        "sources": []

    })

    return result
