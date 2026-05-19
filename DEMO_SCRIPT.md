# GradeOps — Demo Video Script

A 3–4 minute walkthrough that hits every meaningful path of the pipeline using only the bundled sample data. No editing tricks needed.

---

## Pre-recording checklist (do this 30 seconds before you hit record)

```bash
cd "/Users/zeeshan/Desktop/Code/CC Project/GradeOPS"

# 1) Make sure nothing is already on port 8501 from earlier testing
lsof -ti:8501 | xargs kill -9 2>/dev/null

# 2) Confirm the key is in .env
cat .env

# 3) Confirm the demo files exist
ls gradeops/rubrics/sample_rubric.json gradeops/samples/sample_students.csv gradeops/samples/sample_students.json
```

If anything above fails, fix it before recording. The Gemini free tier has per-minute limits — don't burn calls with practice runs in the same minute as your real take.

---

## Demo files (what each one is and why it's interesting)

All four bundles are already in the repo. The Streamlit UI has **Use sample** buttons that load each one with a single click — you don't need to drag files in unless you want to show the upload UX.

| File | What's in it | Why it matters on camera |
| --- | --- | --- |
| `gradeops/rubrics/sample_rubric.json` | A CS201 Data Structures midsem rubric: 3 questions, 8 criteria, deductions, alternatives, grader notes. Total 23 marks. | Shows the rubric structure your pipeline accepts. The UI metrics (`23 marks • 3 questions • 8 criteria`) come from this. |
| `gradeops/samples/sample_students.csv` | 3 students × 3 answers in a flat spreadsheet shape (`student_id, question_id, text, ocr_confidence`). | Easiest format to talk through on screen — looks like a spreadsheet anyone could produce. |
| `gradeops/samples/sample_students.json` | Same 3 students × 3 answers in the nested JSON shape `grade_exam` consumes directly. | Show this as the "production integration" format that Module 1 (OCR) hands you. |
| `gradeops/samples/pdfs/STU###_Q#.pdf` | 9 single-page PDFs (one per student × question), rendered from the JSON sample so the bytes are real PDF images Gemini Vision actually OCRs. | The end-to-end "scanned exam → grade" story without needing real scans. **This is the killer scene** for an external audience. |

**Why the three students give a great demo:**
- **STU001 (strong):** scores 23/23. Pipeline takes the happy path — **1 Gemini call per question, no verification, no flags.** Shows the cheap path.
- **STU002 (partial):** scores ~9/23. The first-call grade looks suspicious, so the LangGraph **`verify` node fires a second call** on each question — you'll see `VERIFIED_CORRECTED` and `MATH_CORRECTED` badges. This is the moneyshot for "why LangGraph."
- **STU003 (unreadable):** Q1 has OCR confidence `0.35` (below the 0.6 floor) and Q2 is blank. The graph routes these straight to `flag_unreadable` — **zero Gemini calls** for those two answers, only `UNREADABLE` / `LOW_OCR_CONFIDENCE` flags. Q3 has a clean `"O(V + E)"` answer that still gets graded normally. Shows the cost-control / safety path.

---

## Suggested narration + on-screen actions (~3 min, ~4 with B-roll)

### Scene 1 — Intro (0:00 – 0:25)

**On screen:** a terminal at the project root, plus the rubric JSON open in the IDE.

**Say (loose):**
> GradeOps is an LLM-driven exam grader. You feed it a structured rubric and OCR'd student answers, and it returns scored grades with per-criterion justifications. It's built on LangGraph with a conditional verification step, so most answers cost one Gemini call and only suspicious ones cost a second.

Show the rubric briefly — point out `criteria`, `deductions`, `alternatives`.

---

### Scene 2 — Launch the app (0:25 – 0:45)

**Type on screen:**
```bash
.venv/bin/streamlit run app.py
```

**Say:**
> One command launches the web UI. The API key is read from a local `.env`, so there's nothing to configure at runtime.

When the browser opens at `http://localhost:8501`, pan to the page header and sidebar.

---

### Scene 3 — Load the rubric (0:45 – 1:05)

**Click:** the **Use sample rubric** button (right of the rubric uploader).

**Say:**
> First we upload the rubric — I'll use the bundled CS201 example. The validator runs immediately and surfaces totals, criteria counts, and any warnings.

Point out the four metric cards: **Total marks 23 • Questions 3 • Criteria 8 • Warnings 0**. Optionally expand the "Rubric details" panel for half a second.

---

