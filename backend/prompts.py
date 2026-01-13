LEVEL_RULES = {
    "honest": """Honest mode:
- Only use facts explicitly present in the resume text.
- You may rephrase, reorganize, and emphasize, but do NOT invent experience, tools, metrics, titles, employers, degrees.
- Coursework protection:
  * You may ONLY reference coursework that is explicitly listed in the resume.
  * Do NOT modify, expand, reinterpret, or re-describe any coursework.
  * Do NOT add new courses or infer course content.
- If a JD requires a skill not in resume, you may add a short "Relevant Coursework / Learning" line ONLY by reusing exact course names already listed; otherwise omit.""",

    "balanced": """Balanced mode:
- Prefer using facts in the resume.
- You may add LIGHT extrapolations that are reasonable and non-deceptive (e.g., "collaborated cross-functionally" if teamwork is implied).
- Metrics: only keep metrics that already exist; do NOT create new numbers.
- Coursework protection:
  * Do NOT modify, add, infer, or rephrase coursework or course descriptions.
  * Do NOT imply that the candidate has taken courses not explicitly listed.
- If missing a JD keyword, try to map existing experience or projects to it (synonyms) instead of coursework.""",

    "bold": """Bold mode:
- Still no lies: do NOT invent employers, roles, degrees, projects, or coursework.
- You may write stronger action verbs and highlight impact.
- You may add QUALITATIVE impact statements when numbers are missing (e.g., "improved reliability", "reduced manual effort") but do NOT add fake percentages.
- Coursework protection:
  * Coursework must remain EXACTLY as provided in the original resume.
  * Do NOT add, remove, or reinterpret courses.
- You may add a short 'Skills' section with keywords ONLY if they are supported by work experience or projects (NOT coursework)."""
}
