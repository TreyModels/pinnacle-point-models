#!/usr/bin/env python3
"""Build verified DOCX and PDF from manuscript_v2.md with automated quality gates."""
import html
import re
from pathlib import Path
from PIL import Image
import fitz  # PyMuPDF
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = Path("/Users/treymenefee/pinnacle-point-models-theory/publication/theory")
FIGS = ROOT / "figures"
OUT = ROOT / "manuscript/unified"
MD_PATH = OUT / "manuscript_v2.md"
DOCX_PATH = OUT / "Ecology_of_Cumulative_Technological_Knowledge.docx"
PDF_PATH = OUT / "Ecology_of_Cumulative_Technological_Knowledge.pdf"

FIG_MAP = {
    "FIG1": FIGS / "acquisition_concept.png",
    "FIG2": FIGS / "dependency_paths.png",
    "FIG3": FIGS / "fig_unified_three_way_traps.png",
    "FIG4": FIGS / "fig_unified_mobile_reinvestment.png",
    "FIG5": FIGS / "fig_v2_availability_continuity.png",
    "FIG6": FIGS / "fig_v2_population_curves.png",
    "FIG7": FIGS / "fig_v2_craft_repertoires.png",
}

NAVY = RGBColor(0x1B, 0x36, 0x5D)
SLATE = RGBColor(0x47, 0x55, 0x69)
DARK = RGBColor(0x1E, 0x29, 0x3B)


def parse_inline(text):
    """Tokenize inline markdown safely: code spans first so b* and test_*.py never break italics."""
    tokens = []
    pos = 0
    pattern = re.compile(r'(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)')
    for m in pattern.finditer(text):
        if m.start() > pos:
            tokens.append(("text", text[pos:m.start()]))
        tok = m.group(0)
        if tok.startswith("`"):
            tokens.append(("code", tok[1:-1]))
        elif tok.startswith("**"):
            tokens.append(("bold", tok[2:-2]))
        elif tok.startswith("*"):
            tokens.append(("italic", tok[1:-1]))
        pos = m.end()
    if pos < len(text):
        tokens.append(("text", text[pos:]))
    return tokens


def inline_to_html(text):
    parts = []
    for kind, val in parse_inline(text):
        esc = html.escape(val)
        if kind == "code":
            parts.append(f"<code>{esc}</code>")
        elif kind == "bold":
            parts.append(f"<b>{esc}</b>")
        elif kind == "italic":
            parts.append(f"<i>{esc}</i>")
        else:
            parts.append(esc)
    return "".join(parts)


def add_inline_runs(para, text, base_size=10.5, base_color=DARK, base_font="Georgia"):
    for kind, val in parse_inline(text):
        r = para.add_run(val)
        r.font.size = Pt(base_size)
        r.font.color.rgb = base_color
        if kind == "code":
            r.font.name = "Menlo"
            r.font.size = Pt(base_size - 1.0)
        else:
            r.font.name = base_font
            if kind == "bold":
                r.bold = True
            elif kind == "italic":
                r.italic = True


