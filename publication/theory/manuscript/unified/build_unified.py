"""Build publication-ready DOCX and typeset PDF from manuscript_unified.md."""
from __future__ import annotations
import html
import re
from pathlib import Path
from PIL import Image
import pymupdf
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
FIG_DIR = HERE.parents[1] / "figures"
MD_PATH = HERE / "manuscript_unified.md"
OUT_DOCX = HERE / "The Ecology of Cumulative Technological Knowledge — Unified.docx"
OUT_PDF = HERE / "The Ecology of Cumulative Technological Knowledge — Unified.pdf"


def clean_math_unicode(text: str) -> str:
    """Convert light inline/display LaTeX notation into clean Unicode for DOCX/HTML rendering."""
    repl = [
        (r"\\qquad\s*\\text\{\(([^}]+)\)\}", r"    (\1)"),
        (r"\\text\{([^}]+)\}", r"\1"),
        (r"\\mathbf\{1\}", "1"),
        (r"\\mathbb\{E\}", "E"),
        (r"\\Pr", "Pr"),
        (r"\\log_2", "log₂"),
        (r"\\min_\{([^}]+)\}", r"min_{\1}"),
        (r"\\max_\{([^}]+)\}", r"max_{\1}"),
        (r"\\min\b", "min"),
        (r"\\max\b", "max"),
        (r"\\sum_\{([^}]+)\}\^\{([^}]+)\}", r"Σ_{\1}^{\2}"),
        (r"\\prod_\{([^}]+)\}\^\{([^}]+)\}", r"Π_{\1}^{\2}"),
        (r"\\prod_b", "Π_b"),
        (r"\\frac\{([^}]+)\}\{([^}]+)\}", r"(\1) / (\2)"),
        (r"\\left\\lfloor\s*", "⌊"),
        (r"\s*\\right\\rfloor", "⌋"),
        (r"\\lfloor\s*", "⌊"),
        (r"\s*\\rfloor", "⌋"),
        (r"\\left\[", "["),
        (r"\\right\]", "]"),
        (r"\\left\(", "("),
        (r"\\right\)", ")"),
        (r"\\big\[", "["),
        (r"\\big\]", "]"),
        (r"\\langle\s*q\s*\\rangle", "⟨q⟩"),
        (r"\\le\b", "≤"),
        (r"\\ge\b", "≥"),
        (r"\\gg\b", "≫"),
        (r"\\approx\b", "≈"),
        (r"\\propto\b", "∝"),
        (r"\\in\b", "∈"),
        (r"\\setminus\b", "∖"),
        (r"\\exists\b", "∃"),
        (r"\\mid\b", "|"),
        (r"\\cdot\b", "·"),
        (r"\\times\b", "×"),
        (r"\\to\b", "→"),
        (r"\\tau", "τ"),
        (r"\\delta", "δ"),
        (r"\\gamma", "γ"),
        (r"\\alpha", "α"),
        (r"\\beta", "β"),
        (r"\\sigma", "σ"),
        (r"\\varphi", "φ"),
        (r"\\psi", "ψ"),
        (r"\\kappa", "κ"),
        (r"\\pi", "π"),
        (r"\\mu", "μ"),
        (r"\\theta", "θ"),
        (r"\\rho", "ρ"),
        (r"\\eta", "η"),
        (r"\\xi", "ξ"),
        (r"\\Delta", "Δ"),
        (r"\\Gamma", "Γ"),
        (r"\\Lambda", "Λ"),
        (r"\\Omega", "Ω"),
        (r"\\!", ""),
        (r"\\,", " "),
    ]
    out = text
    for pat, sub in repl:
        out = re.sub(pat, sub, out)
    # Remove remaining $ delimiters
    out = out.replace("$$", "").replace("$", "")
    # Clean simple ^{...} and _{...}
    out = re.sub(r"\^\{([^}]+)\}", r"^\1", out)
    out = re.sub(r"_\{([^}]+)\}", r"_\1", out)
    out = out.replace("b^*", "b*")
    return out


