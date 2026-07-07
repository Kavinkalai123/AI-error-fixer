import os
from typing import List
from unittest import result

from langchain.chains import RetrievalQA
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain_community.vectorstores import Chroma
from langgraph.graph import StateGraph
from typing_extensions import TypedDict

from src.ai_error_fixer.store import LocalVectorDB


class IngestState(TypedDict):
    source_files: List[dict]
    logs: str
    persist_directory: str
    documents: List
    vector_store: Chroma


class QueryState(TypedDict):
    query: str
    persist_directory: str
    response: str
    retriever: object


def build_prompt_template() -> PromptTemplate:
    prompt_text = (
        "You are an AI debugging assistant. Use the retrieved source code and logs to answer the user's error prompt. "
        "The source files may be in any programming language, so use the file path and language metadata to understand the code context. "
        "Return a clear solution explanation, including the likely root cause, the files involved, and the recommended steps to resolve the issue. "
        "Do not rewrite or patch the code directly; instead describe what should change and why. "
        "If the information is incomplete, explain what additional log or source file details are required.\n\n"
        "Context:\n{context}\n\n"
        "Error prompt:\n{question}\n"
    )
    return PromptTemplate(
        template=prompt_text,
        input_variables=["context", "question"],
    )


def prepare_documents(state: IngestState) -> dict:
    vector_db = LocalVectorDB(state["persist_directory"])
    documents = vector_db.build_documents(state["source_files"], state["logs"])
    return {"documents": documents}

def build_and_persist_store(state: IngestState) -> dict:
    print("Creating LocalVectorDB...")

    vector_db = LocalVectorDB(state["persist_directory"])

    print("Preparing documents...")
    documents = state.get("documents", [])

    print(f"Number of documents: {len(documents)}")

    print("Creating Chroma store...")
    store = vector_db.create_or_load_store(documents)

    print("Chroma store created successfully")

    return {"vector_store": store}
''''''
def build_and_persist_store(state: IngestState) -> dict:
    vector_db = LocalVectorDB(state["persist_directory"])
    documents = state.get("documents", [])
    store = vector_db.create_or_load_store(documents)
    return {"vector_store": store}
''''''


def load_retriever(state: QueryState) -> dict:
    vector_db = LocalVectorDB(state["persist_directory"])
    retriever = vector_db.get_retriever(k=4)
    return {"retriever": retriever}


def answer_error(state: QueryState) -> dict:
    retriever = state["retriever"]
    query = state["query"]

    prompt = build_prompt_template()

    llm = ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.3-70b-versatile",
        temperature=0.1,
    )

    qa = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": prompt},
    )

    result = qa.invoke({"query": query})

    answer = result["result"]
    sources = result["source_documents"]


    return {
    "response": answer,
    "sources": [
        doc.metadata["path"]
        for doc in sources
    ]
}

   # result = qa.run(query)

   # return {"response": result}


def create_ingest_graph():
    graph = StateGraph(IngestState)
    graph.add_node("prepare_documents", prepare_documents)
    graph.add_node("build_and_persist_store", build_and_persist_store)
    graph.add_edge("prepare_documents", "build_and_persist_store")
    graph.set_entry_point("prepare_documents")
    graph.set_finish_point("build_and_persist_store")
    return graph.compile()


def create_query_graph():
    graph = StateGraph(QueryState)
    graph.add_node("load_retriever", load_retriever)
    graph.add_node("answer_error", answer_error)
    graph.add_edge("load_retriever", "answer_error")
    graph.set_entry_point("load_retriever")
    graph.set_finish_point("answer_error")
    return graph.compile()


ingest_graph = create_ingest_graph()
query_graph = create_query_graph()


def run_ingest_workflow(source_files: List[dict], logs: str, persist_directory: str = "chroma_db") -> None:
    state: IngestState = {
        "source_files": source_files,
        "logs": logs,
        "persist_directory": persist_directory,
        "documents": [],
        "vector_store": None,
    }
    ingest_graph.invoke(state)


def run_query_workflow(query: str, persist_directory: str = "chroma_db") -> str:
    state: QueryState = {
        "query": query,
        "persist_directory": persist_directory,
        "response": "",
        "retriever": None,
    }
    result = query_graph.invoke(state)
    return result["response"]