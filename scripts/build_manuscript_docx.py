#!/usr/bin/env python3
"""
Zero-dependency OpenXML (.docx) Academic Manuscript Builder for
Computers & Geosciences (Elsevier).

Features:
  - Native Office Math (OMML <m:oMathPara>) equations with true fractions,
    subscripts, and Greek symbols (100% native in MS Word & LibreOffice)
  - Real Word subscript/superscript runs (<sub>, <sup>)
  - Classic black-and-white 11 pt Times New Roman, 1.15 spacing, compact layout
  - Continuous line numbering for peer review
  - Classic academic booktabs tables with top-placed captions
  - Scaled DrawingML embedded 300-DPI PNG figures with italic captions

Outputs:
  - docs/Africa_Dam_Flood_Cascades_Manuscript_CAGEO.docx
  - docs/Highlights_CAGEO.docx
  - docs/Cover_Letter_CAGEO.docx
"""

from __future__ import annotations

import re
import struct
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
MD_PATH = ROOT / "docs" / "MANUSCRIPT.md"
OUT_DOCX = ROOT / "docs" / "Africa_Dam_Flood_Cascades_Manuscript_CAGEO.docx"
HIGHLIGHTS_MD = ROOT / "docs" / "HIGHLIGHTS.md"
HIGHLIGHTS_DOCX = ROOT / "docs" / "Highlights_CAGEO.docx"
COVER_MD = ROOT / "docs" / "COVER_LETTER_CAGEO.md"
COVER_DOCX = ROOT / "docs" / "Cover_Letter_CAGEO.docx"

EMU_PER_INCH = 914400
MAX_IMG_WIDTH_IN = 5.45
MAX_IMG_HEIGHT_IN = 4.05

OMML_NS = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'


