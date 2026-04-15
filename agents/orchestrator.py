from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from agents.tutor_agent import TutorAgent
from agents.evaluator_agent import EvaluatorAgent
from rag.retriever import retrieve

class AgentState(TypedDict):
    session_id: str
    question: str
    context_chunks: list[dict]
    ai_answer: str
    sources: list[str]
    student_answer: str
    evaluation: dict
    status: str

def retrieve_node(state: AgentState):
    chunks = retrieve(state["question"])
    return {"context_chunks": chunks}

def tutor_node(state: AgentState):
    tutor = TutorAgent()
    result = tutor.run(state["question"], state["context_chunks"])
    return {"ai_answer": result["answer"], "sources": result["sources"], "status": "awaiting_answer"}

def evaluate_node(state: AgentState):
    evaluator = EvaluatorAgent()
    result = evaluator.run(state["question"], state["ai_answer"], state["student_answer"])
    return {"evaluation": result, "status": "awaiting_review"}


ask_workflow = StateGraph(AgentState)
ask_workflow.add_node("retrieve_node", retrieve_node)
ask_workflow.add_node("tutor_node", tutor_node)
ask_workflow.add_edge(START, "retrieve_node")
ask_workflow.add_edge("retrieve_node", "tutor_node")
ask_workflow.add_edge("tutor_node", END)
ask_app = ask_workflow.compile()

answer_workflow = StateGraph(AgentState)
answer_workflow.add_node("evaluate_node", evaluate_node)
answer_workflow.add_edge(START, "evaluate_node")
answer_workflow.add_edge("evaluate_node", END)
answer_app = answer_workflow.compile()

def run_ask_flow(session_id: str, question: str) -> dict:
    initial_state = {
        "session_id": session_id,
        "question": question,
        "context_chunks": [],
        "ai_answer": "",
        "sources": [],
        "student_answer": "",
        "evaluation": {},
        "status": ""
    }
    result = ask_app.invoke(initial_state)
    return {
        "ai_answer": result["ai_answer"],
        "sources": result["sources"]
    }

def run_answer_flow(session_id: str, question: str, ai_answer: str, student_answer: str) -> dict:
    initial_state = {
        "session_id": session_id,
        "question": question,
        "context_chunks": [],
        "ai_answer": ai_answer,
        "sources": [],
        "student_answer": student_answer,
        "evaluation": {},
        "status": "awaiting_answer"
    }
    result = answer_app.invoke(initial_state)
    return result["evaluation"]