def parse_blocks(md_text: str):
    lines = md_text.splitlines()
    blocks = []
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i].rstrip()
        if not ln.strip() or ln.strip() == "---":
            i += 1
            continue
        if ln.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            blocks.append(("code", "\n".join(code_lines)))
            continue
        if ln.startswith("[FIG:"):
            inner = ln[5:-1]
            fp, caption, note = inner.split("|", 2)
            blocks.append(("fig", (fp.strip(), caption.strip(), note.strip())))
            i += 1
            continue
        if ln.startswith("$$") and ln.endswith("$$") and len(ln) > 4:
            blocks.append(("eq", clean_math_unicode(ln)))
            i += 1
            continue
        if ln.startswith("|") and i + 1 < n and lines[i + 1].strip().startswith("|---"):
            tbl_lines = [ln]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = [[c.strip() for c in r.strip("|").split("|")] for r in tbl_lines]
            blocks.append(("table", rows))
            continue
        if ln.startswith("# "):
            blocks.append(("h1", ln[2:].strip()))
            i += 1
            continue
        if ln.startswith("## "):
            blocks.append(("h2", ln[3:].strip()))
            i += 1
            continue
        if ln.startswith("### "):
            blocks.append(("h3", ln[4:].strip()))
            i += 1
            continue
        if re.match(r"^(\s*[-*] |\s*\d+\. )", ln):
            items = []
            while i < n and re.match(r"^(\s*[-*] |\s*\d+\. )", lines[i]):
                item = re.sub(r"^(\s*[-*] |\s*\d+\. )", "", lines[i]).strip()
                items.append(item)
                i += 1
            blocks.append(("list", items))
            continue
        # Normal paragraph
        para_lines = [ln]
        i += 1
        while i < n and lines[i].strip() and not lines[i].startswith(("#", "|", "```", "[FIG:", "$$", "---")) and not re.match(r"^(\s*[-*] |\s*\d+\. )", lines[i]):
            para_lines.append(lines[i].strip())
            i += 1
        blocks.append(("p", " ".join(para_lines)))
    return blocks


def add_formatted_runs(p, text: str):
    """Parse **bold**, *italic*, and `code` spans into python-docx runs."""
    text = clean_math_unicode(text)
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            r.bold = True
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            r.italic = True
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Courier New"
            r.font.size = Pt(9.5)
        else:
            p.add_run(tok)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def build_docx(blocks):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = sec.bottom_margin = Inches(0.85)
    sec.left_margin = sec.right_margin = Inches(0.85)

    normal = doc.styles["Normal"]
    normal.font.name = "Georgia"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    normal.paragraph_format.line_spacing = 1.18
    normal.paragraph_format.space_after = Pt(5.5)

    in_refs = False
    first_h1 = True

    for kind, val in blocks:
        if kind == "h1":
            if first_h1:
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(4)
                r = p.add_run(val)
                r.bold = True
                r.font.size = Pt(20)
                r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
                first_h1 = False
            else:
                p = doc.add_paragraph()
                p.paragraph_format.page_break_before = True
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(6)
                r = p.add_run(val)
                r.bold = True
                r.font.size = Pt(17)
                r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
                in_refs = False
        elif kind == "h2":
            in_refs = (val.strip() == "References")
            p = doc.add_paragraph()
            if in_refs:
                p.paragraph_format.page_break_before = True
            p.paragraph_format.space_before = Pt(11)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(val)
            r.bold = True
            r.font.size = Pt(13)
            r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        elif kind == "h3":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(val)
            r.bold = True
            r.font.size = Pt(11)
            r.font.color.rgb = RGBColor(0x1F, 0x7A, 0x8C)
        elif kind == "p":
            p = doc.add_paragraph()
            if in_refs:
                p.paragraph_format.left_indent = Inches(0.35)
                p.paragraph_format.first_line_indent = Inches(-0.35)
                p.paragraph_format.space_after = Pt(4)
                p.style.font.size = Pt(9.5)
            add_formatted_runs(p, val)
        elif kind == "list":
            for item in val:
                p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.space_after = Pt(3.5)
                add_formatted_runs(p, item)
        elif kind == "eq":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(val)
            r.font.name = "Cambria Math"
            r.font.size = Pt(10.5)
        elif kind == "code":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.2)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(val)
            r.font.name = "Courier New"
            r.font.size = Pt(8.2)
        elif kind == "fig":
            fp, caption, note = val
            im_path = FIG_DIR / f"{fp}.png"
            w_px, h_px = Image.open(im_path).size
            width_in = min(6.7, 4.6 * w_px / h_px)
            p_im = doc.add_paragraph()
            p_im.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_im.paragraph_format.keep_with_next = True
            p_im.paragraph_format.space_before = Pt(6)
            p_im.paragraph_format.space_after = Pt(2)
            p_im.add_run().add_picture(str(im_path), width=Inches(width_in))
            p_cap = doc.add_paragraph()
            p_cap.paragraph_format.space_after = Pt(8)
            r_b = p_cap.add_run(caption + " ")
            r_b.bold = True
            r_b.font.size = Pt(9.2)
            r_n = p_cap.add_run(clean_math_unicode(note))
            r_n.italic = True
            r_n.font.size = Pt(9.0)
            r_n.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        elif kind == "table":
            ncols = len(val[0])
            tbl = doc.add_table(rows=len(val), cols=ncols)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            for r_idx, row in enumerate(val):
                for c_idx, cell_txt in enumerate(row):
                    cell = tbl.cell(r_idx, c_idx)
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.line_spacing = 1.08
                    if r_idx == 0:
                        set_cell_shading(cell, "1B365D")
                        r = p.add_run(clean_math_unicode(cell_txt.replace("**", "")))
                        r.bold = True
                        r.font.size = Pt(8.5)
                        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    else:
                        if r_idx % 2 == 0:
                            set_cell_shading(cell, "F1F5F9")
                        add_formatted_runs(p, cell_txt)
                        for run in p.runs:
                            run.font.size = Pt(8.3)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)

    doc.save(OUT_DOCX)
    print("Wrote DOCX:", OUT_DOCX)