### Scene 4 — Load the student answers (1:05 – 1:30)

Make sure the **CSV** tab is selected.

**Click:** **Use sample answers**.

**Say:**
> Next, student answers. The pipeline expects already-OCR'd text — the output of the upstream OCR module. You can upload CSV or JSON; I'll use CSV because that's what a TA's spreadsheet looks like.

Expand the **Preview parsed answers** panel and show the table — 9 rows, varying OCR confidence.

**OPTIONAL — Scene 4b — PDF upload (insert 30–45 sec here if the audience cares about end-to-end):**

> Or if your inputs are actual exam scans — phone photos, scanner output, whatever — you don't need any external OCR step. I'll switch to **PDFs (scanned)** and use the bundled sample set.

Click the **PDFs (scanned)** radio. Click **Use sample PDFs**. The filename table appears with 9 rows tagged `✅ ready`.

> Each filename follows `student_Q.pdf`, so the app already knows where each scan belongs in the rubric.

Click **🔍 Extract text from 9 PDFs**. Progress bar fills as Gemini Vision OCRs each page. When the extracted-text table appears, point to one row.

> Gemini Vision read every page, and the extracted text is what the grader will see. From here it's the same flow — Run grading.

(Drop back into Scene 5.)

---

### Scene 5 — Grade (1:30 – 2:20)

**Click:** **🚀 Run grading**.

**Say:**
> When I hit grade, the LangGraph pipeline fans out across all nine student-question pairs. Watch the progress bar — each task does a check_ocr, a grade call, a pure-logic validate, optionally a verify call, and a finalize.

The progress bar fills `1/9 → 9/9` over ~30–60 seconds. While it runs:
> Three students, three questions each. STU001 is strong; STU002 is partial — that one will trigger the verifier; STU003 has unreadable answers that should skip the LLM entirely.

---

### Scene 6 — Results, with the punchline (2:20 – 3:15)

After grading finishes, the metrics at the top of the Results section show:
- **Students graded:** 3
- **Total score:** ~35 / 69
- **Verified by 2nd call:** ~3 (STU002's three questions)
- **Need TA review:** depends — usually 1 for STU003

**Expand STU001:**
> Strong student, 23/23. No flags. One Gemini call per question.

**Expand STU002:**
> Partial student. Notice the blue badges — `VERIFIED_CORRECTED`, `MATH_CORRECTED`. The first LLM call's grade tripped a suspicion check, the second call reviewed it, and corrections were folded in. Each justification quotes the student's answer.

Read one or two of the criterion justifications out loud — they'll cite the student's actual words.

**Expand STU003:**
> This is the safety path. Q1 had low OCR confidence — 0.35 — so the graph routed straight to `flag_unreadable`. Q2 was blank, same thing. We never spent an LLM call on either. Q3 had legible text and got graded normally — 3 out of 3.

---

### Scene 7 — Export & wrap (3:15 – 3:45)

**Click:** **📥 Download JSON** and (optional) **📥 Download CSV**.

**Say:**
> The graded results download as JSON for downstream systems — that's what Module 4, the TA review dashboard, would consume — or as a flattened CSV with one row per criterion, ready to drop into a gradebook.

Open one of the downloaded files in the IDE for a 2-second cutaway.

---

### Optional B-roll — CLI runner (15 sec)

If you want a second-take cutaway to show the same pipeline isn't tied to the UI:

```bash
.venv/bin/python -m gradeops.run_demo
```

Or the JSON form:

```bash
.venv/bin/python -m gradeops.run_demo --json | jq '.[0]'
```

Both run the same `grade_exam` function the Streamlit app does.

---

## After recording — kill the server

```bash
lsof -ti:8501 | xargs kill -9 2>/dev/null
```

## Quotas / things that could go wrong on camera

- **429 RESOURCE_EXHAUSTED** — you've hit the per-minute free-tier quota. Wait 60 seconds and re-run, or set the sidebar concurrency to 1. The default model `gemini-2.5-flash-lite` is the most permissive; don't switch to `gemini-2.5-pro` for the demo unless you've confirmed quota.
- **First launch is slow.** macOS scans the freshly-installed binaries on first import — if `streamlit run` takes 30+ seconds to print "You can now view…", that's normal. Re-runs are fast.
- **`gemini-1.5-flash` is deprecated** for new keys — don't type it in the sidebar.
- **All flag badges** are color-coded in the UI: 🟩 verified-approved, 🟦 verified-corrected, 🟧 needs-review, 🟥 unreadable / API error.

