# 5–7 minute project demonstration script

## 0:00–0:45 — Problem and objective
Explain that students search across academic rules, placement notices and FAQs. The assistant retrieves evidence from uploaded files instead of answering from general model knowledge.

## 0:45–1:30 — Show the architecture
Open `architecture.png`. Explain ingestion (extract → chunk → embed → store) and question answering (retrieve → similarity gate → LLM → answer + source).

## 1:30–2:30 — Build the knowledge base
Run `streamlit run app.py`. Keep the three sample campus documents selected. Explain that the sample data is fictional. Click **Build / Replace knowledge base** and point out the indexed chunk count.

## 2:30–4:30 — Ask questions
Ask: “What attendance is required for end-semester exams?” Expand its source and show `academic_policy.txt`.

Ask: “What is the minimum GPA for the sample placement process?” Show `placement_guidelines.txt`.

Ask: “How can I prepare for both semester exams and placements?” Explain that multiple documents may support one answer.

## 4:30–5:30 — Test grounding
Ask: “Which company will visit campus first next month?” or “What is the official phone number of Student Services?” The application should return the explicit not-found response when retrieved similarity is below the configured threshold.

## 5:30–6:30 — Explain implementation and limitations
Show `src/document_processing.py`, `src/rag.py` and `tests/test_questions.md`. Mention that scanned PDFs need OCR, the similarity threshold is a heuristic and important answers must be verified against official documents.
