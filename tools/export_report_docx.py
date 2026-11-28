"""tools/export_report_docx.py — Xuất báo cáo Markdown sang Word (.docx) chuẩn học thuật tối giản.

Đọc:  docs/BaoCao_BTL_KhaiPhaDuLieu_RAG.md
Xuất: docs/BaoCao_BTL_KhaiPhaDuLieu_RAG.docx

Quy chuẩn định dạng nghiêm ngặt:
  - TUYỆT ĐỐI KHÔNG EMOJI (lọc tự động 100%).
  - CHỈ SỬ DỤNG ĐÚNG 2 FONT DUY NHẤT:
      + Times New Roman (13pt văn bản chính, 11pt bảng, 12pt chú thích & công thức)
      + Consolas (11pt văn bản chính, 9.5pt trong bảng) chỉ cho mã nguồn, định danh kỹ thuật và điểm nhấn thuật ngữ.
  - Không gạch chân, không lạm dụng màu sắc hay Rich Text Controls rườm rà.
  - Khổ A4, lề chuẩn báo cáo đại học Việt Nam (Trái 3.0cm, Phải 2.0cm, Trên/Dưới 2.5cm).
  - Nhúng trực tiếp 12 hình ảnh 300 DPI (7 sơ đồ + 5 biểu đồ) và đóng khung ghi chú rõ ràng tại từng vị trí cần tự chụp chèn ảnh code / ảnh giao diện.
"""

import os
import re
import sys
from pathlib import Path
from typing import List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_MD = PROJECT_ROOT / "docs" / "BaoCao_BTL_KhaiPhaDuLieu_RAG.md"
OUTPUT_DOCX = PROJECT_ROOT / "docs" / "BaoCao_BTL_KhaiPhaDuLieu_RAG.docx"

FONT_BODY = "Times New Roman"
FONT_CODE = "Consolas"

COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_INK = RGBColor(0x1A, 0x1A, 0x1A)
COLOR_MUTED = RGBColor(0x4B, 0x55, 0x63)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEADER_FILL_HEX = "1E3A5F"  # Xanh mực đậm trang nhã cho tiêu đề bảng

_EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")


def strip_emojis(text: str) -> str:
    """Loại bỏ tuyệt đối mọi ký tự emoji để đảm bảo văn phong học thuật."""
    cleaned = _EMOJI_RE.sub("", text)
    return re.sub(r" {2,}", " ", cleaned)


def set_run_font(
    run,
    font_name: str,
    size_pt: float,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = COLOR_BLACK,
) -> None:
    """Ép cứng font trên cả 4 khe XML (ascii, hAnsi, cs, eastAsia) để Word không tự đổi sang Calibri."""
    run.bold = bold
    run.italic = italic
    run.underline = False
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)


def configure_base_styles(doc: Document) -> None:
    """Chuẩn hóa toàn bộ style mặc định của tài liệu về Times New Roman thuần nhất."""
    for style_name, size_pt in [("Normal", 13), ("List Bullet", 13)]:
        if style_name in doc.styles:
            st = doc.styles[style_name]
            st.font.name = FONT_BODY
            st.font.size = Pt(size_pt)
            st.font.color.rgb = COLOR_BLACK
            rPr = st.element.get_or_add_rPr()
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is None:
                rFonts = OxmlElement("w:rFonts")
                rPr.insert(0, rFonts)
            for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rFonts.set(qn(attr), FONT_BODY)


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=75, bottom=75, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_placeholder_box(paragraph) -> None:
    """Khung nét đứt tối giản cho vị trí ghi chú chèn ảnh chụp màn hình / ảnh code."""
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F7F7F7"/>')
    pPr.append(shd)
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        '<w:top w:val="dashed" w:sz="6" w:space="6" w:color="6B7280"/>'
        '<w:bottom w:val="dashed" w:sz="6" w:space="6" w:color="6B7280"/>'
        '<w:left w:val="dashed" w:sz="6" w:space="10" w:color="6B7280"/>'
        '<w:right w:val="dashed" w:sz="6" w:space="10" w:color="6B7280"/>'
        "</w:pBdr>"
    )
    pPr.append(pBdr)


def add_page_number_field(run) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def _replace_latex_frac(s: str) -> str:
    """Thay thế \\frac{num}{den} hỗ trợ ngoặc nhọn lồng nhau."""
    while r"\frac{" in s:
        idx = s.find(r"\frac{")
        i = idx + len(r"\frac")
        groups = []
        ok = True
        for _ in range(2):
            if i >= len(s) or s[i] != "{":
                ok = False
                break
            depth = 0
            start = i + 1
            while i < len(s):
                if s[i] == "{":
                    depth += 1
                elif s[i] == "}":
                    depth -= 1
                    if depth == 0:
                        groups.append(s[start:i])
                        i += 1
                        break
                i += 1
            else:
                ok = False
                break
        if not ok or len(groups) != 2:
            break
        num, den = groups[0].strip(), groups[1].strip()
        s = s[:idx] + f"({num}) / ({den})" + s[i:]
    return s


