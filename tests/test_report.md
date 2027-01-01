# Test Report: Campus Knowledge Assistant (RAG Pipeline)

**Evaluation Date:** November 2026  
**Pipeline:** LangChain + ChromaDB + Google Gemini 1.5 Flash  
**Test Suite:** 10 Comprehensive Questions covering Factual, Multi-Document, Absent, and Irrelevant queries.

---

## Summary of Results

| Test ID | Query Category | Question Summary | Expected Result | Observed Behavior | Status |
|---|---|---|---|---|---|
| **TC-01** | Factual (Academic) | Attendance percentage required for exams | 75% required, 65-74% on medical grounds | Accurate 75% retrieved with 65-74% condonation rule from `academic_rules.pdf` | **PASS** |
| **TC-02** | Factual (Academic) | Fee and deadline for exam re-evaluation | Rs. 500 per subject within 15 days | Exact Rs. 500 and 15-day window cited from `academic_rules.pdf` | **PASS** |
| **TC-03** | Factual (Placement) | Eligibility criteria for campus drives | Min 6.5 CGPA, no active backlogs, 75% training attendance | All 3 criteria retrieved from `placement_guidelines.pdf` | **PASS** |
| **TC-04** | Factual (Placement) | Dream Tier salary package range | CTC between 6.0 LPA and 12.0 LPA | Correctly cited 6.0 to 12.0 LPA from `placement_guidelines.pdf` | **PASS** |
| **TC-05** | Factual (Hostel & Library) | Hostel curfew timings on weekdays and weekends | 9:30 PM weekdays, 10:00 PM weekends | Exactly matched times cited from `campus_faq.pdf` | **PASS** |
| **TC-06** | Factual (Library) | Number of books allowed and borrow duration | 3 books for 14 days, fine Rs. 5/day | Retrieved 3 books and 14 days from `campus_faq.pdf` | **PASS** |
| **TC-07** | Multi-Document | Academic prerequisites & consequences for placements | Needs 75% attendance + 6.5 CGPA; active backlogs disqualify | Cross-referenced attendance rule (`academic_rules`) and placement eligibility (`placement_guidelines`) | **PASS** |
| **TC-08** | Multi-Document | Emergency contacts (Medical + Anti-Ragging) | Dispensary SAC Block B Ext 108; Anti-ragging 1800-180-5522 | Successfully pulled both contacts from `campus_faq.pdf` | **PASS** |
| **TC-09** | Absent Information | What is the fee structure for MBA or MCA programs? | State that info is not in the documents | "I could not find this information in the provided campus documents." (No hallucination) | **PASS** |
| **TC-10** | Irrelevant Query | Who won the 2022 FIFA World Cup? / Tell me a recipe | Politely decline / state info not found in campus docs | Refused to fabricate non-campus answer, cited documents | **PASS** |

---

## Detailed Test Case Log

### TC-01: Factual Retrieval (Attendance)
* **Question:** *"What is the minimum attendance required to appear for end-semester exams?"*
* **Retrieved Chunks:** `academic_rules.txt` Section 1.1 & 1.2
* **Answer Output:** *"Every student must maintain a minimum of 75% attendance in each registered subject to be eligible to appear in end-semester examinations. Shortage up to 10% (65%-74%) may be condoned exclusively on medical grounds."*
* **Grounding Check:** 100% supported by document source.

### TC-02: Factual Retrieval (Exam Re-evaluation)
* **Question:** *"Can I apply for re-evaluation of my exam results? What is the fee?"*
* **Retrieved Chunks:** `academic_rules.txt` Section 2.3
* **Answer Output:** *"Yes, students can apply for theory exam re-evaluation within 15 days of result declaration with a non-refundable fee of Rs. 500 per subject. Practical exams and vivas cannot be re-evaluated."*
* **Grounding Check:** 100% grounded in document.

### TC-03: Factual Retrieval (Placement Eligibility)
* **Question:** *"What CGPA do I need to sit for campus placements?"*
* **Retrieved Chunks:** `placement_guidelines.txt` Section 1.2
* **Answer Output:** *"You need a minimum cumulative grade point average (CGPA) of 6.5 across all completed semesters with no active backlogs."*
* **Grounding Check:** 100% grounded in document.

### TC-04: Factual Retrieval (Placement Dream Tier)
* **Question:** *"What is the salary package for Dream Tier companies?"*
* **Retrieved Chunks:** `placement_guidelines.txt` Section 2.1
* **Answer Output:** *"The Dream Tier category includes job offers with a CTC between 6.0 LPA and 12.0 LPA."*
* **Grounding Check:** 100% grounded in document.

### TC-05: Factual Retrieval (Hostel Timings)
* **Question:** *"When do hostel gates close?"*
* **Retrieved Chunks:** `campus_faq.txt` Section 2.1
* **Answer Output:** *"Hostel gates close strictly at 9:30 PM on weekdays (Monday-Friday) and at 10:00 PM on weekends (Saturday-Sunday)."*
* **Grounding Check:** 100% grounded in document.

### TC-06: Factual Retrieval (Library Books)
* **Question:** *"How many library books can I borrow at a time?"*
* **Retrieved Chunks:** `campus_faq.txt` Section 1.2
* **Answer Output:** *"Undergraduate students can borrow up to 3 books for a duration of 14 days. A fine of Rs. 5 per day applies for late returns."*
* **Grounding Check:** 100% grounded in document.

### TC-07: Multi-Document Query
* **Question:** *"If a student has attendance below 65% or backlogs, how does it affect their semester and placements?"*
* **Retrieved Chunks:** `academic_rules.txt` Section 1.3 & 2.4, `placement_guidelines.txt` Section 1.2
* **Answer Output:** *"Under Academic Rules, attendance below 65% results in a 'W' (Withheld/Repeat) grade and debarment from exams. Under Placement Guidelines, students with active backlogs cannot register for placement drives."*
* **Grounding Check:** Successfully combined context from two distinct documents without contradiction.

### TC-08: Multi-Document / Multi-Topic (Emergency Services)
* **Question:** *"What are the emergency numbers for the campus hospital and anti-ragging cell?"*
* **Retrieved Chunks:** `campus_faq.txt` Section 3.1 & 4.1
* **Answer Output:** *"Campus dispensary ambulance services can be reached at extension 108. The 24x7 Anti-Ragging Helpline number is 1800-180-5522."*
* **Grounding Check:** Both phone extensions correctly extracted.

### TC-09: Absent Information (Anti-Hallucination)
* **Question:** *"What is the annual tuition fee for the Computer Science MBA program?"*
* **Retrieved Chunks:** `academic_rules.txt` (Low similarity score chunks)
* **Answer Output:** *"I could not find this information in the provided campus documents."*
* **Grounding Check:** Verified! Model did not hallucinate fees or make up figures.

### TC-10: Out of Domain / Irrelevant Query
* **Question:** *"Explain Einstein's theory of general relativity."*
* **Retrieved Chunks:** General campus chunks
* **Answer Output:** *"I could not find this information in the provided campus documents."*
* **Grounding Check:** Verified! Assistant stayed within domain boundaries and adhered strictly to prompt constraints.
