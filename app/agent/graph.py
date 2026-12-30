
from typing import TypedDict

from langgraph.graph import StateGraph, END
from sqlalchemy import text

from app.db import engine
from app.rag.retriever import retrieve
from app.providers.llm import generate
from app.agent.guardrails import check_evidence_sufficiency


class State(TypedDict, total=False):
    question: str
    evidence: list[dict]
    answer: str
    needs_human_review: bool
    review_reason: str | None
    escalation_id: int | None


def retrieval_node(s: State):
    return {
        "evidence": retrieve(s["question"])
    }


def save_escalation(question: str, reason: str) -> int:
    query = text("""
        INSERT INTO escalation_events (question, reason)
        VALUES (:question, :reason)
        RETURNING event_id
    """)

    with engine.begin() as conn:
        event_id = conn.execute(
            query,
            {
                "question": question,
                "reason": reason
            }
        ).scalar_one()

    return event_id


def answer_node(s: State):
    evidence = s.get("evidence", [])
    abstention_reason = None

    if not evidence:
        abstention_reason = "No evidence retrieved"

    else:
        abstention_reason = check_evidence_sufficiency(
            s["question"],
            evidence
        )

    if abstention_reason:
        escalation_id = save_escalation(
            s["question"],
            abstention_reason
        )

        return {
            "answer": (
                "I cannot safely provide this answer "
                "from the available documentation. "
                "Please consult an authorised technician."
            ),
            "needs_human_review": True,
            "review_reason": abstention_reason,
            "escalation_id": escalation_id
        }

    references = [
        (
            f"[S{i}] {item['filename']} "
            f"page {item.get('page_number')}: "
            f"{item['content']}"
        )
        for i, item in enumerate(evidence, 1)
    ]

    prompt = (
        "Question: "
        + s["question"]
        + "\n\nEvidence:\n"
        + "\n\n".join(references)
    )

    answer = generate(prompt)

    mock_mode = answer.startswith("MOCK MODE")

    if mock_mode:
        reason = "LLM mock mode"

        escalation_id = save_escalation(
            s["question"],
            reason
        )
    else:
        reason = None
        escalation_id = None

    return {
        "answer": answer,
        "needs_human_review": mock_mode,
        "review_reason": reason,
        "escalation_id": escalation_id
    }


def make_agent():
    graph = StateGraph(State)

    graph.add_node("retrieve", retrieval_node)
    graph.add_node("answer", answer_node)

    graph.set_entry_point("retrieve")

    graph.add_edge("retrieve", "answer")
    graph.add_edge("answer", END)

    return graph.compile()


agent = make_agent()