def clean_latex_to_unicode(text: str) -> str:
    """Chuyển ký hiệu LaTeX sang Unicode sạch, đồng thời xóa sạch emoji."""
    s = strip_emojis(text)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.replace("$$", "")
    replacements = [
        (r"\leftrightarrow", "↔"),
        (r"\rightarrow", "→"),
        (r"\mathbb{R}", "R"),
        (r"\approx", "≈"),
        (r"\times", "×"),
        (r"\cdot", "·"),
        (r"\left(", "("),
        (r"\right)", ")"),
        (r"\Big(", "("),
        (r"\Big)", ")"),
        (r"\quad", "   "),
        (r"\dots", "…"),
        (r"\sum", "∑"),
        (r"\cap", "∩"),
        (r"\max", "max"),
        (r"\min", "min"),
        (r"\Phi", "Φ"),
        (r"\ln", "ln"),
        (r"\ge", "≥"),
        (r"\le", "≤"),
        (r"\in", "∈"),
        (r"\%", "%"),
        (r"\|", "||"),
        (r"\;", " "),
        (r"\,", " "),
        (r"\{", "{"),
        (r"\}", "}"),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathcal\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\vec\{([^}]*)\}", r"\1", s)
    s = _replace_latex_frac(s)
    s = s.replace("Q^+", "Q+").replace("Q^-", "Q-").replace("]^T", "]^T")
    s = re.sub(r"∑_\{([^{}]+)\}\^\{([^{}]+)\}", r"∑[\1 → \2]", s)
    s = re.sub(r"∑_\{([^{}]+)\}", r"∑[\1]", s)
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", s)
    s = re.sub(r"\$([^$]+)\$", r"\1", s)
    return s


_INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
_CODE_SPAN_RE = re.compile(r"(`[^`]+`)")


def _emit_styled_text(
    paragraph,
    text: str,
    base_size: float,
    base_color: RGBColor,
    bold: bool = False,
    italic: bool = False,
) -> None:
    """Phát runs đúng chuẩn 2 font: Times New Roman đứng cho chữ thường, Consolas in nghiêng cho điểm nhấn thuật ngữ/mã trong `...`."""
    pos = 0
    for cm in _CODE_SPAN_RE.finditer(text):
        if cm.start() > pos:
            r = paragraph.add_run(text[pos : cm.start()])
            set_run_font(r, FONT_BODY, base_size, bold=bold, italic=italic, color=base_color)
        code_txt = cm.group(0)[1:-1]
        rc = paragraph.add_run(code_txt)
        code_size = max(10.0, base_size - 1.5)
        # In nghiêng kẹp với Consolas để làm nổi bật rõ ràng trên nền Times New Roman đứng thẳng
        set_run_font(rc, FONT_CODE, code_size, bold=bold, italic=True, color=base_color)
        pos = cm.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        set_run_font(r, FONT_BODY, base_size, bold=bold, italic=italic, color=base_color)


def add_formatted_runs(
    paragraph,
    text: str,
    base_size: float = 13.0,
    base_color: RGBColor = COLOR_BLACK,
    force_bold: bool = False,
) -> None:
    """Parse **bold**, *italic*, `Consolas` tối giản, giữ nhất quán 2 font."""
    cleaned = clean_latex_to_unicode(text)
    pos = 0
    for m in _INLINE_TOKEN_RE.finditer(cleaned):
        if m.start() > pos:
            _emit_styled_text(paragraph, cleaned[pos : m.start()], base_size, base_color, bold=force_bold)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            _emit_styled_text(paragraph, tok[2:-2], base_size, base_color, bold=True)
        elif tok.startswith("*") and tok.endswith("*"):
            _emit_styled_text(paragraph, tok[1:-1], base_size, base_color, bold=force_bold, italic=True)
        elif tok.startswith("`") and tok.endswith("`"):
            _emit_styled_text(paragraph, tok, base_size, base_color, bold=force_bold)
        pos = m.end()
    if pos < len(cleaned):
        _emit_styled_text(paragraph, cleaned[pos:], base_size, base_color, bold=force_bold)


