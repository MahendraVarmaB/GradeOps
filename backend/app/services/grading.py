"""Service layer that calls the gradeops grading pipeline.

This module isolates the heavy imports (langgraph, langchain, pymupdf) so we
can swap engines later without touching the API layer.
"""
from __future__ import annotations

import logging
from pathlib import Path

from app.models.exam import Exam, ExamPdf

log = logging.getLogger(__name__)


async def run_grading_pipeline(
    exam: Exam, pdfs: list[ExamPdf], *, ocr_dpi: int = 200, max_concurrency: int = 2
) -> tuple[list[dict], dict]:
    """Run OCR → LangGraph grading on every PDF tied to an exam.

    Returns:
        (student_grade_payloads, run_stats):
            student_grade_payloads — list of StudentExamGrade.model_dump() dicts
            run_stats — {"n_students": int, "n_pdfs": int}
    """
    # Imports are deferred so the FastAPI app starts even if these are missing.
    from gradeops.rubric_engine import grade_exam
    from gradeops.rubric_engine import grading_agent as _ga
    from gradeops.rubric_engine.pdf_ocr import extract_from_pdfs, group_by_student
    from gradeops.rubric_engine.schema import ExamRubric

    rubric = ExamRubric.model_validate(exam.rubric_json)

    pending: list[tuple[str, bytes]] = []
    for p in pdfs:
        try:
            pending.append((p.filename, Path(p.file_path).read_bytes()))
        except OSError as exc:
            log.warning("could not read pdf %s: %s", p.file_path, exc)

    if not pending:
        return [], {"n_students": 0, "n_pdfs": 0}

    extractions = await extract_from_pdfs(
        pending,
        llm=_ga.llm,
        engine="gemini",
        dpi=ocr_dpi,
        max_concurrency=max_concurrency,
    )

    student_answers = group_by_student([e for e in extractions if "error" not in e])
    if not student_answers:
        return [], {"n_students": 0, "n_pdfs": len(pending)}

    student_grades = await grade_exam(
        rubric,
        student_answers,
        max_concurrency=max_concurrency,
    )

    payloads = [g.model_dump(mode="json") for g in student_grades]
    return payloads, {"n_students": len(student_grades), "n_pdfs": len(pending)}
