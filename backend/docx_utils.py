from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Tuple
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import _Cell
import re

@dataclass
class ParaRef:
    pid: str
    para: Paragraph

def _iter_paragraphs_in_cell(cell: _Cell):
    for p in cell.paragraphs:
        yield p
    for t in cell.tables:
        for row in t.rows:
            for c in row.cells:
                yield from _iter_paragraphs_in_cell(c)

def iter_all_paragraphs(doc: Document):
    # body paragraphs
    for p in doc.paragraphs:
        yield p
    # tables paragraphs
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from _iter_paragraphs_in_cell(cell)

def extract_paragraphs_with_ids(doc: Document) -> List[ParaRef]:
    refs: List[ParaRef] = []
    i = 1
    for p in iter_all_paragraphs(doc):
        # 跳过空段（但你也可以不跳）
        text = (p.text or "").strip()
        if not text:
            i += 1
            continue
        pid = f"p{i:04d}"
        refs.append(ParaRef(pid=pid, para=p))
        i += 1
    return refs

def build_llm_payload(refs: List[ParaRef]) -> str:
    # 把每段变成： [p0001] xxx
    lines = []
    for r in refs:
        t = (r.para.text or "").replace("\n", " ").strip()
        # 避免超长段落，简单清理
        t = re.sub(r"\s+", " ", t)
        lines.append(f"[{r.pid}] {t}")
    return "\n".join(lines)

def replace_paragraph_text_keep_style(paragraph: Paragraph, new_text: str):
    """
    段落级格式保持：段落样式、缩进、行距、项目符号/编号等。
    但段内 run 的细粒度格式（部分加粗）会被统一。
    """
    # 清空所有 runs
    for run in paragraph.runs:
        run.text = ""
    # 重新写入一个 run
    if paragraph.runs:
        paragraph.runs[0].text = new_text
    else:
        paragraph.add_run(new_text)

def apply_updates(refs: List[ParaRef], updates: Dict[str, str]) -> Tuple[int, int]:
    changed = 0
    total = 0
    for r in refs:
        if r.pid in updates:
            total += 1
            new_text = (updates[r.pid] or "").strip()
            if not new_text:
                continue
            old = (r.para.text or "").strip()
            if new_text != old:
                replace_paragraph_text_keep_style(r.para, new_text)
                changed += 1
    return changed, total