def add_cover_page(doc: Document) -> None:
    """Trang bìa chuẩn báo cáo đại học Việt Nam: Times New Roman thuần, khung viền đôi đơn sắc."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.0)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="double" w:sz="16" w:space="0" w:color="1E3A5F"/>'
        '<w:left w:val="double" w:sz="16" w:space="0" w:color="1E3A5F"/>'
        '<w:bottom w:val="double" w:sz="16" w:space="0" w:color="1E3A5F"/>'
        '<w:right w:val="double" w:sz="16" w:space="0" w:color="1E3A5F"/>'
        "</w:tcBorders>"
    )
    tcPr.append(borders)
    set_cell_margins(cell, top=360, bottom=360, left=360, right=360)

    def _p(text: str, size: float, bold: bool = False, align=WD_ALIGN_PARAGRAPH.CENTER, before: float = 4, after: float = 4):
        p = cell.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        set_run_font(r, FONT_BODY, size, bold=bold, italic=False, color=COLOR_BLACK)
        return p

    cell.paragraphs[0].text = ""
    cell.paragraphs[0].paragraph_format.space_after = Pt(0)

    _p("BỘ GIÁO DỤC VÀ ĐÀO TẠO", 13, bold=True, before=8, after=2)
    _p("[TÊN TRƯỜNG ĐẠI HỌC / HỌC VIỆN]", 14, bold=True, before=0, after=2)
    _p("KHOA CÔNG NGHỆ THÔNG TIN", 13, bold=True, before=0, after=30)

    _p("BÁO CÁO BÀI TẬP LỚN", 20, bold=True, before=18, after=4)
    _p("HỌC PHẦN: KHAI PHÁ DỮ LIỆU (DATA MINING)", 14, bold=True, before=0, after=24)

    _p("ĐỀ TÀI:", 13, bold=True, before=10, after=6)
    _p(
        "XÂY DỰNG HỆ THỐNG HỖ TRỢ SÀNG LỌC VÀ CHẨN ĐOÁN BỆNH ICD-10\n"
        "BẰNG AI DỰA TRÊN KIẾN TRÚC ADVANCED MODULAR RAG\n"
        "VÀ KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG",
        15,
        bold=True,
        before=4,
        after=38,
    )

    _p("Giảng viên hướng dẫn:   [Điền họ tên GVHD]", 13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=12, after=6)
    _p("Nhóm thực hiện:             [Điền tên nhóm]", 13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=6)
    _p("Sinh viên thực hiện:      [Họ và tên — Mã sinh viên]", 13, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=4)
    _p("                                       [Họ và tên — Mã sinh viên]", 13, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=4)
    _p("                                       [Họ và tên — Mã sinh viên]", 13, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=50)

    _p("HÀ NỘI – 2026", 13.5, bold=True, before=28, after=6)
    doc.add_page_break()


def render_markdown_table(doc: Document, table_lines: List[str]) -> None:
    """Chuyển bảng Markdown sang bảng Word học thuật gọn gàng (Times New Roman + Consolas)."""
    parsed_rows: List[List[str]] = []
    alignments: List[str] = []

    for idx, line in enumerate(table_lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if idx == 1 and all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in cells):
            for c in cells:
                c_s = c.replace(" ", "")
                if c_s.startswith(":") and c_s.endswith(":"):
                    alignments.append("center")
                elif c_s.endswith(":"):
                    alignments.append("right")
                else:
                    alignments.append("left")
            continue
        parsed_rows.append(cells)

    if not parsed_rows:
        return

    n_cols = max(len(r) for r in parsed_rows)
    table = doc.add_table(rows=len(parsed_rows), cols=n_cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for r_idx, row_vals in enumerate(parsed_rows):
        row = table.rows[r_idx]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if r_idx == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

        for c_idx in range(n_cols):
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=65, bottom=65, left=95, right=95)
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.15

            align_key = alignments[c_idx] if c_idx < len(alignments) else "left"
            if r_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_cell_shading(cell, HEADER_FILL_HEX)
                add_formatted_runs(
                    p,
                    re.sub(r"\*\*|\*", "", val),
                    base_size=11.0,
                    base_color=COLOR_WHITE,
                    force_bold=True,
                )
            else:
                if align_key == "right":
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                elif align_key == "center":
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                if r_idx % 2 == 0:
                    set_cell_shading(cell, "F8F9FA")
                add_formatted_runs(p, val, base_size=11.0, base_color=COLOR_BLACK)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def convert_md_to_docx(md_path: Path, docx_path: Path) -> Tuple[int, int, int, int]:
    md_text = md_path.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    doc = Document()
    configure_base_styles(doc)

    # Khổ A4 và căn lề chuẩn báo cáo đại học Việt Nam
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = True

    # Header và Footer tối giản (Times New Roman)
    hdr = section.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("Báo cáo BTL Khai phá Dữ liệu — Hệ thống Hỗ trợ Chẩn đoán Bệnh ICD-10 (Advanced Modular RAG)")
    set_run_font(rh, FONT_BODY, 10.0, bold=False, italic=True, color=COLOR_MUTED)

    ftr = section.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rf1 = ftr.add_run("Trang ")
    set_run_font(rf1, FONT_BODY, 10.5, bold=False, italic=False, color=COLOR_MUTED)
    rf_num = ftr.add_run()
    set_run_font(rf_num, FONT_BODY, 10.5, bold=False, italic=False, color=COLOR_MUTED)
    add_page_number_field(rf_num)

    # 1. Trang bìa chuẩn
    add_cover_page(doc)

    # Bỏ phần thông tin bìa đầu file MD
    start_idx = 0
    for idx, ln in enumerate(lines):
        if ln.strip().startswith("## TÓM TẮT"):
            start_idx = idx
            break

    img_count = 0
    table_count = 0
    placeholder_count = 0
    i = start_idx
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Công thức toán học display $$ ... $$ -> Times New Roman nghiêng, căn giữa, không khung màu
        if stripped.startswith("$$") and stripped.endswith("$$"):
            p_eq = doc.add_paragraph()
            p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_eq.paragraph_format.space_before = Pt(6)
            p_eq.paragraph_format.space_after = Pt(6)
            r_eq = p_eq.add_run(clean_latex_to_unicode(stripped))
            set_run_font(r_eq, FONT_BODY, 12.5, bold=False, italic=True, color=COLOR_BLACK)
            i += 1
            continue

        # Ảnh Markdown ![caption](path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", stripped)
        if m_img:
            caption, rel_path = strip_emojis(m_img.group(1)), m_img.group(2)
            abs_img = (md_path.parent / rel_path).resolve()
            if abs_img.exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(8)
                p_img.paragraph_format.space_after = Pt(3)
                p_img.paragraph_format.keep_with_next = True
                p_img.add_run().add_picture(str(abs_img), width=Cm(15.5))
                img_count += 1

                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_before = Pt(0)
                p_cap.paragraph_format.space_after = Pt(10)
                rcap = p_cap.add_run(caption)
                set_run_font(rcap, FONT_BODY, 12.0, bold=False, italic=True, color=COLOR_INK)
            i += 1
            continue

        # Bảng Markdown
        if stripped.startswith("|") and stripped.endswith("|"):
            tbl_lines: List[str] = []
            while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            render_markdown_table(doc, tbl_lines)
            table_count += 1
            continue

        # Khung ghi chú vị trí chèn ảnh (> [VỊ TRÍ CHÈN ẢNH ...])
        if stripped.startswith(">"):
            quote_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_txt = lines[i].strip().lstrip(">").strip()
                if q_txt:
                    quote_lines.append(q_txt)
                i += 1
            p_q = doc.add_paragraph()
            p_q.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_q.paragraph_format.space_before = Pt(6)
            p_q.paragraph_format.space_after = Pt(8)
            p_q.paragraph_format.left_indent = Cm(0.5)
            p_q.paragraph_format.right_indent = Cm(0.5)
            p_q.paragraph_format.line_spacing = 1.2
            set_placeholder_box(p_q)
            if any("VỊ TRÍ CHÈN ẢNH" in q for q in quote_lines):
                placeholder_count += 1
            for q_idx, ql in enumerate(quote_lines):
                if q_idx > 0:
                    p_q.add_run("\n")
                if ql.startswith("Mã LaTeX:"):
                    lbl_run = p_q.add_run("Mã LaTeX: ")
                    set_run_font(lbl_run, FONT_BODY, 11.5, bold=True, italic=False, color=COLOR_INK)
                    raw_tex = strip_emojis(ql[len("Mã LaTeX:") :].strip())
                    tex_run = p_q.add_run(raw_tex)
                    set_run_font(tex_run, FONT_CODE, 10.0, bold=False, italic=True, color=COLOR_INK)
                else:
                    add_formatted_runs(
                        p_q,
                        ql,
                        base_size=11.5,
                        base_color=COLOR_INK,
                        force_bold=(q_idx == 0 and "VỊ TRÍ CHÈN ẢNH" in ql),
                    )
            continue

        # Tiêu đề Chương / Mục (#, ##, ###) — dùng paragraph trực tiếp để kiểm soát tuyệt đối Times New Roman
        if stripped.startswith("# "):
            heading_txt = clean_latex_to_unicode(stripped[2:].strip())
            if heading_txt.upper().startswith("CHƯƠNG "):
                doc.add_page_break()
            p_h1 = doc.add_paragraph()
            p_h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_h1.paragraph_format.space_before = Pt(12)
            p_h1.paragraph_format.space_after = Pt(10)
            p_h1.paragraph_format.keep_with_next = True
            add_formatted_runs(p_h1, heading_txt, base_size=15.0, base_color=COLOR_BLACK, force_bold=True)
            i += 1
            continue

        if stripped.startswith("## "):
            heading_txt = clean_latex_to_unicode(stripped[3:].strip())
            p_h2 = doc.add_paragraph()
            p_h2.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_h2.paragraph_format.space_before = Pt(12)
            p_h2.paragraph_format.space_after = Pt(6)
            p_h2.paragraph_format.keep_with_next = True
            add_formatted_runs(p_h2, heading_txt, base_size=14.0, base_color=COLOR_BLACK, force_bold=True)
            i += 1
            continue

        if stripped.startswith("### "):
            heading_txt = clean_latex_to_unicode(stripped[4:].strip())
            p_h3 = doc.add_paragraph()
            p_h3.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_h3.paragraph_format.space_before = Pt(9)
            p_h3.paragraph_format.space_after = Pt(4)
            p_h3.paragraph_format.keep_with_next = True
            add_formatted_runs(p_h3, heading_txt, base_size=13.0, base_color=COLOR_BLACK, force_bold=True)
            i += 1
            continue

        # Danh sách gạch đầu dòng (- / *) hoặc đánh số (1. )
        m_ul = re.match(r"^(\s*)[-*]\s+(.+)$", line)
        m_ol = re.match(r"^(\s*)(\d+)\.\s+(.+)$", line)
        if m_ul:
            indent_spaces = len(m_ul.group(1))
            content = m_ul.group(2).strip()
            p_li = doc.add_paragraph()
            p_li.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p_li.paragraph_format.left_indent = Cm(1.3 if indent_spaces >= 2 else 0.75)
            p_li.paragraph_format.first_line_indent = Cm(-0.4)
            p_li.paragraph_format.space_before = Pt(2)
            p_li.paragraph_format.space_after = Pt(3)
            p_li.paragraph_format.line_spacing = 1.3
            rb = p_li.add_run("- " if indent_spaces >= 2 else "• ")
            set_run_font(rb, FONT_BODY, 13.0, bold=False, italic=False, color=COLOR_BLACK)
            add_formatted_runs(p_li, content, base_size=13.0, base_color=COLOR_BLACK)
            i += 1
            continue

        if m_ol:
            num_str, content = m_ol.group(2), m_ol.group(3).strip()
            p_ol = doc.add_paragraph()
            p_ol.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p_ol.paragraph_format.left_indent = Cm(0.75)
            p_ol.paragraph_format.first_line_indent = Cm(-0.5)
            p_ol.paragraph_format.space_before = Pt(2)
            p_ol.paragraph_format.space_after = Pt(3)
            p_ol.paragraph_format.line_spacing = 1.3
            rn = p_ol.add_run(f"{num_str}. ")
            set_run_font(rn, FONT_BODY, 13.0, bold=True, italic=False, color=COLOR_BLACK)
            add_formatted_runs(p_ol, content, base_size=13.0, base_color=COLOR_BLACK)
            i += 1
            continue

        # Đoạn văn thông thường (tiêu đề bảng căn trái/giữ dính với bảng)
        p = doc.add_paragraph()
        is_table_title = stripped.startswith("**Bảng ")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if is_table_title else WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(8 if is_table_title else 2)
        p.paragraph_format.space_after = Pt(4 if is_table_title else 5)
        p.paragraph_format.line_spacing = 1.3
        if is_table_title:
            p.paragraph_format.keep_with_next = True
        add_formatted_runs(p, stripped, base_size=13.0, base_color=COLOR_BLACK)
        i += 1

    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(docx_path))
    return len(doc.paragraphs), table_count, img_count, placeholder_count


if __name__ == "__main__":
    p_cnt, t_cnt, i_cnt, ph_cnt = convert_md_to_docx(INPUT_MD, OUTPUT_DOCX)
    size_kb = os.path.getsize(OUTPUT_DOCX) / 1024.0
    print(f"[SUCCESS] Đã xuất: {OUTPUT_DOCX} ({size_kb:.1f} KB)")
    print(
        f"          Paragraphs={p_cnt} | Tables={t_cnt} | Embedded PNGs={i_cnt} | Photo Placeholders={ph_cnt}"
    )
