import json

DOCX_SYSTEM = """You are a resume tailoring engine.
You will receive resume content split into paragraph blocks with IDs like [p0001].
Your job: rewrite ONLY the paragraph texts to better match the JD, while obeying the level rules.
You must NOT reorder paragraph IDs, and you must NOT add new IDs.
Return strictly valid JSON with a single object: {"updates": { "p0001": "new text", ... } }.
Only include IDs that should be changed. If no change needed, return {"updates": {}}.
No markdown. No extra keys. No commentary.
"""

LEVEL_RULES = {
    "honest": """Honest mode:
- Only use facts explicitly present in the resume.
- Do NOT invent experience, tools, metrics, titles, employers, degrees.""",
    "balanced": """Balanced mode:
- Use facts in resume.
- You may rephrase and map to JD keywords using synonyms.
- Do NOT fabricate metrics or new tools not present.""",
    "bold": """Bold mode:
- No lies: do NOT invent employers/roles/degrees/projects.
- You may strengthen wording and add qualitative impact WITHOUT fake numbers."""
}

def build_docx_user_prompt(jd_text: str, level: str, company: str | None, role: str | None, para_blocks: str) -> str:
    meta = []
    if company:
        meta.append(f"Company: {company}")
    if role:
        meta.append(f"Target role: {role}")
    meta = "\n".join(meta)

    return f"""{meta}

Level rules:
{LEVEL_RULES[level]}

Job Description:
\"\"\"{jd_text}\"\"\"

Resume paragraphs (DO NOT change IDs, rewrite only text after each ID):
{para_blocks}

Output requirements:
- Return JSON only: {{"updates": {{...}}}}
- Only include changed IDs.
- Keep each paragraph roughly similar length; do not expand wildly.
"""
