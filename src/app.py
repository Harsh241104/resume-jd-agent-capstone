import json
import hashlib
from pathlib import Path

import streamlit as st

from src.agent.graph import build_graph
from src.config import SETTINGS
from src.models import GapResult
from src.tracing import client, make_langfuse_handler


SUPPORTED_UPLOAD_TYPES = ["txt", "md", "pdf", "docx"]


def read_uploaded_text(uploaded_file) -> str:
    if uploaded_file is None:
        return ""

    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix in (".txt", ".md"):
        return uploaded_file.getvalue().decode("utf-8", errors="replace")

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(uploaded_file)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except ImportError:
            raise RuntimeError("PDF support requires the 'pypdf' package.")

    if suffix == ".docx":
        try:
            from docx import Document

            document = Document(uploaded_file)
            paragraphs = [paragraph.text for paragraph in document.paragraphs]
            for table in document.tables:
                for row in table.rows:
                    paragraphs.append(" ".join(cell.text for cell in row.cells))
            return "\n".join(paragraphs)
        except ImportError:
            raise RuntimeError("DOCX support requires the 'python-docx' package.")

    raise RuntimeError(f"Unsupported file type: {suffix}")


def save_output(result: dict) -> str:
    SETTINGS.output_dir.mkdir(parents=True, exist_ok=True)
    path = SETTINGS.output_dir / "prep_sheet.json"
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return str(path)


def main():
    st.set_page_config(page_title="Resume vs JD Interview Prep", layout="wide")
    st.title("Resume vs JD Skill Gap & Interview Prep")

    trace = False
    if SETTINGS.langfuse_public_key and SETTINGS.langfuse_secret_key:
        trace = st.checkbox("Send inputs and model outputs to Langfuse", value=False)

    col1, col2 = st.columns(2)
    with col1:
        resume_upload = st.file_uploader(
            "Upload resume",
            type=SUPPORTED_UPLOAD_TYPES,
            key="resume_upload",
        )
        try:
            resume_upload_text = read_uploaded_text(resume_upload)
        except Exception as exc:
            st.error(str(exc))
            resume_upload_text = ""
        if resume_upload is not None:
            upload_id = hashlib.sha256(resume_upload.getvalue()).hexdigest()
            if st.session_state.get("resume_upload_id") != upload_id:
                st.session_state.resume_upload_id = upload_id
                st.session_state.resume_text = resume_upload_text
        resume_text = st.text_area("Resume text", height=280, key="resume_text")
    with col2:
        jd_upload = st.file_uploader(
            "Upload job description",
            type=SUPPORTED_UPLOAD_TYPES,
            key="jd_upload",
        )
        try:
            jd_upload_text = read_uploaded_text(jd_upload)
        except Exception as exc:
            st.error(str(exc))
            jd_upload_text = ""
        if jd_upload is not None:
            upload_id = hashlib.sha256(jd_upload.getvalue()).hexdigest()
            if st.session_state.get("jd_upload_id") != upload_id:
                st.session_state.jd_upload_id = upload_id
                st.session_state.jd_text = jd_upload_text
        jd_text = st.text_area("Job description text", height=280, key="jd_text")

    if st.button("Analyze", type="primary"):
        if not resume_text.strip() or not jd_text.strip():
            st.error("Upload or paste both a resume and a job description.")
            return

        graph = build_graph()
        callbacks = []
        handler = None
        if trace:
            try:
                if not client().auth_check():
                    raise PermissionError("Check Langfuse credentials")
                handler = make_langfuse_handler()
            except Exception as exc:
                st.warning(f"Tracing unavailable ({type(exc).__name__}). Continuing locally.")
        if handler:
            callbacks.append(handler)

        try:
            with st.spinner("Running extract -> score -> question pipeline..."):
                result = graph.invoke(
                    {"resume_text": resume_text, "jd_text": jd_text},
                    config={
                        "recursion_limit": SETTINGS.recursion_limit,
                        "callbacks": callbacks,
                        "metadata": {
                            "langfuse_session_id": SETTINGS.langfuse_session_id,
                            "tags": ["agent-track", "resume-vs-jd"],
                        },
                    },
                )
        except Exception as exc:
            st.error(
                "Analysis failed. Ollama may have stopped or the model connection was closed. "
                "Restart Ollama, then try again."
            )
            with st.expander("Technical error"):
                st.code(f"{type(exc).__name__}: {exc}")
            return

        if handler and handler.last_trace_id:
            st.caption(f"Langfuse trace ID: {handler.last_trace_id}")
        result = GapResult.model_validate(result).model_dump()
        save_output(result)
        st.session_state["latest_analysis"] = (resume_text, jd_text, result)
    else:
        latest = st.session_state.get("latest_analysis")
        if not latest or latest[:2] != (resume_text, jd_text):
            return
        result = latest[2]

    st.metric("Skill overlap", f"{result['overlap_score']:.0%}")
    c1, c2 = st.columns(2)
    c1.subheader("Covered skills")
    c1.write(result["covered_skills"] or ["None"])
    c2.subheader("Missing skills")
    c2.write(result["missing_skills"] or ["None"])
    st.subheader("Interview questions")
    for index, question in enumerate(result["questions"], start=1):
        st.write(f"{index}. {question}")
    st.success("Prep sheet saved to output/prep_sheet.json")
    st.download_button("Download report", json.dumps(result, indent=2),
                       "prep_sheet.json", "application/json")


if __name__ == "__main__":
    main()