def inline_html(text: str) -> str:
    text = html.escape(clean_math_unicode(text))
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


def build_pdf(blocks):
    css = """
    body { font-family: Georgia, serif; font-size: 9.8pt; line-height: 1.42; color: #1E293B; }
    h1.title { font-size: 19pt; color: #1B365D; margin: 0 0 4pt 0; line-height: 1.15; }
    h1.part { font-size: 15.5pt; color: #1B365D; border-bottom: 1.5pt solid #1B365D; padding-bottom: 3pt; margin: 14pt 0 8pt 0; page-break-before: always; }
    h2 { font-size: 12pt; color: #1B365D; margin: 12pt 0 4pt 0; border-bottom: 0.6pt solid #CBD5E1; padding-bottom: 2pt; }
    h2.refs { page-break-before: always; }
    h3 { font-size: 10.3pt; color: #1F7A8C; margin: 9pt 0 3pt 0; }
    p { margin: 0 0 6pt 0; text-align: justify; }
    p.subtitle { font-size: 11.5pt; color: #1F7A8C; font-style: italic; margin: 0 0 4pt 0; text-align: left; }
    p.byline { font-size: 9.5pt; color: #475569; margin: 0 0 10pt 0; border-bottom: 1.5pt solid #1B365D; padding-bottom: 6pt; text-align: left; }
    p.ref { font-size: 8.6pt; line-height: 1.32; padding-left: 18pt; text-indent: -18pt; margin: 0 0 3.5pt 0; text-align: left; }
    ul { margin: 2pt 0 6pt 14pt; padding: 0; }
    li { margin: 0 0 3.5pt 0; }
    .eq { text-align: center; font-family: Georgia, serif; font-size: 9.8pt; background: #F8FAFC; border: 0.5pt solid #E2E8F0; padding: 5pt 8pt; margin: 6pt 0; }
    pre { font-family: Courier, monospace; font-size: 7.4pt; line-height: 1.3; background: #F8FAFC; border: 0.5pt solid #CBD5E1; padding: 6pt 8pt; margin: 6pt 0; white-space: pre-wrap; }
    code { font-family: Courier, monospace; font-size: 8.5pt; background: #F1F5F9; padding: 0 2pt; }
    .figbox { margin: 8pt 0 10pt 0; text-align: center; }
    .figbox img { max-width: 100%; height: auto; }
    .figcap { font-size: 8.4pt; line-height: 1.32; color: #334155; text-align: left; margin-top: 3pt; }
    table { width: 100%; border-collapse: separate; border-spacing: 0; margin: 6pt 0 10pt 0; font-size: 7.7pt; line-height: 1.28; }
    th { color: #1B365D; font-weight: bold; text-align: left; padding: 4pt 5pt; border-top: 1.4pt solid #1B365D; border-bottom: 1pt solid #1B365D; }
    td { padding: 3.5pt 5pt; border-bottom: 0.4pt solid #CBD5E1; vertical-align: top; }
    """
    parts = ["<html><body>"]
    first_h1 = True
    seen_sub = False
    seen_by = False
    in_refs = False
    for kind, val in blocks:
        if kind == "h1":
            if first_h1:
                parts.append(f'<h1 class="title">{inline_html(val)}</h1>')
                first_h1 = False
            else:
                parts.append(f'<h1 class="part">{inline_html(val)}</h1>')
                in_refs = False
        elif kind == "h2":
            in_refs = (val.strip() == "References")
            cls = ' class="refs"' if in_refs else ""
            parts.append(f"<h2{cls}>{inline_html(val)}</h2>")
        elif kind == "h3":
            parts.append(f"<h3>{inline_html(val)}</h3>")
        elif kind == "p":
            if not seen_sub and val.startswith("*") and val.endswith("*"):
                parts.append(f'<p class="subtitle">{inline_html(val[1:-1])}</p>')
                seen_sub = True
            elif not seen_by and val.startswith("**Dr."):
                parts.append(f'<p class="byline">{inline_html(val)}</p>')
                seen_by = True
            elif in_refs:
                parts.append(f'<p class="ref">{inline_html(val)}</p>')
            else:
                parts.append(f"<p>{inline_html(val)}</p>")
        elif kind == "list":
            parts.append("<ul>" + "".join(f"<li>{inline_html(it)}</li>" for it in val) + "</ul>")
        elif kind == "eq":
            parts.append(f'<div class="eq">{html.escape(val)}</div>')
        elif kind == "code":
            parts.append(f"<pre>{html.escape(val)}</pre>")
        elif kind == "fig":
            fp, caption, note = val
            img_name = f"{fp}.png"
            parts.append(
                f'<div class="figbox"><img src="{img_name}" width="465"/>'
                f'<div class="figcap"><strong>{inline_html(caption)}</strong> <em>{inline_html(note)}</em></div></div>'
            )
        elif kind == "table":
            t = ["<table><tr>"]
            for h in val[0]:
                t.append(f"<th>{inline_html(h.replace('**', ''))}</th>")
            t.append("</tr>")
            for r_idx, row in enumerate(val[1:], start=1):
                cls = ' class="alt"' if r_idx % 2 == 0 else ""
                t.append(f"<tr{cls}>" + "".join(f"<td>{inline_html(c)}</td>" for c in row) + "</tr>")
            t.append("</table>")
            parts.append("".join(t))
    parts.append("</body></html>")
    html_str = "\n".join(parts)

    archive = pymupdf.Archive(str(FIG_DIR))
    story = pymupdf.Story(html=html_str, user_css=css, archive=archive)
    mediabox = pymupdf.paper_rect("letter")
    where = mediabox + (54, 58, -54, -56)

    writer = pymupdf.DocumentWriter(str(OUT_PDF))
    page_num = 0
    while True:
        page_num += 1
        dev = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(dev)
        writer.end_page()
        if not more:
            break
    writer.close()

    # Stamp clean running header and page numbers
    doc = pymupdf.open(str(OUT_PDF))
    for idx, page in enumerate(doc):
        if idx > 0:
            page.insert_text(
                (54, 38),
                "The Ecology of Cumulative Technological Knowledge — Menefee (2026)",
                fontsize=8,
                fontname="tiit",
                color=(0.39, 0.45, 0.55),
            )
        page.insert_text(
            (mediabox.width / 2 - 6, mediabox.height - 30),
            str(idx + 1),
            fontsize=8.5,
            fontname="tiro",
            color=(0.39, 0.45, 0.55),
        )
    tmp_pdf = HERE / "_tmp_numbered.pdf"
    doc.save(str(tmp_pdf), deflate=True)
    doc.close()
    tmp_pdf.replace(OUT_PDF)
    print(f"Wrote PDF: {OUT_PDF} ({page_num} pages)")


if __name__ == "__main__":
    blocks = parse_blocks(MD_PATH.read_text(encoding="utf-8"))
    build_docx(blocks)
    build_pdf(blocks)