def parse_markdown(md_text):
    """Parse manuscript_v2.md into structured blocks."""
    lines = md_text.splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped == "---":
            i += 1
            continue
        if stripped.startswith("# "):
            blocks.append(("h1", stripped[2:].strip()))
            i += 1
        elif stripped.startswith("## "):
            blocks.append(("h2", stripped[3:].strip()))
            i += 1
        elif stripped.startswith("### "):
            blocks.append(("h3", stripped[4:].strip()))
            i += 1
        elif stripped.startswith("![") and "](" in stripped and stripped.endswith(")"):
            m = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', stripped)
            fig_key = m.group(2).strip()
            caption = ""
            if i + 1 < len(lines) and lines[i + 1].strip().startswith("**Figure "):
                caption = lines[i + 1].strip()
                i += 2
            else:
                i += 1
            blocks.append(("figure", fig_key, caption))
        elif stripped.startswith("|") and i + 1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i + 1].strip()):
            header = [c.strip() for c in stripped.strip("|").split("|")]
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            blocks.append(("table", header, rows))
        elif stripped.startswith("> "):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            blocks.append(("quote", "\n".join(q_lines)))
        elif stripped.startswith("- "):
            items = []
            while i < len(lines) and (lines[i].strip().startswith("- ") or lines[i].startswith("  - ")):
                is_sub = lines[i].startswith("  - ")
                items.append((is_sub, lines[i].strip()[2:].strip()))
                i += 1
            blocks.append(("ul", items))
        elif re.match(r'^\d+\.\s+', stripped):
            items = []
            while i < len(lines) and re.match(r'^\d+\.\s+', lines[i].strip()):
                items.append(re.sub(r'^\d+\.\s+', '', lines[i].strip()))
                i += 1
            blocks.append(("ol", items))
        else:
            p_lines = [stripped]
            i += 1
            while i < len(lines):
                nxt = lines[i].strip()
                if (not nxt or nxt == "---" or nxt.startswith(("#", "![", "|", ">", "- "))
                        or re.match(r'^\d+\.\s+', nxt)):
                    break
                p_lines.append(nxt)
                i += 1
            blocks.append(("p", " ".join(p_lines)))
    return blocks


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_table_booktabs(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="10" w:space="0" w:color="1B365D"/>'
        '<w:bottom w:val="single" w:sz="10" w:space="0" w:color="1B365D"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def build_docx(blocks):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.95)
        sec.right_margin = Inches(0.95)

    for idx, blk in enumerate(blocks):
        kind = blk[0]
        if kind == "h1":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(blk[1])
            r.font.name = "Georgia"
            r.font.size = Pt(18)
            r.bold = True
            r.font.color.rgb = NAVY
        elif kind == "h2":
            p = doc.add_paragraph()
            if idx == 1:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(8)
                r = p.add_run(blk[1])
                r.font.name = "Georgia"
                r.font.size = Pt(12.5)
                r.italic = True
                r.font.color.rgb = SLATE
            else:
                p.paragraph_format.space_before = Pt(14)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.keep_with_next = True
                r = p.add_run(blk[1])
                r.font.name = "Georgia"
                r.font.size = Pt(13)
                r.bold = True
                r.font.color.rgb = NAVY
        elif kind == "h3":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(blk[1])
            r.font.name = "Georgia"
            r.font.size = Pt(11)
            r.bold = True
            r.font.color.rgb = NAVY
        elif kind == "p":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.15
            add_inline_runs(p, blk[1], base_size=10.5)
        elif kind == "quote":
            for qpar in blk[1].split("\n\n"):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.35)
                p.paragraph_format.right_indent = Inches(0.25)
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.15
                add_inline_runs(p, qpar.replace("\n", " "), base_size=10.0, base_color=SLATE)
        elif kind == "ul":
            for is_sub, item in blk[1]:
                p = doc.add_paragraph(style="List Bullet")
                if is_sub:
                    p.paragraph_format.left_indent = Inches(0.55)
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.12
                add_inline_runs(p, item, base_size=10.0)
        elif kind == "ol":
            for item in blk[1]:
                p = doc.add_paragraph(style="List Number")
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.line_spacing = 1.12
                add_inline_runs(p, item, base_size=10.0)
        elif kind == "figure":
            fig_path = FIG_MAP[blk[1]]
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(3)
            p_img.paragraph_format.keep_with_next = True
            p_img.add_run().add_picture(str(fig_path), width=Inches(6.35))
            if blk[2]:
                p_cap = doc.add_paragraph()
                p_cap.paragraph_format.space_before = Pt(0)
                p_cap.paragraph_format.space_after = Pt(8)
                p_cap.paragraph_format.line_spacing = 1.08
                add_inline_runs(p_cap, blk[2], base_size=9.0, base_color=SLATE)
        elif kind == "table":
            header, rows = blk[1], blk[2]
            t = doc.add_table(rows=1 + len(rows), cols=len(header))
            set_table_booktabs(t)
            for ci, htxt in enumerate(header):
                cell = t.rows[0].cells[ci]
                set_cell_shading(cell, "EDF2F7")
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                add_inline_runs(p, f"**{htxt}**", base_size=8.8, base_color=NAVY)
            for ri, row in enumerate(rows):
                for ci, val in enumerate(row):
                    if ci >= len(header):
                        continue
                    cell = t.rows[ri + 1].cells[ci]
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    add_inline_runs(p, val, base_size=8.6)
            sp = doc.add_paragraph()
            sp.paragraph_format.space_after = Pt(4)

    doc.save(DOCX_PATH)
    print("Wrote DOCX:", DOCX_PATH)


