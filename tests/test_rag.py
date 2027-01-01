import os
os.environ["USE_TF"] = "0"
os.environ["TRANSFORMERS_NO_TF"] = "1"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

from langchain_core.documents import Document
from src.rag import NOT_FOUND_ANSWER, answer_question, retrieve_chunks


class FakeVectorStore:
    def __init__(self, distance=0.1):
        self.distance = distance

    def similarity_search_with_score(self, question, k=4):
        return [(
            Document(page_content="Students need at least 75% attendance.", metadata={"source": "academic_policy.txt", "page": 1}),
            self.distance,
        )]


class NeverCallLLM:
    def __or__(self, other):
        raise AssertionError("LLM chain should not be invoked for below-threshold results")


def test_retrieval_converts_cosine_distance_to_similarity():
    results = retrieve_chunks(FakeVectorStore(distance=0.2), "attendance", top_k=2)
    assert len(results) == 1
    assert round(results[0]["similarity"], 2) == 0.8
    assert results[0]["source"] == "academic_policy.txt"


def test_below_threshold_returns_not_found_without_calling_llm():
    result = answer_question(
        question="What is the attendance rule?",
        vector_store=FakeVectorStore(distance=0.95),
        llm=NeverCallLLM(),
        min_similarity=0.25,
    )
    assert result["answer"] == NOT_FOUND_ANSWER
    assert result["sources"] == []


def test_empty_question_is_rejected():
    try:
        answer_question("   ", FakeVectorStore(), NeverCallLLM())
    except ValueError as exc:
        assert "enter a question" in str(exc)
    else:
        raise AssertionError("Expected ValueError for blank question")
