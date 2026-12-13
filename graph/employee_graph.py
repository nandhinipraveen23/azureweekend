import json

from typing import TypedDict, Any

from langgraph.graph import StateGraph, END

from agents.employee_agent import (
    classify_question,
    generate_answer
)

from database.db import (
    get_all_employees,
    get_highest_paid_employee,
    get_employee_count,
    get_employees_by_department,
    get_employees_by_city,
    get_department_salary,
    get_overall_average_salary,
    search_employee
)


# Define Graph State
class EmployeeState(TypedDict):

    question: str
    intent: str
    parameters: dict
    data: Any
    answer: str


# NODE 1: Classify the question
def classify_node(state: EmployeeState):

    question = state["question"]

    result = classify_question(question)

    print("\nCLASSIFICATION RESULT:")
    print(result)

    return {
        "intent": result.get("intent", "unknown"),
        "parameters": result
    }


# NODE 2: Retrieve employee information
def retrieve_node(state: EmployeeState):

    intent = state["intent"]
    parameters = state["parameters"]

    print("\nSELECTED INTENT:", intent)

    if intent == "highest_paid":

        data = get_highest_paid_employee()

    elif intent == "all_employees":

        data = get_all_employees().to_dict(
            orient="records"
        )

    elif intent == "employee_count":

        data = get_employee_count()

    elif intent == "department_employees":

        department = parameters.get("department", "")

        if not department:
            data = []
        else:
            data = get_employees_by_department(
                department
            ).to_dict(orient="records")

    elif intent == "department_salary":

        data = get_department_salary().to_dict(
            orient="records"
        )

    elif intent == "city_employees":

        city = parameters.get("city", "")

        if not city:
            data = []
        else:
            data = get_employees_by_city(city)

    elif intent == "average_salary":

        data = get_overall_average_salary()

    elif intent == "employee_search":

        search_term = parameters.get("search_term", "")

        if not search_term:
            data = []
        else:
            data = search_employee(
                search_term
            ).to_dict(orient="records")

    else:

        data = []

    print("\nDATABASE RESULT:")
    print(data)

    return {"data": data}


# NODE 3: Generate answer
def answer_node(state: EmployeeState):

    question = state["question"]
    data = state["data"]

    if state["intent"] == "unknown":

        answer = (
            "Sorry, I could not understand your question. "
            "Please ask about employees, departments or salaries."
        )

    else:

        answer = generate_answer(
            question,
            data
        )

    return {"answer": answer}


# Build LangGraph
def create_employee_graph():

    workflow = StateGraph(EmployeeState)

    workflow.add_node(
        "classify",
        classify_node
    )

    workflow.add_node(
        "retrieve",
        retrieve_node
    )

    workflow.add_node(
        "answer",
        answer_node
    )

    workflow.set_entry_point("classify")

    workflow.add_edge(  "classify",   "retrieve"  )

    workflow.add_edge(
        "retrieve",
        "answer"
    )

    workflow.add_edge(
        "answer",
        END
    )

    return workflow.compile()


# Create graph instance
employee_graph = create_employee_graph()


# Public function to ask questions
def ask_employee_assistant(question):

    result = employee_graph.invoke({
        "question": question,
        "intent": "",
        "parameters": {},
        "data": [],
        "answer": ""
    })

    return result

