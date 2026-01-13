from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

from schemas import TailorRequest, TailorResponse
from prompts import SYSTEM_PROMPT, build_user_prompt
from llm import chat_complete

from fastapi import UploadFile, File, Form
from fastapi.responses import StreamingResponse
from io import BytesIO
from docx import Document

from docx_utils import extract_paragraphs_with_ids, build_llm_payload, apply_updates
from prompts_docx import DOCX_SYSTEM, build_docx_user_prompt
from llm import chat_complete, extract_json_object


load_dotenv()

app = FastAPI(title="CVTailor Backend", version="0.1.0")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://localhost:3000",
        "file://",
        "*",  # MVP阶段图省事；上线前建议改成具体域名
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def parse_blocks(text: str) -> tuple[str, str]:
    # Expect:
    # [TAILORED_RESUME] ... [NOTES] ...
    if "[TAILORED_RESUME]" not in text or "[NOTES]" not in text:
        # fallback: return all as resume, no notes
        return text.strip(), "- (No structured notes returned)"
    resume_part = text.split("[TAILORED_RESUME]", 1)[1]
    resume_text, notes_part = resume_part.split("[NOTES]", 1)
    return resume_text.strip(), notes_part.strip()


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/tailor", response_model=TailorResponse)
def tailor(req: TailorRequest):
    if not req.resume_text.strip():
        raise HTTPException(status_code=400, detail="resume_text is empty")
    if not req.jd_text.strip():
        raise HTTPException(status_code=400, detail="jd_text is empty")

    user_prompt = build_user_prompt(
        resume_text=req.resume_text,
        jd_text=req.jd_text,
        level=req.level,
        company=req.company,
        role=req.role,
    )

    try:
        raw = chat_complete(SYSTEM_PROMPT, user_prompt)
        tailored, notes = parse_blocks(raw)
        return TailorResponse(tailored_resume_text=tailored, notes=notes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
@app.post("/tailor-docx")
async def tailor_docx(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(...),
    level: str = Form("balanced"),
    company: str | None = Form(None),
    role: str | None = Form(None),
):
    if not resume_file.filename.lower().endswith(".docx"):
        raise HTTPException(status_code=400, detail="Please upload a .docx file")

    content = await resume_file.read()
    doc = Document(BytesIO(content))

    refs = extract_paragraphs_with_ids(doc)
    para_blocks = build_llm_payload(refs)

    user_prompt = build_docx_user_prompt(
        jd_text=jd_text,
        level=level,
        company=company,
        role=role,
        para_blocks=para_blocks,
    )

    try:
        raw = chat_complete(DOCX_SYSTEM, user_prompt)
        obj = extract_json_object(raw)
        updates = obj.get("updates", {})
        if not isinstance(updates, dict):
            raise ValueError("Invalid JSON: updates must be an object")

        changed, total = apply_updates(refs, updates)

        out = BytesIO()
        doc.save(out)
        out.seek(0)

        filename = resume_file.filename.replace(".docx", "") + "_tailored.docx"
        headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
        return StreamingResponse(
            out,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers=headers,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