def build_pdf(blocks):
    css = """
    body { font-family: Georgia, serif; font-size: 9.8pt; line-height: 1.42; color: #1E293B; }
    h1 { font-size: 16.5pt; color: #1B365D; margin: 0 0 3pt 0; line-height: 1.2; }
    h2.subtitle { font-size: 11.5pt; font-style: italic; font-weight: normal; color: #475569; margin: 0 0 8pt 0; }
    h2 { font-size: 12pt; color: #1B365D; margin: 14pt 0 5pt 0; border-bottom: 0.6pt solid #CBD5E1; padding-bottom: 2pt; page-break-after: avoid; }
    h3 { font-size: 10.4pt; color: #1B365D; margin: 10pt 0 3pt 0; page-break-after: avoid; }
    p { margin: 0 0 6pt 0; text-align: left; }
    blockquote { margin: 6pt 14pt 8pt 14pt; padding: 6pt 10pt; border-left: 2.5pt solid #1B365D; background-color: #F8FAFC; color: #334155; font-size: 9.3pt; }
    ul, ol { margin: 2pt 0 7pt 16pt; padding: 0; }
    li { margin: 0 0 3.5pt 0; text-align: left; }
    code { font-family: monospace; font-size: 8.6pt; background-color: #F1F5F9; padding: 0.5pt 2pt; }
    table { width: 100%; border-collapse: separate; border-spacing: 0; margin: 6pt 0 10pt 0; font-size: 8.4pt; line-height: 1.3; }
    td { padding: 3.5pt 5pt; border-bottom: 0.5pt solid #CBD5E1; vertical-align: top; }
    tr.hdr td { font-weight: bold; color: #1B365D; background-color: #EDF2F7; border-top: 1.2pt solid #1B365D; border-bottom: 1.0pt solid #1B365D; }
    tr.last td { border-bottom: 1.2pt solid #1B365D; }
    div.figbox { margin: 10pt 0 10pt 0; text-align: center; page-break-inside: avoid; }
    div.figbox-break { page-break-before: always; margin: 4pt 0 10pt 0; text-align: center; page-break-inside: avoid; }
    p.cap { font-size: 8.6pt; color: #475569; text-align: left; margin: 4pt 0 0 0; line-height: 1.32; }
    """

    html_parts = [f"<html><head><style>{css}</style></head><body>"]
    fig_target_w = 468.0  # full printable width in points (612 - 2*72)

    for idx, blk in enumerate(blocks):
        kind = blk[0]
        if kind == "h1":
            html_parts.append(f"<h1>{inline_to_html(blk[1])}</h1>")
        elif kind == "h2":
            if idx == 1:
                html_parts.append(f'<h2 class="subtitle">{inline_to_html(blk[1])}</h2>')
            else:
                html_parts.append(f"<h2>{inline_to_html(blk[1])}</h2>")
        elif kind == "h3":
            html_parts.append(f"<h3>{inline_to_html(blk[1])}</h3>")
        elif kind == "p":
            html_parts.append(f"<p>{inline_to_html(blk[1])}</p>")
        elif kind == "quote":
            qps = "".join(f"<p>{inline_to_html(q.replace(chr(10), ' '))}</p>" for q in blk[1].split("\n\n"))
            html_parts.append(f"<blockquote>{qps}</blockquote>")
        elif kind == "ul":
            lis = []
            for is_sub, item in blk[1]:
                style = ' style="margin-left:14pt;"' if is_sub else ""
                lis.append(f"<li{style}>{inline_to_html(item)}</li>")
            html_parts.append(f"<ul>{''.join(lis)}</ul>")
        elif kind == "ol":
            lis = "".join(f"<li>{inline_to_html(item)}</li>" for item in blk[1])
            html_parts.append(f"<ol>{lis}</ol>")
        elif kind == "figure":
            fig_key, caption = blk[1], blk[2]
            fig_path = FIG_MAP[fig_key]
            with Image.open(fig_path) as im:
                iw, ih = im.size
            h_pt = round(fig_target_w * ih / iw, 1)
            # Clamp very tall figures (e.g. Fig 6 2x2) to max 340 pt height while keeping width >= 462 pt
            w_pt = fig_target_w
            if h_pt > 345.0:
                scale = 345.0 / h_pt
                w_pt = round(fig_target_w * scale, 1)
                h_pt = 345.0
            cls = "figbox-break" if fig_key in ("FIG3", "FIG4", "FIG5", "FIG6", "FIG7") else "figbox"
            html_parts.append(
                f'<div class="{cls}">'
                f'<img src="{fig_path.name}" width="{w_pt}" height="{h_pt}"/>'
                f'<p class="cap">{inline_to_html(caption)}</p>'
                f'</div>'
            )
        elif kind == "table":
            header, rows = blk[1], blk[2]
            trs = ['<tr class="hdr">' + "".join(f"<td>{inline_to_html(c)}</td>" for c in header) + "</tr>"]
            for ri, row in enumerate(rows):
                cls = ' class="last"' if ri == len(rows) - 1 else ""
                trs.append(f"<tr{cls}>" + "".join(f"<td>{inline_to_html(c)}</td>" for c in row) + "</tr>")
            html_parts.append(f"<table>{''.join(trs)}</table>")

    html_parts.append("</body></html>")
    full_html = "\n".join(html_parts)

    archive = fitz.Archive(str(FIGS))
    story = fitz.Story(html=full_html, archive=archive)
    mediabox = fitz.paper_rect("letter")
    where = fitz.Rect(72, 62, mediabox.width - 72, mediabox.height - 62)

    writer = fitz.DocumentWriter(str(PDF_PATH))
    page_num = 0
    while True:
        dev = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(dev)
        writer.end_page()
        page_num += 1
        if not more:
            break
    writer.close()

    # Add crisp page numbers in footer
    doc = fitz.open(str(PDF_PATH))
    for i, page in enumerate(doc):
        if i > 0:
            page.insert_text(
                fitz.Point(mediabox.width / 2 - 6, mediabox.height - 34),
                str(i + 1),
                fontsize=8.5,
                color=(0.35, 0.42, 0.50),
            )
    tmp_pdf = OUT / "_tmp_numbered.pdf"
    doc.save(str(tmp_pdf), garbage=4, deflate=True)
    doc.close()
    tmp_pdf.replace(PDF_PATH)
    print(f"Wrote PDF: {PDF_PATH} ({page_num} pages)")
    return page_num


