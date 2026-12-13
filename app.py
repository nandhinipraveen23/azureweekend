

import streamlit as st



from config import  GROQ_MODEL


 

from database.db import (
    get_all_employees,
    search_employee,
    get_employees_by_department,
    get_department_salary
)

from graph.employee_graph import ask_employee_assistant

from agents.master_agent import ask_master_assistant



from pathlib import Path

from rag.ingest import ingest_pdf
from rag.retriever import ask_hr_question

def ai_employee_chat():

    st.title("AI Employee Assistant")

    st.write(
        "Ask questions about employee records "
        "and HR policies."
    )

    # Initialize conversation history
    if "master_chat_history" not in st.session_state:

        st.session_state.master_chat_history = []


    # Clear conversation button
    if st.button("Clear Chat"):

        st.session_state.master_chat_history = []

        st.rerun()


    # Display previous conversations
    for chat in st.session_state.master_chat_history:

        with st.chat_message(chat["role"]):

            st.markdown(chat["content"])


    # Receive user question
    question = st.chat_input(
        "Ask your question..."
    )


    if question:

        # Save previous history before adding
        # the current question
        chat_history = (
            st.session_state.master_chat_history.copy()
        )


        # Display user message
        with st.chat_message("user"):

            st.markdown(question)


        # Add user message to history
        st.session_state.master_chat_history.append({

            "role": "user",

            "content": question

        })


        # Generate assistant response
        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                result = ask_master_assistant(
                    question,
                    chat_history
                )

                answer = result["answer"]

                st.markdown(answer)

                st.caption(
                    "Agent selected: "
                    + result["route"]
                )


                # Display sources
                if result["sources"]:

                    st.markdown("**Sources:**")

                    for source in result["sources"]:

                        st.write(
                            source["source"],
                            "- Page",
                            source["page"]
                        )


        # Save assistant response
        st.session_state.master_chat_history.append({

            "role": "assistant",

            "content": answer

        })

# Page configuration
st.set_page_config(
    page_title="Employee Assistant RAG",
    page_icon="👨‍💼",
    layout="wide"
)


# Application heading
st.title("👨‍💼 AI Employee Assistant")

st.subheader(
    "RAG + Agentic AI + LangGraph"
)

st.write(
    "Welcome to our intelligent Employee Assistant."
)


# Sidebar
st.sidebar.title("Navigation")

menu = st.sidebar.radio(
    "Select Module",
    [
        "Home",
        "Employee Management",
        "HR Document Assistant",
        "Analytics",
        "AI Employee Chat"

    ]
)


# Home page
if menu == "Home":

    st.header("Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "AI Model",
        GROQ_MODEL
    )

    col2.metric(
        "AI Framework",
        "LangGraph"
    )

    col3.metric(
        "RAG System",
        "ChromaDB"
    )

    st.info(
        "Our Employee Assistant will answer questions "
        "using employee records and HR documents."
    )

    st.markdown("### Features")

    st.write("1. Employee information retrieval")

    st.write("2. Salary and department analysis")

    st.write("3. HR policy question answering")

    st.write("4. Document-based RAG")

    st.write("5. AI agent workflow")


elif menu == "Employee Management":
    st.title("👥 Employee Management")

    try:

        # Fetch all employees
        employees = get_all_employees()

        # Metrics
        col1, col2 = st.columns(2)

        col1.metric(
            "Total Employees",
            len(employees)
        )

        col2.metric(
            "Total Departments",
            employees["department"].nunique()
        )

        st.divider()

        # Search
        st.subheader("Search Employee")

        search_text = st.text_input(
            "Enter employee name or email"
        )

        if search_text:

            result = search_employee(search_text)

        else:

            result = employees

        st.dataframe(
            result,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Department filter
        st.subheader("Filter by Department")

        departments = sorted(
            employees["department"].dropna().unique().tolist()
        )

        selected_department = st.selectbox(
            "Select Department",
            ["All Departments"] + departments
        )

        if selected_department == "All Departments":

            filtered_data = employees

        else:

            filtered_data = get_employees_by_department(
                selected_department
            )

        st.dataframe(
            filtered_data,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:

        st.error(f"Database error: {e}")


   



elif menu == "HR Document Assistant":

    st.title("📚 HR Document Assistant")

    st.write(
        "Upload HR policy PDFs and ask questions "
        "based on their contents."
    )

    # PDF upload
    uploaded_file = st.file_uploader(
        "Upload HR Policy PDF",
        type=["pdf"]
    )

    if st.button("Process PDF"):

        if uploaded_file is None:

            st.warning("Please upload a PDF first.")

        else:

            try:

                # Save uploaded PDF
                project_dir = Path(__file__).resolve().parent

                document_folder = (
                    project_dir
                    / "data"
                    / "hr_documents"
                )

                document_folder.mkdir(
                    parents=True,
                    exist_ok=True
                )

                safe_filename = Path(
                    uploaded_file.name
                ).name

                pdf_path = (
                    document_folder
                    / safe_filename
                )

                pdf_path.write_bytes(
                    uploaded_file.getvalue()
                )

                # Ingest PDF
                with st.spinner(
                    "Reading PDF and creating embeddings..."
                ):

                    total_chunks = ingest_pdf(pdf_path)

                st.success(
                    f"PDF processed successfully! "
                    f"{total_chunks} chunks stored in ChromaDB."
                )

                st.session_state.hr_document_ready = True

            except Exception as e:

                st.error(f"PDF processing failed: {e}")

    st.divider()

    st.subheader("Ask HR Policy Questions")

    if "hr_messages" not in st.session_state:

        st.session_state.hr_messages = []

    # Display chat history
    for message in st.session_state.hr_messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # Chat input
    question = st.chat_input(
        "Ask about annual leave, sick leave, WFH..."
    )

    if question:

        st.session_state.hr_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Searching HR documents..."):

                try:

                    result = ask_hr_question(question)

                    answer = result["answer"]

                    st.markdown(answer)

                    if result["sources"]:

                        st.markdown("**Sources:**")

                        for source in result["sources"]:

                            st.caption(
                                f'{source["source"]} - '
                                f'Page {source["page"]}'
                            )

                    st.session_state.hr_messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    st.error(f"RAG error: {e}")


elif menu == "Analytics":

    st.title("📊 Employee Analytics")

    try:

        salary_data = get_department_salary()

        st.subheader("Department-wise Salary Analysis")

        st.dataframe(
            salary_data,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Average Salary by Department")

        chart_data = salary_data.set_index("department")

        st.bar_chart(
            chart_data["average_salary"]
        )

    except Exception as e:

        st.error(f"Database error: {e}")


 # AI EMPLOYEE CHAT
elif menu == "AI Employee Chat":

    ai_employee_chat()

