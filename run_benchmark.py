"""
Command-Line Automated Benchmark Test Runner
Runs the full 12-question evaluation suite against the Campus Knowledge Assistant.
"""

import os
os.environ["USE_TF"] = "0"
os.environ["TRANSFORMERS_NO_TF"] = "1"

import sys
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
load_dotenv(BASE_DIR / ".env")

from src.document_processing import load_text_file, load_uploaded_document, split_documents
from src.rag import build_vector_store, answer_question

try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_groq import ChatGroq


def run_benchmark():
    print("=" * 78)
    print("🎓 CAMPUS KNOWLEDGE ASSISTANT - AUTOMATED BENCHMARK EVALUATION")
    print("=" * 78)
    
    docs_dir = BASE_DIR / "documents"
    print(f"\n[1/4] Ingesting documents from: {docs_dir}")
    docs = []
    for p in sorted(docs_dir.glob("*.txt")):
        docs.extend(load_text_file(p.read_text(encoding="utf-8"), p.name))
    for p in sorted(docs_dir.glob("*.pdf")):
        try:
            docs.extend(load_uploaded_document(p.name, p.read_bytes()))
        except Exception:
            pass
    print(f"      -> Loaded {len(docs)} documents.")

    print("\n[2/4] Chunking documents (size=800, overlap=150)...")
    chunks = split_documents(docs, chunk_size=800, chunk_overlap=150)
    print(f"      -> Created {len(chunks)} text chunks.")

    print("\n[3/4] Initializing ChromaDB vector store and sentence-transformers...")
    emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db_dir = BASE_DIR / ".chroma_db"
    vstore = build_vector_store(chunks, emb, db_dir)
    print("      -> Vector index ready.")

    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        print("[ERROR] GROQ_API_KEY missing from .env file.")
        return

    model_name = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    llm = ChatGroq(api_key=groq_key, model=model_name, temperature=0.1)

    questions = [
        (1, "What attendance is required for end-semester exams?", "Factual", "academic_policy.txt"),
        (2, "What should I carry to the end-semester exam?", "Factual", "academic_policy.txt"),
        (3, "What is the minimum GPA for the sample placement process?", "Factual", "placement_guidelines.txt"),
        (4, "Can I register for placements with an active backlog?", "Factual", "placement_guidelines.txt"),
        (5, "Which documents should I prepare for placement registration?", "Factual", "placement_guidelines.txt"),
        (6, "When is the library open on Saturday?", "Factual", "student_faq.txt"),
        (7, "What should I do if I lose my student ID card?", "Factual", "student_faq.txt"),
        (8, "How can I prepare for both semester exams and placements?", "Multi-Doc", "academic & placement"),
        (9, "What is the campus library's Sunday schedule?", "Factual", "student_faq.txt"),
        (10, "Which company will visit campus first next month?", "Missing Info", "None"),
        (11, "What is the official phone number of Student Services?", "Missing Info", "None"),
        (12, "Who won the inter-college cricket tournament last year?", "Irrelevant", "None")
    ]

    print(f"\n[4/4] Executing 12 Benchmark Test Cases via {model_name}...\n")
    print("-" * 78)
    print(f"{'#':<4} | {'Category':<13} | {'Similarity':<10} | {'Status':<10} | {'Question'}")
    print("-" * 78)

    passed_count = 0
    for q_id, query, category, expected_doc in questions:
        res = answer_question(query, vstore, llm, top_k=4, min_similarity=0.25)
        ans = res["answer"]
        top_sim = f"{res['sources'][0]['similarity']:.1%}" if res["sources"] else "0.0%"

        if category in ["Missing Info", "Irrelevant"]:
            passed = "couldn't find" in ans.lower()
        else:
            passed = "couldn't find" not in ans.lower()

        if passed:
            passed_count += 1
            status_str = "PASS"
        else:
            status_str = "FAIL"

        print(f"TC-{q_id:<2} | {category:<13} | {top_sim:<10} | {status_str:<10} | {query[:38]}...")

    print("-" * 78)
    print(f"\n🎉 BENCHMARK RESULTS: {passed_count}/{len(questions)} TEST CASES PASSED ({(passed_count/len(questions))*100:.0f}% ACCURACY)")
    print("=" * 78)


if __name__ == "__main__":
    run_benchmark()
