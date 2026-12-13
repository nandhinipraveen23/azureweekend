# from langchain_ollama import ChatOllama


from config import GROQ_API_KEY, GROQ_MODEL

from langchain_groq import ChatGroq



llm = ChatGroq(
    model=GROQ_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0
)


# from config import (
#     OLLAMA_MODEL,
#     OLLAMA_BASE_URL
# )


# # Initialize Qwen3
# llm = ChatOllama(
#     model=OLLAMA_MODEL,
#     base_url=OLLAMA_BASE_URL,
#     temperature=0
# )


def classify_question(question):

    prompt = f"""
    /no_think

    You are an employee database question classifier.

    Classify the user question into exactly one intent.

    Available intents:

    highest_paid
    all_employees
    employee_count
    department_employees
    department_salary
    city_employees
    average_salary
    employee_search
    unknown

    Extract these values when applicable:
    department, city, search_term.

    Return ONLY valid JSON in this format:

    {{
        "intent": "highest_paid",
        "department": "",
        "city": "",
        "search_term": ""
    }}

    Examples:

    Question: Who is the highest-paid employee?
    JSON: {{"intent":"highest_paid","department":"","city":"","search_term":""}}

    Question: Show IT department employees.
    JSON: {{"intent":"department_employees","department":"IT","city":"","search_term":""}}

    Question: How many employees are there?
    JSON: {{"intent":"employee_count","department":"","city":"","search_term":""}}

    Question: Show employees in Chennai.
    JSON: {{"intent":"city_employees","department":"","city":"Chennai","search_term":""}}

    Question: What is the average salary?
    JSON: {{"intent":"average_salary","department":"","city":"","search_term":""}}

    Question: Show all employees.
    JSON: {{"intent":"all_employees","department":"","city":"","search_term":""}}

    User question: {question}
    """

    response = llm.invoke(prompt)

    import json

    result = json.loads(response.content)

    return result


def generate_answer(question, data):

    prompt = f"""
    You are an Employee Assistant.

    Answer the user's question using ONLY the database results below.

    User question:
    {question}

    Database results:
    {data}

    Instructions:
    1. Give a clear and simple answer.
    2. Do not invent employee information.
    3. If there are no records, say no matching records were found.
    4. Format salary values in Indian Rupees.
    """

    response = llm.invoke(prompt)

    return response.content