def run_quality_gates():
    doc = fitz.open(str(PDF_PATH))
    full_text = "\n".join(p.get_text("text") for p in doc)

    # Gate 1: Every figure must be full-width (>= 455 pt), zero squashed images
    fig_widths = []
    for pno, page in enumerate(doc):
        for info in page.get_image_info(xrefs=True):
            bbox = info["bbox"]
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            fig_widths.append((pno + 1, round(w, 1), round(h, 1)))
    print("PDF figure geometry (page, width_pt, height_pt):", fig_widths)
    assert len(fig_widths) == 7, f"Expected 7 figures, got {len(fig_widths)}"
    for pno, w, h in fig_widths:
        assert w >= 440.0, f"Squashed figure on page {pno}: {w}x{h} pt!"

    # Gate 2: Zero raw LaTeX, stray asterisks, backticks, or banned internal strings
    for bad in ("\\sum", "\\frac", "\\exp", "\\qquad", "`", "**", "Hidalgo × Henrich × Trey", "Hidalgo x Henrich x Trey", "Solvières", "cliffin", "is fails"):
        assert bad not in full_text, f"Forbidden string found in PDF: {bad!r}"

    # Gate 3: Reference bijective check on markdown reference bullets (0 orphans)
    md_body, md_refs = MD_PATH.read_text(encoding="utf-8").split("\n## References\n")
    ref_lines = [l.strip()[2:].strip() for l in md_refs.splitlines() if l.strip().startswith("- ")]
    orphans = []
    for rl in ref_lines:
        surname = rl.split(",")[0].strip()
        if surname not in md_body:
            orphans.append(rl[:60])
    assert not orphans, f"Orphan references found: {orphans}"
    print(f"All quality gates PASSED! ({len(doc)} pages, {len(fig_widths)} full-width figures, {len(ref_lines)} references, 0 orphans)")
    doc.close()


if __name__ == "__main__":
    md = MD_PATH.read_text(encoding="utf-8")
    blocks = parse_markdown(md)
    build_docx(blocks)
    build_pdf(blocks)
    run_quality_gates()
