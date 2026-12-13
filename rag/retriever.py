
 

from rag.vector_store import get_vector_store
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, GROQ_MODEL

 

llm = ChatGroq(
    model=GROQ_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0
)


def ask_hr_question(question):

    # Load ChromaDB
    vector_store = get_vector_store()

    # Retrieve the top 3 relevant chunks
    documents = vector_store.similarity_search(
        question,
        k=3
    )

    # Handle empty retrieval
    if not documents:

        return {
            "answer": (
                "No relevant HR document information was found. "
                "Please upload an HR policy PDF first."
            ),
            "sources": []
        }

    # Prepare retrieved context
    context_parts = []
    sources = []

    for document in documents:

        source = document.metadata.get(
            "source", "Unknown"
        )

        page = document.metadata.get(
            "page", "Unknown"
        )

        context_parts.append(
            f"""
            Source: {source}
            Page: {page}

            Content:
            {document.page_content}
            """
        )

        source_info = {
        "source": source,
        "page": page
        }

    if source_info not in sources:
        sources.append(source_info)

    context = "\n\n".join(context_parts)

    # Generate answer using retrieved context
    prompt = f"""
    /no_think

    You are an HR Policy Assistant.

    Answer the user's question using ONLY the
    information provided in the retrieved documents.

    If the documents do not contain the answer,
    clearly say that the uploaded HR documents
    do not specify this information.

    Do not invent company policies.

    User Question:
    {question}

    Retrieved Document Context:
    {context}

    Provide a simple and clear answer.
    Mention the source document and page number.
    """

    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "sources": sources
    }