def png_dimensions(path: Path) -> tuple[int, int]:
    hdr = path.read_bytes()[:24]
    if hdr[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG file: {path}")
    return struct.unpack(">II", hdr[16:24])


# ---------------------------------------------------------------------------
# Native Word OMML Equation Helpers (renders natively in MS Word / LibreOffice)
# ---------------------------------------------------------------------------

def _mr(txt: str, italic: bool = True) -> str:
    sty = "" if italic else '<m:rPr><m:sty m:val="p"/></m:rPr>'
    return f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="22"/></w:rPr><m:t xml:space="preserve">{escape(txt)}</m:t></m:r>'


def _msub(base: str, sub: str, base_it: bool = True, sub_it: bool = False) -> str:
    return f"<m:sSub><m:e>{_mr(base, base_it)}</m:e><m:sub>{_mr(sub, sub_it)}</m:sub></m:sSub>"


def _mfrac(num_xml: str, den_xml: str) -> str:
    return f"<m:f><m:num>{num_xml}</m:num><m:den>{den_xml}</m:den></m:f>"


def _mdelim(inner_xml: str, beg: str = "(", end: str = ")") -> str:
    return f'<m:d><m:dPr><m:begChr m:val="{escape(beg)}"/><m:endChr m:val="{escape(end)}"/></m:dPr><m:e>{inner_xml}</m:e></m:d>'


def build_omml_eq_para(eq_inner: str, eq_num: str) -> str:
    """Centered native Word OMML equation with right-aligned equation number."""
    return (
        "<w:p>"
        '<w:pPr><w:spacing w:before="80" w:after="100" w:line="260" w:lineRule="auto"/>'
        '<w:jc w:val="center"/></w:pPr>'
        f"<m:oMathPara {OMML_NS}><m:oMath>{eq_inner}</m:oMath></m:oMathPara>"
        f'<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="22"/></w:rPr>'
        f'<w:t xml:space="preserve">      ({eq_num})</w:t></w:r>'
        "</w:p>"
    )


def get_display_equation(tag: str) -> str:
    if tag == "[[EQ1]]":
        # f_dam = I(z <= z_dam + 5) * [exp(-d_min / L_decay) / (1 + HAND / 8)]
        lhs = _msub("f", "dam", True, False) + _mr(" = ", False)
        gate = _mr("I", True) + _mdelim(_mr("z", True) + _mr(" ≤ ", False) + _msub("z", "dam", True, False) + _mr(" + 5", False)) + _mr(" · ", False)
        num = _mr("exp", False) + _mdelim(_mr("−", False) + _msub("d", "min", True, False) + _mr(" / ", False) + _msub("L", "decay", True, False))
        den = _mr("1 + HAND / 8", False)
        return build_omml_eq_para(lhs + gate + _mfrac(num, den), "1")

    if tag == "[[EQ2]]":
        # Z_urban = max( |VV_post - VV_pre| / max(sigma_VV, 0.75), |VH_post - VH_pre| / max(sigma_VH, 0.75) )
        lhs = _msub("Z", "urban", True, False) + _mr(" = max", False)
        num1 = _mdelim(_msub("VV", "post", False, False) + _mr(" − ", False) + _msub("VV", "pre", False, False), "|", "|")
        den1 = _mr("max", False) + _mdelim(_msub("σ", "VV", True, False) + _mr(", 0.75", False))
        num2 = _mdelim(_msub("VH", "post", False, False) + _mr(" − ", False) + _msub("VH", "pre", False, False), "|", "|")
        den2 = _mr("max", False) + _mdelim(_msub("σ", "VH", True, False) + _mr(", 0.75", False))
        rhs = _mdelim(_mfrac(num1, den1) + _mr(" ,  ", False) + _mfrac(num2, den2))
        return build_omml_eq_para(lhs + rhs, "2")

    raise ValueError(f"Unknown equation tag: {tag}")


# ---------------------------------------------------------------------------
# Inline Markdown + Subscript/Superscript Parser
# ---------------------------------------------------------------------------

def inline_runs_xml(
    text: str,
    base_sz: int = 22,
    force_italic: bool = False,
    force_bold: bool = False,
    color: str | None = None,
) -> str:
    """Parse **bold**, *italic*, `code`, <sub>...</sub>, <sup>...</sup> into OOXML runs."""
    text = text.replace(r"\*", "*")
    token_re = re.compile(r"(<sub>[^<]+</sub>|<sup>[^<]+</sup>|\*\*(?:(?!\*\*).)+\*\*|\*[^*]+\*|`[^`]+`)")
    parts = token_re.split(text)
    out = []
    for part in parts:
        if not part:
            continue
        bold = force_bold
        italic = force_italic
        vert = None
        font = "Times New Roman"
        sz = base_sz
        content = part

        if part.startswith("<sub>") and part.endswith("</sub>"):
            vert = "subscript"
            content = part[5:-6]
        elif part.startswith("<sup>") and part.endswith("</sup>"):
            vert = "superscript"
            content = part[5:-6]
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            # Handle nested <sup>/<sub> inside bold spans cleanly
            inner = part[2:-2]
            if "<sup>" in inner or "<sub>" in inner:
                out.append(inline_runs_xml(inner, base_sz=base_sz, force_italic=italic, force_bold=True, color=color))
                continue
            bold = True
            content = inner.strip("`")
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            inner = part[1:-1]
            if "<sup>" in inner or "<sub>" in inner:
                out.append(inline_runs_xml(inner, base_sz=base_sz, force_italic=True, force_bold=bold, color=color))
                continue
            italic = True
            content = inner.strip("`")
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            font = "Consolas"
            sz = max(base_sz - 2, 16)
            content = part[1:-1]

        rpr = [f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>']
        rpr.append(f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>')
        if bold:
            rpr.append("<w:b/>")
        if italic:
            rpr.append("<w:i/>")
        if vert:
            rpr.append(f'<w:vertAlign w:val="{vert}"/>')
        if color:
            rpr.append(f'<w:color w:val="{color}"/>')
        out.append(
            f'<w:r><w:rPr>{"".join(rpr)}</w:rPr><w:t xml:space="preserve">{escape(content)}</w:t></w:r>'
        )
    return "".join(out)


def p_xml(
    runs: str,
    align: str = "both",
    before: int = 0,
    after: int = 90,
    line: int = 264,
    keep_next: bool = False,
    left_indent: int = 0,
    hanging: int = 0,
) -> str:
    ppr = [f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>']
    ppr.append(f'<w:jc w:val="{align}"/>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    if left_indent or hanging:
        ind = f'w:left="{left_indent}"' + (f' w:hanging="{hanging}"' if hanging else "")
        ppr.append(f"<w:ind {ind}/>")
    return f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{runs}</w:p>'


def build_booktabs_table(headers: list[str], alignments: list[str], rows: list[list[str]]) -> str:
    ncols = len(headers)
    total_w = 9792  # 6.8 in (0.85 in L/R margins)
    col_lens = [
        max(len(re.sub(r"<[^>]+>", "", h)), *(len(re.sub(r"<[^>]+>", "", r[i])) if i < len(r) else 1 for r in rows), 5)
        for i, h in enumerate(headers)
    ]
    col_lens = [min(max(c, 5), 32) for c in col_lens]
    s_len = sum(col_lens)
    col_ws = [int(total_w * c / s_len) for c in col_lens]
    col_ws[-1] += total_w - sum(col_ws)

    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_ws)
    tbl_borders = (
        "<w:tblBorders>"
        '<w:top w:val="single" w:sz="12" w:space="0" w:color="111111"/>'
        '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="111111"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tbl_pr = (
        "<w:tblPr>"
        f'<w:tblW w:w="{total_w}" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        f"{tbl_borders}"
        '<w:tblCellMar>'
        '<w:top w:w="45" w:type="dxa"/><w:bottom w:w="45" w:type="dxa"/>'
        '<w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/>'
        "</w:tblCellMar>"
        "</w:tblPr>"
    )

    def make_row(cells: list[str], is_header: bool, is_last: bool) -> str:
        tr_pr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if is_header else "") + "</w:trPr>"
        tcs = []
        for i in range(ncols):
            txt = cells[i] if i < len(cells) else ""
            al = alignments[i] if i < len(alignments) else "left"
            jc = {"left": "left", "right": "right", "center": "center"}.get(al, "left")
            borders = ""
            shd = ""
            if is_header:
                borders = '<w:tcBorders><w:bottom w:val="single" w:sz="6" w:space="0" w:color="222222"/></w:tcBorders>'
                shd = '<w:shd w:val="clear" w:color="auto" w:fill="F3F4F6"/>'
            elif not is_last:
                borders = '<w:tcBorders><w:bottom w:val="single" w:sz="2" w:space="0" w:color="E5E7EB"/></w:tcBorders>'
            tc_pr = f'<w:tcPr><w:tcW w:w="{col_ws[i]}" w:type="dxa"/>{borders}{shd}<w:vAlign w:val="center"/></w:tcPr>'
            runs = inline_runs_xml(txt, base_sz=17, force_bold=is_header)
            para = p_xml(runs, align=jc, before=15, after=15, line=215)
            tcs.append(f"<w:tc>{tc_pr}{para}</w:tc>")
        return f"<w:tr>{tr_pr}{''.join(tcs)}</w:tr>"

    tr_list = [make_row(headers, True, False)]
    for idx, r in enumerate(rows):
        tr_list.append(make_row(r, False, idx == len(rows) - 1))
    return f"<w:tbl>{tbl_pr}<w:tblGrid>{grid}</w:tblGrid>{''.join(tr_list)}</w:tbl>"


def drawing_xml(rid: str, doc_pr_id: int, cx: int, cy: int, name: str) -> str:
    return (
        "<w:r><w:drawing>"
        '<wp:inline distT="0" distB="0" distL="0" distR="0" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:docPr id="{doc_pr_id}" name="{escape(name)}"/>'
        "<wp:cNvGraphicFramePr>"
        '<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/>'
        "</wp:cNvGraphicFramePr>"
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        "<pic:nvPicPr>"
        f'<pic:cNvPr id="{doc_pr_id}" name="{escape(name)}"/>'
        "<pic:cNvPicPr/>"
        "</pic:nvPicPr>"
        "<pic:blipFill>"
        f'<a:blip r:embed="{rid}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>'
        "<a:stretch><a:fillRect/></a:stretch>"
        "</pic:blipFill>"
        "<pic:spPr>"
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        "</pic:spPr>"
        "</pic:pic>"
        "</a:graphicData>"
        "</a:graphic>"
        "</wp:inline>"
        "</w:drawing></w:r>"
    )


def parse_markdown_to_ooxml(md_text: str) -> tuple[str, list[tuple[str, Path]]]:
    lines = md_text.splitlines()
    blocks: list[str] = []
    media: list[tuple[str, Path]] = []
    img_counter = 0
    in_refs = False
    i = 0
    n = len(lines)

    while i < n:
        stripped = lines[i].strip()
        if not stripped or stripped == "---":
            i += 1
            continue

        # Native OMML display equations
        if stripped in ("[[EQ1]]", "[[EQ2]]"):
            blocks.append(get_display_equation(stripped))
            i += 1
            continue

        # Headings (classic black Elsevier manuscript style)
        if stripped.startswith("# "):
            blocks.append(p_xml(inline_runs_xml(stripped[2:].strip(), base_sz=26, force_bold=True, color="000000"), align="center", before=40, after=120, line=280, keep_next=True))
            i += 1
            continue

        if stripped.startswith("## "):
            h2 = stripped[3:].strip()
            in_refs = (h2.lower() == "references")
            blocks.append(p_xml(inline_runs_xml(h2, base_sz=23, force_bold=True, color="000000"), align="left", before=180, after=70, line=264, keep_next=True))
            i += 1
            continue

        if stripped.startswith("### "):
            blocks.append(p_xml(inline_runs_xml(stripped[4:].strip(), base_sz=22, force_bold=True, force_italic=True, color="000000"), align="left", before=140, after=55, line=264, keep_next=True))
            i += 1
            continue

        # Image block: ![caption](rel_path)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            cap, rel = m_img.group(1), m_img.group(2)
            img_path = (MD_PATH.parent / rel).resolve()
            if img_path.exists():
                img_counter += 1
                rid = f"rIdImg{img_counter}"
                media.append((rid, img_path))
                pw, ph = png_dimensions(img_path)
                aspect = ph / pw
                w_in = MAX_IMG_WIDTH_IN
                h_in = w_in * aspect
                if h_in > MAX_IMG_HEIGHT_IN:
                    h_in = MAX_IMG_HEIGHT_IN
                    w_in = h_in / aspect
                cx, cy = int(w_in * EMU_PER_INCH), int(h_in * EMU_PER_INCH)
                blocks.append(p_xml(drawing_xml(rid, 100 + img_counter, cx, cy, img_path.name), align="center", before=100, after=40, line=240, keep_next=True))
                blocks.append(p_xml(inline_runs_xml(cap, base_sz=18, force_italic=True, color="222222"), align="both", before=10, after=120, line=230))
            i += 1
            continue

        # Top-placed table caption (*Table N. ...*)
        if stripped.startswith("*Table ") and stripped.endswith("*"):
            blocks.append(p_xml(inline_runs_xml(stripped[1:-1], base_sz=19, force_italic=True, color="000000"), align="left", before=130, after=45, line=235, keep_next=True))
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            sep_cells = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = ["center" if sc.startswith(":") and sc.endswith(":") else ("right" if sc.endswith(":") else "left") for sc in sep_cells]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            blocks.append(build_booktabs_table(headers, aligns, rows))
            # Add gentle spacing paragraph after table unless a note immediately follows
            if i < n and not lines[i].strip():
                i += 1
            if i < n and lines[i].strip().startswith("*Note:"):
                note = lines[i].strip().lstrip("*")
                blocks.append(p_xml(inline_runs_xml(note, base_sz=17, force_italic=True, color="333333"), align="both", before=35, after=110, line=220))
                i += 1
            else:
                blocks.append(p_xml("", align="left", before=0, after=60, line=120))
            continue

        # Bullet / Reference item
        m_bul = re.match(r"^(\-|\*)\s+(.*)$", stripped)
        if m_bul:
            content = m_bul.group(2)
            if in_refs:
                blocks.append(p_xml(inline_runs_xml(content, base_sz=18), align="both", before=10, after=45, line=225, left_indent=360, hanging=360))
            else:
                blocks.append(p_xml(inline_runs_xml("•  " + content, base_sz=21), align="both", before=15, after=50, line=252, left_indent=360, hanging=200))
            i += 1
            continue

        # Standard paragraph (preserve manual two-space line breaks as separate lines in author/address blocks)
        para_lines = [stripped]
        i += 1
        is_meta_block = stripped.startswith(("<sup>", "**Abdulrazak", "December ", "The Editors", "Sincerely,", "Abdulrazak Yahuza", "Co-authors:"))
        while i < n:
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", "|", "![", "- ", "* ", "---", "[[EQ", "*Table ")):
                break
            if is_meta_block or lines[i - 1].endswith("  "):
                break
            para_lines.append(nxt)
            i += 1
        para_text = " ".join(para_lines)
        align = "center" if (
            para_text.startswith("**Abdulrazak Yahuza")
            or para_text.startswith("<sup>")
        ) else "both"
        after_sp = 35 if (para_text.startswith("<sup>") or is_meta_block) else 90
        blocks.append(p_xml(inline_runs_xml(para_text, base_sz=22), align=align, before=0, after=after_sp, line=264))

    return "".join(blocks), media


def write_docx(
    body_xml: str,
    media: list[tuple[str, Path]],
    out_path: Path,
    line_numbers: bool = True,
    header_text: str = "Cloud-Native Multi-Sensor Assessment of Dam-Failure Flood Cascades",
) -> None:
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
        '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    doc_rels_items = [
        '<Relationship Id="rIdHdr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>',
        '<Relationship Id="rIdFtr1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>',
    ]
    for rid, img_path in media:
        doc_rels_items.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{img_path.name}"/>'
        )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(doc_rels_items)
        + "</Relationships>"
    )
    header_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:pPr><w:jc w:val="right"/></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="17"/><w:i/><w:color w:val="666666"/></w:rPr>'
        f"<w:t>{header_text}</w:t>"
        "</w:r></w:p></w:hdr>"
    )
    footer_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="18"/><w:color w:val="444444"/></w:rPr>'
        '<w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        '<w:r><w:t>1</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        "</w:p></w:ftr>"
    )

    ln_xml = '<w:lnNumType w:countBy="1" w:restart="continuous"/>' if line_numbers else ""
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        f"{OMML_NS}>"
        "<w:body>"
        f"{body_xml}"
        "<w:sectPr>"
        '<w:headerReference w:type="default" r:id="rIdHdr1"/>'
        '<w:footerReference w:type="default" r:id="rIdFtr1"/>'
        '<w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1080" w:right="1224" w:bottom="1080" w:left="1224" w:header="640" w:footer="640" w:gutter="0"/>'
        f"{ln_xml}"
        "</w:sectPr>"
        "</w:body></w:document>"
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/header1.xml", header_xml)
        zf.writestr("word/footer1.xml", footer_xml)
        for _, img_path in media:
            zf.write(img_path, arcname=f"word/media/{img_path.name}")


def main() -> int:
    md_text = MD_PATH.read_text(encoding="utf-8")
    body_xml, media = parse_markdown_to_ooxml(md_text)
    write_docx(body_xml, media, OUT_DOCX, line_numbers=True)
    print(f"[OK] Built {OUT_DOCX.relative_to(ROOT)} ({OUT_DOCX.stat().st_size/1e6:.2f} MB, {len(media)} figures, native OMML equations)")

    if HIGHLIGHTS_MD.exists():
        hl_text = HIGHLIGHTS_MD.read_text(encoding="utf-8")
        for line in hl_text.splitlines():
            if line.strip().startswith("- "):
                bullet = line.strip()[2:].strip()
                if len(bullet) > 85:
                    raise ValueError(f"Highlight exceeds 85-char limit ({len(bullet)}): {bullet}")
        hl_body, hl_media = parse_markdown_to_ooxml(hl_text)
        write_docx(hl_body, hl_media, HIGHLIGHTS_DOCX, line_numbers=False, header_text="Highlights")
        print(f"[OK] Built {HIGHLIGHTS_DOCX.relative_to(ROOT)}")

    if COVER_MD.exists():
        cv_text = COVER_MD.read_text(encoding="utf-8")
        cv_body, cv_media = parse_markdown_to_ooxml(cv_text)
        write_docx(cv_body, cv_media, COVER_DOCX, line_numbers=False, header_text="Cover Letter")
        print(f"[OK] Built {COVER_DOCX.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
