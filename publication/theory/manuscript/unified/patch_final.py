"""Patch all 10 Neon referee blockers directly on the AtlasWriter DOCX and render spotless PDF."""
from __future__ import annotations
import html
import re
from difflib import SequenceMatcher
from pathlib import Path
from PIL import Image
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
import pymupdf

HERE = Path(__file__).resolve().parent
FIG_DIR = HERE.parents[1] / "figures"
DOCX_PATH = HERE / "Ecology_of_Cumulative_Technological_Knowledge.docx"
PDF_PATH = HERE / "Ecology_of_Cumulative_Technological_Knowledge.pdf"


def replace_in_para(p, old: str, new: str) -> bool:
    original = p.text
    if old not in original:
        return False
    revised = original.replace(old, new)
    if not p.runs:
        p.text = revised
        return True
    owners = [i for i, r in enumerate(p.runs) for _ in r.text]
    out = [""] * len(p.runs)
    for tag, a, b, c, e in SequenceMatcher(None, original, revised, autojunk=False).get_opcodes():
        if tag == "equal":
            for j, ch in enumerate(revised[c:e]):
                out[owners[a + j]] += ch
        elif tag in ("replace", "insert"):
            idx = owners[min(a, len(owners) - 1)] if owners else 0
            out[idx] += revised[c:e]
    for r, t in zip(p.runs, out):
        r.text = t
    return True


def patch_all_paras(doc: Document, old: str, new: str, required: bool = True):
    hits = 0
    for p in doc.paragraphs:
        if replace_in_para(p, old, new):
            hits += 1
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if replace_in_para(p, old, new):
                        hits += 1
    if required and hits == 0:
        raise AssertionError(f"Pattern not found: {old!r}")
    return hits


def patch_docx():
    doc = Document(str(DOCX_PATH))

    # 1. Blocker 1: Broken Equation (B5)
    patch_all_paras(doc, "q_a(τ) = 1 - (q_j^τ) / (L - Σ_a=0)^τ-1 q_j^a",
                    "q_a(τ) = 1 - (q_j^τ) / (L - Σ_{a=0}^{τ-1} q_j^a)")

    # 2. Blocker 2: Markdown corruption in Appendix C.1
    for p in doc.paragraphs:
        if p.text.startswith("hidalgo_three_way/"):
            p.clear()
            r1 = p.add_run("hidalgo_three_way/ (test1_traps.py, test2_reinvestment.py, test2b_binding.py, test3_personbytes.py + unit tests test_*.py)")
            r1.bold = True
            p.add_run(" — The 27,000-world prospective three-mechanism suite:")
        elif p.text.startswith("empirical/"):
            p.clear()
            r1 = p.add_run("empirical/ (analyze.py, directed_chains.py, test_directed_chains.py)")
            r1.bold = True
            p.add_run(" — Exact monotone fixed-point and exhaustive Dijkstra b* solvers applied to (a) Paige & Perreault's (2024) 64-sequence CSV with 500 Curveball and temporal null shuffles, and (b) the 6 directed Paleolithic ")
            r2 = p.add_run("chaînes opératoires")
            r2.italic = True
            p.add_run(" / cognigrams across 3 scaffolding regimes and 1,000 random phase-weight draws.")

    # 3. Blocker 3: Internal suite nickname in Appendix C.2
    patch_all_paras(doc, "Hidalgo x Henrich x Trey Tests 1, 2, 2b, 3",
                    "three-mechanism Tests 1, 2, 2b, 3")

    # 4. Blocker 4: Figure 4B vs text numerical consistency
    patch_all_paras(
        doc,
        "(150–350 surplus units, Test 2b; up to 32.3% unfunded)",
        "(150–350 surplus units, Test 2b; 32.3% unfunded overall across cost-350 worlds, reaching 62.1% unfunded in disjoint 25-person bands)",
    )

    # 5. Blocker 5: Misspelled site Solvières -> Solvieux
    patch_all_paras(doc, "Solvières (Grimm, 2000)", "Solvieux (Grimm, 2000)")

    # 6. Blocker 6: Align Figure 1 bullet 4 to Persistent places, introduce extended juvenility right after
    patch_all_paras(
        doc,
        "With extended juvenility, early life comes with a protected period of years of subsidized practice. Young learners can try their hand at difficult crafts without having to spend their personal budget for adult acquisition.",
        "Persistent places govern whether site-bound workshop traces remain available across residential moves through the balance between decay during absence and rebuilding during occupation. Separately, extended juvenility adds a protected early-life window of subsidized practice so young learners can attempt difficult crafts without exhausting their personal adult acquisition budget.",
    )

    # 7. Blocker 7: Missing space 'structural cliffin' (if present)
    patch_all_paras(doc, "structural cliffin", "structural cliff in", required=False)

    # 8. Blocker 8: Figure 2 prose precision
    patch_all_paras(
        doc,
        "with three simpler auxiliary tools (a net, a snare, and a spear)",
        "with three auxiliary tools (a net, a snare, and a matched-complexity spear)",
    )
    patch_all_paras(
        doc,
        "but every tool uses separate, non-transferable parts, leaving the bow behind a five-step wall",
        "but the target bow uses separate, non-transferable copies of every component, leaving it behind a five-step wall",
    )

    # 9. Blocker 9: Chronology/geography framing on p. 10 + Marean/Henshilwood citations
    patch_all_paras(
        doc,
        "Including documented organic intermediate crafts—ochre pigment kits (Pinnacle Point 164 ka, Blombos 100 ka), wooden spears/shafts (Schöningen 300 ka), 3-ply fibre cordage (Abri du Maras; Hardy et al., 2020), and standalone compound adhesives (Sibudu 70 ka)—is what lowers the modeled barrier from 14 down to 3.",
        "Including documented Pleistocene organic intermediate crafts—ochre pigment kits (Pinnacle Point 164 ka, Marean et al., 2007; Blombos 100 ka, Henshilwood et al., 2011), standalone compound adhesives (Sibudu 70 ka), and preservation-bias existence proxies for woodworking and twisted fibre (Schöningen 300 ka wooden spears and Abri du Maras 3-ply cordage, Hardy et al., 2020; cited as proof of Pleistocene organic craft capacity rather than local South African precursors)—is what lowers the modeled barrier from 14 down to 3.",
    )

    # 10. Blocker 10 & Substantive / Numerical Polish
    patch_all_paras(
        doc,
        "three tiny searches averaging 3 attempts each (9 total) instead of 125.",
        "three tiny searches averaging 3 attempts each (9 total) instead of 63 (and at most 15 instead of 125).",
    )
    patch_all_paras(
        doc,
        "initial endowment does not lock a band into a separate equilibrium.",
        "initial endowment does not lock a band into a separate equilibrium (periodic adult retries and unsubsidized self-discovery of stepping-stone tools remove the absorbing zero-capability trap required for Riccati bistability).",
    )
    patch_all_paras(
        doc,
        "and prevented rare skills from hitting temporary zero.",
        "and prevented rare skills from hitting temporary zero. Note that this flat steady-state N curve reflects discrete search-space bottlenecks under fixed per-expert teaching capacity (3 slots), not Henrich's (2004) continuous skill-drift and extreme-value copying mechanism.",
    )
    patch_all_paras(
        doc,
        "(strict support caps supported youths at one per two adults and deducts teaching slots).",
        "(moderate support deducts one adult teaching slot per supported youth; strict support additionally caps supported youths at one per two adults).",
    )
    patch_all_paras(
        doc,
        "In every mobile trace cell, subsidized youths outperformed both adult controls (86.7% vs. 74.3% for C1 and 76.5% for C2 in the annual fast-trace cell;",
        "In every mobile trace cell, subsidized youths outperformed both adult controls (under free support, 86.7% vs. 74.3% for C1 and 76.5% for C2 in the annual fast-trace cell; under strict support, 86.5% vs. 74.1% and 76.5%;",
    )
    patch_all_paras(
        doc,
        "crossing band size (N = 10, 25, 50, 100, 200), organizational architecture (generalists learning all 6 modules vs. random specialists vs. scarcity-guided specialists",
        "crossing total band size including juveniles and adults (N = 10, 25, 50, 100, 200), organizational architecture (solo single-head generalists who must individually master all 6 modules vs. pooled team specialists under random or scarcity-guided assignment",
    )
    patch_all_paras(
        doc,
        "three randomized null models.",
        "three randomized null models (fixed-margin Curveball shuffle, unconstrained date shuffle, and count-matched date shuffle).",
    )
    patch_all_paras(
        doc,
        "stepping-stone surplus (+27–31 pp).",
        "stepping-stone surplus (+27–30 pp) and target-bonus reinvestment (+26–31 pp).",
    )
    patch_all_paras(doc, "c_att f", "c_att, f", required=False)
    patch_all_paras(
        doc,
        "Every variable used across the six simulation modules and the empirical analyses is listed below.",
        "Core variables and parameters used across the six simulation modules and empirical analyses are listed below (derived intermediate symbols appear inline in Appendix B).",
    )
    patch_all_paras(doc, "as we’ll see in Section 4", "as I show in Section 4", required=False)
    patch_all_paras(doc, "as we'll see in Section 4", "as I show in Section 4", required=False)
    patch_all_paras(doc, "Our models explain why", "These models explain why", required=False)
    patch_all_paras(doc, "Our residence paradox", "The residence paradox", required=False)
    patch_all_paras(
        doc,
        "All heavy simulation loops are compiled to native machine code",
        "Across all suites, the study spans >75,000 simulated worlds (28,800 v3 validation + 4,800 v3 calibration + 27,000 three-mechanism Tests 1–3 + >15,000 opaque, component, residence, scarcity, and target-selection worlds). All heavy simulation loops are compiled to native machine code",
    )

    # Prune 12 uncited orphan references & add Henshilwood et al. (2011)
    orphans = [
        "Ambrose, S. H. (2010).",
        "Bridges, A. D., Royka",
        "Derex, M., Bonnefon",
        "Fang, G. (2026).",
        "Fogarty, L., & Creanza",
        "Kobayashi, Y., Wakano",
        "Kolodny, O., Creanza, N., & Feldman, M. W. (2016).",
        "Mesoudi, A., & Thornton, A. (2018).",
        "Perreault, C. (2011).",
        "Stojkoski, V., & Hidalgo, C. A. (2026).",
        "van Leeuwen, E. J. C.,",
        "Yaman, A., Tian, S.,",
    ]
    henshilwood_ref = (
        "Henshilwood, C. S., d'Errico, F., van Niekerk, K. L., Coquinot, Y., Jacobs, Z., "
        "Lauritzen, S.-E., Menu, M., & García-Moreno, R. (2011). A 100,000-year-old "
        "ochre-processing workshop at Blombos Cave, South Africa. Science, 334(6053), "
        "219–222. https://doi.org/10.1126/science.1211535"
    )
    removed = 0
    inserted_henshilwood = False
    for p in list(doc.paragraphs):
        txt = p.text.strip()
        if any(txt.startswith(o) for o in orphans):
            p._element.getparent().remove(p._element)
            removed += 1
        elif txt.startswith("Henrich, J. (2004).") and not inserted_henshilwood:
            # Insert Henshilwood right after Henrich
            new_p = OxmlElement("w:p")
            p._element.addnext(new_p)
            # Re-wrap via python-docx by adding text cleanly
            from docx.text.paragraph import Paragraph
            hp = Paragraph(new_p, p._parent)
            hp.style = p.style
            hp.paragraph_format.left_indent = p.paragraph_format.left_indent
            hp.paragraph_format.first_line_indent = p.paragraph_format.first_line_indent
            hp.paragraph_format.space_after = p.paragraph_format.space_after
            hp.add_run(henshilwood_ref)
            inserted_henshilwood = True

    # Replace embedded Figure 4 PNG inside DOCX with the newly unclipped fig_unified_mobile_reinvestment.png
    new_fig4_bytes = (FIG_DIR / "fig_unified_mobile_reinvestment.png").read_bytes()
    fig4_replaced = False
    for rel in doc.part.rels.values():
        if "image" in rel.reltype:
            blob = rel.target_part.blob
            # Match by checking size/dimensions or order; image4 is the 4th embedded figure
            if rel.target_part.partname.endswith("image4.png"):
                rel.target_part._blob = new_fig4_bytes
                fig4_replaced = True
    assert fig4_replaced, "Failed to replace image4.png inside DOCX"
    assert inserted_henshilwood, "Failed to insert Henshilwood et al. (2011)"
    print(f"Patched DOCX: removed {removed} orphan refs, inserted Henshilwood (2011), replaced Figure 4 PNG.")

    doc.save(str(DOCX_PATH))
    return doc


def render_docx_to_pdf(doc: Document):
    """Render the exact patched DOCX (paragraphs, tables, and embedded images) cleanly to PDF via PyMuPDF Story."""
    # Extract images from DOCX in order to a temp dir
    img_dir = HERE / "_pdf_imgs"
    img_dir.mkdir(exist_ok=True)
    rid_to_fname = {}
    for rid, rel in doc.part.rels.items():
        if "image" in rel.reltype:
            fname = Path(rel.target_part.partname).name
            (img_dir / fname).write_bytes(rel.target_part.blob)
            rid_to_fname[rid] = fname

    def runs_to_html(p) -> str:
        out = []
        for r in p.runs:
            t = html.escape(r.text)
            if not t:
                continue
            if r.font.name and "Courier" in r.font.name:
                t = f"<code>{t}</code>"
            if r.bold:
                t = f"<strong>{t}</strong>"
            if r.italic:
                t = f"<em>{t}</em>"
            out.append(t)
        return "".join(out)

    css = """
    body { font-family: Georgia, serif; font-size: 9.7pt; line-height: 1.40; color: #1E293B; }
    h1.title { font-size: 19pt; color: #1B365D; margin: 0 0 4pt 0; line-height: 1.15; }
    h1.part { font-size: 15.5pt; color: #1B365D; border-bottom: 1.5pt solid #1B365D; padding-bottom: 3pt; margin: 14pt 0 8pt 0; page-break-before: always; }
    h2 { font-size: 12pt; color: #1B365D; margin: 11pt 0 4pt 0; border-bottom: 0.6pt solid #CBD5E1; padding-bottom: 2pt; }
    h2.refs { page-break-before: always; }
    h3 { font-size: 10.3pt; color: #1F7A8C; margin: 9pt 0 3pt 0; }
    p { margin: 0 0 5.5pt 0; text-align: justify; }
    p.subtitle { font-size: 11.2pt; color: #1F7A8C; font-style: italic; margin: 0 0 4pt 0; text-align: left; }
    p.byline { font-size: 9.5pt; color: #475569; margin: 0 0 10pt 0; border-bottom: 1.5pt solid #1B365D; padding-bottom: 6pt; text-align: left; }
    p.ref { font-size: 8.5pt; line-height: 1.32; padding-left: 18pt; text-indent: -18pt; margin: 0 0 3.5pt 0; text-align: left; }
    p.bullet { padding-left: 14pt; text-indent: -10pt; margin: 0 0 4pt 0; text-align: left; }
    .eq { text-align: center; font-family: Georgia, serif; font-size: 9.6pt; background: #F8FAFC; border: 0.5pt solid #E2E8F0; padding: 5pt 8pt; margin: 6pt 0; }
    pre { font-family: Courier, monospace; font-size: 7.4pt; line-height: 1.3; background: #F8FAFC; border: 0.5pt solid #CBD5E1; padding: 6pt 8pt; margin: 6pt 0; white-space: pre-wrap; }
    code { font-family: Courier, monospace; font-size: 8.4pt; background: #F1F5F9; padding: 0 2pt; }
    .figbox { margin: 8pt 0 10pt 0; text-align: center; page-break-inside: avoid; }
    .figbox img { max-width: 100%; height: auto; }
    .figcap { font-size: 8.4pt; line-height: 1.32; color: #334155; text-align: left; margin-top: 3pt; }
    table { width: 100%; border-collapse: separate; border-spacing: 0; margin: 6pt 0 10pt 0; font-size: 7.7pt; line-height: 1.28; }
    th { color: #1B365D; font-weight: bold; text-align: left; padding: 4pt 5pt; border-top: 1.4pt solid #1B365D; border-bottom: 1pt solid #1B365D; }
    td { padding: 3.5pt 5pt; border-bottom: 0.4pt solid #CBD5E1; vertical-align: top; }
    """

    from docx.text.paragraph import Paragraph
    from docx.table import Table

    parts = ["<html><body>"]
    in_refs = False
    pending_img = None
    body_children = list(doc.element.body)

    for idx_el, el in enumerate(body_children):
        tag = el.tag.split("}")[-1]
        if tag == "p":
            p = Paragraph(el, doc)
            # Check for embedded image blip
            blips = el.xpath(".//*[local-name()='blip']")
            if blips:
                rid = blips[0].get(qn("r:embed"))
                if rid in rid_to_fname:
                    pending_img = rid_to_fname[rid]
                continue
            txt = p.text.strip()
            if not txt:
                continue
            if pending_img and txt.startswith("Figure "):
                im_w, im_h = Image.open(img_dir / pending_img).size
                disp_w = 465
                disp_h = int(round(disp_w * im_h / im_w))
                extra_break = ' style="page-break-before: always;"' if any(txt.startswith(k) for k in ("Figure 3.", "Figure 4.", "Figure 6.")) else ""
                parts.append(
                    f'<div class="figbox"{extra_break}><img src="{pending_img}" width="{disp_w}" height="{disp_h}"/>'
                    f'<div class="figcap">{runs_to_html(p)}</div></div>'
                )
                pending_img = None
                continue
            elif pending_img:
                parts.append(f'<div class="figbox"><img src="{pending_img}" width="465"/></div>')
                pending_img = None

            # Classify paragraph role
            first_run = p.runs[0] if p.runs else None
            fsize = first_run.font.size.pt if (first_run and first_run.font.size) else 10.5
            is_bold = bool(first_run and first_run.bold)
            is_mono = bool(first_run and first_run.font.name and "Courier" in first_run.font.name)

            if txt == "The Ecology of Cumulative Technological Knowledge":
                parts.append(f'<h1 class="title">{html.escape(txt)}</h1>')
            elif txt.startswith("Demography, capability scaffolding"):
                parts.append(f'<p class="subtitle">{html.escape(txt)}</p>')
            elif txt.startswith("Dr. Trey Menefee"):
                parts.append(f'<p class="byline">{runs_to_html(p)}</p>')
            elif txt == "Technical Appendix":
                parts.append(f'<h1 class="part">{html.escape(txt)}</h1>')
                in_refs = False
            elif txt == "References":
                parts.append('<h2 class="refs">References</h2>')
                in_refs = True
            elif fsize >= 12.5 and is_bold:
                parts.append(f"<h2>{html.escape(txt)}</h2>")
                if txt != "References":
                    in_refs = False
            elif fsize >= 10.8 and is_bold and len(txt) < 90:
                parts.append(f"<h3>{html.escape(txt)}</h3>")
            elif is_mono and ("\n" in txt or txt.startswith("# 1.")):
                parts.append(f"<pre>{html.escape(txt)}</pre>")
            elif p.alignment == 1 and re.search(r"\(B\d", txt):
                parts.append(f'<div class="eq">{html.escape(txt)}</div>')
            elif p.style.name == "List Bullet":
                parts.append(f'<p class="bullet">&bull; {runs_to_html(p)}</p>')
            elif in_refs:
                parts.append(f'<p class="ref">{runs_to_html(p)}</p>')
            else:
                parts.append(f"<p>{runs_to_html(p)}</p>")
        elif tag == "tbl":
            tbl = Table(el, doc)
            t = ["<table><tr>"]
            for cell in tbl.rows[0].cells:
                t.append(f"<th>{html.escape(cell.text.strip())}</th>")
            t.append("</tr>")
            for row in tbl.rows[1:]:
                t.append("<tr>" + "".join(
                    f"<td>{''.join(runs_to_html(cp) for cp in cell.paragraphs)}</td>"
                    for cell in row.cells
                ) + "</tr>")
            t.append("</table>")
            parts.append("".join(t))

    parts.append("</body></html>")
    html_str = "\n".join(parts)

    archive = pymupdf.Archive(str(img_dir))
    story = pymupdf.Story(html=html_str, user_css=css, archive=archive)
    mediabox = pymupdf.paper_rect("letter")
    where = mediabox + (54, 58, -54, -56)

    writer = pymupdf.DocumentWriter(str(PDF_PATH))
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

    # Add running headers & page numbers
    pdf = pymupdf.open(str(PDF_PATH))
    for idx, page in enumerate(pdf):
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
    tmp_pdf = HERE / "_tmp_final.pdf"
    pdf.save(str(tmp_pdf), deflate=True)
    pdf.close()
    tmp_pdf.replace(PDF_PATH)

    # Clean up temp extracted images
    for f in img_dir.iterdir():
        f.unlink()
    img_dir.rmdir()
    print(f"Rendered spotless PDF: {PDF_PATH} ({page_num} pages)")


if __name__ == "__main__":
    d = patch_docx()
    render_docx_to_pdf(d)
