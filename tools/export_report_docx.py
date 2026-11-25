"""tools/export_report_docx.py — Chuyển đổi báo cáo Markdown sang Word (.docx) chuẩn học thuật Việt Nam.

Đọc:  docs/BaoCao_BTL_KhaiPhaDuLieu_RAG.md
Xuất: docs/BaoCao_BTL_KhaiPhaDuLieu_RAG.docx

Tính năng định dạng chuẩn BTL Đại học:
  - Khổ A4, lề chuẩn (Trái 3.0cm, Phải 2.0cm, Trên/Dưới 2.5cm), font Times New Roman 13pt.
  - Trang bìa riêng có khung viền, Quốc hiệu, tên đề tài và bảng thông tin nhóm.
  - Header đề tài + Đánh số trang tự động ở Footer (ẩn trên trang bìa).
  - Bảng Markdown chuyển thành bảng Word có tiêu đề nền xanh navy + xen kẽ màu hàng.
  - Nhúng trực tiếp toàn bộ 5 biểu đồ PNG thật từ assets/charts/ kèm chú thích căn giữa.
  - Định dạng rõ hộp Callout / Prompt AI render ảnh và hộp mã nguồn / Mermaid (font Consolas).
  - Làm đẹp các biểu thức toán học LaTeX cơ bản sang ký hiệu Unicode chuẩn đọc mượt trong Word.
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

COLOR_NAVY = RGBColor(0x0D, 0x47, 0xA1)
COLOR_BLUE = RGBColor(0x15, 0x65, 0xC0)
COLOR_DARK = RGBColor(0x1F, 0x29, 0x37)
COLOR_MUTED = RGBColor(0x55, 0x55, 0x55)


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_paragraph_shading(paragraph, fill_hex: str, border_left_hex: str = "") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    pPr.append(shd)
    if border_left_hex:
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="18" w:space="8" w:color="{border_left_hex}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="4" w:color="D0D7DE"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="4" w:color="D0D7DE"/>'
            f'<w:right w:val="single" w:sz="4" w:space="8" w:color="D0D7DE"/>'
            f"</w:pBdr>"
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
    """Thay thế \\frac{num}{den} hỗ trợ ngoặc nhọn lồng nhau ở bất kỳ độ sâu nào."""
    while r"\frac{" in s:
        idx = s.find(r"\frac{")
        # Đọc nhóm tử số { ... }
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
    """Chuyển các ký hiệu LaTeX thông dụng sang ký hiệu Toán học Unicode dễ đọc trong Word."""
    s = text
    # Xử lý link Markdown [label](url) -> label
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    # Bỏ $$ bao công thức
    s = s.replace("$$", "")
    # Thay thế chuỗi dài TRƯỚC chuỗi ngắn (tránh \le cắt nhầm \left)
    replacements = [
        (r"\leftrightarrow", "↔"),
        (r"\rightarrow", "→"),
        (r"\mathbb{R}", "ℝ"),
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
        (r"\|", "‖"),
        (r"\;", " "),
        (r"\,", " "),
        (r"\{", "{"),
        (r"\}", "}"),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    # \text{...}, \mathbf{...}, \mathcal{...}, \vec{...}
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathcal\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\vec\{([^}]*)\}", r"\1⃗", s)
    # Thay \frac{...}{...} có ngoặc lồng nhau
    s = _replace_latex_frac(s)
    # Làm đẹp chỉ số trên/dưới LaTeX phổ biến
    s = s.replace("Q^+", "Q⁺").replace("Q^-", "Q⁻").replace("]^T", "]ᵀ")
    s = re.sub(r"ℝ\^\{([^{}]+)\}", r"ℝ^(\1)", s)
    s = re.sub(r"∑_\{([^{}]+)\}\^\{([^{}]+)\}", r"∑[\1 → \2]", s)
    s = re.sub(r"∑_\{([^{}]+)\}", r"∑[\1]", s)
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", s)
    # Xóa cặp $ inline còn lại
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
    """Phát runs hỗ trợ lồng `code` bên trong **bold** hoặc *italic*."""
    pos = 0
    for cm in _CODE_SPAN_RE.finditer(text):
        if cm.start() > pos:
            r = paragraph.add_run(text[pos : cm.start()])
            r.bold = bold
            r.italic = italic
            r.font.name = "Times New Roman"
            r.font.size = Pt(base_size)
            r.font.color.rgb = base_color
        code_txt = cm.group(0)[1:-1]
        rc = paragraph.add_run(code_txt)
        rc.bold = bold
        rc.italic = italic
        rc.font.name = "Consolas"
        rc.font.size = Pt(max(9.5, base_size - 1.5))
        rc.font.color.rgb = base_color if base_color == RGBColor(0xFF, 0xFF, 0xFF) else RGBColor(0x0B, 0x53, 0x94)
        pos = cm.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        r.bold = bold
        r.italic = italic
        r.font.name = "Times New Roman"
        r.font.size = Pt(base_size)
        r.font.color.rgb = base_color


def add_formatted_runs(
    paragraph,
    text: str,
    base_size: float = 13.0,
    base_color: RGBColor = COLOR_DARK,
    force_bold: bool = False,
) -> None:
    """Parse **bold**, *italic*, `code` inline (kể cả lồng nhau) và thêm runs vào đoạn văn Word."""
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
    """Tạo trang bìa BTL chuẩn đại học Việt Nam với khung viền trang trọng."""
    # Thêm bảng 1 ô làm khung viền trang bìa
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.0)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="double" w:sz="18" w:space="0" w:color="0D47A1"/>'
        '<w:left w:val="double" w:sz="18" w:space="0" w:color="0D47A1"/>'
        '<w:bottom w:val="double" w:sz="18" w:space="0" w:color="0D47A1"/>'
        '<w:right w:val="double" w:sz="18" w:space="0" w:color="0D47A1"/>'
        "</w:tcBorders>"
    )
    tcPr.append(borders)
    set_cell_margins(cell, top=360, bottom=360, left=360, right=360)

    def _p(text: str, size: float, bold: bool = False, italic: bool = False, color: RGBColor = COLOR_DARK,
           align=WD_ALIGN_PARAGRAPH.CENTER, before: float = 4, after: float = 4):
        p = cell.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.color.rgb = color
        return p

    # Xóa paragraph trống đầu tiên mặc định của ô
    cell.paragraphs[0].text = ""
    cell.paragraphs[0].paragraph_format.space_after = Pt(0)

    _p("BỘ GIÁO DỤC VÀ ĐÀO TẠO", 13, bold=True, before=6, after=2)
    _p("[TÊN TRƯỜNG ĐẠI HỌC / HỌC VIỆN]", 14, bold=True, color=COLOR_NAVY, before=0, after=2)
    _p("KHOA CÔNG NGHỆ THÔNG TIN", 13, bold=True, before=0, after=28)

    _p("BÁO CÁO BÀI TẬP LỚN", 20, bold=True, color=COLOR_NAVY, before=18, after=4)
    _p("HỌC PHẦN: KHAI PHÁ DỮ LIỆU (DATA MINING)", 14, bold=True, color=COLOR_BLUE, before=0, after=24)

    _p("ĐỀ TÀI:", 13, bold=True, before=12, after=6)
    _p(
        "XÂY DỰNG HỆ THỐNG HỖ TRỢ SÀNG LỌC VÀ CHẨN ĐOÁN BỆNH ICD-10\n"
        "BẰNG AI DỰA TRÊN KIẾN TRÚC ADVANCED MODULAR RAG\n"
        "VÀ KHÔNG GIAN VECTOR ĐẶC TRƯNG ĐA TẦNG",
        15.5,
        bold=True,
        color=COLOR_NAVY,
        before=4,
        after=36,
    )

    _p("Giảng viên hướng dẫn:  [Điền họ tên GVHD]", 13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=14, after=6)
    _p("Nhóm thực hiện:            [Điền tên nhóm]", 13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=6)
    _p("Sinh viên thực hiện:     [Họ và tên — Mã sinh viên]", 13, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=4)
    _p("                                       [Họ và tên — Mã sinh viên]", 13, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=4)
    _p("                                       [Họ và tên — Mã sinh viên]", 13, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=48)

    _p("HÀ NỘI – 2026", 13.5, bold=True, color=COLOR_NAVY, before=30, after=6)

    doc.add_page_break()


def render_markdown_table(doc: Document, table_lines: List[str]) -> None:
    """Chuyển bảng Markdown sang bảng Word chuẩn học thuật."""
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
        # Tránh cắt ngang 1 dòng qua 2 trang
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if r_idx == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

        for c_idx in range(n_cols):
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.15

            align_key = alignments[c_idx] if c_idx < len(alignments) else "left"
            if r_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_cell_shading(cell, "0D47A1")
                add_formatted_runs(
                    p,
                    re.sub(r"\*\*|\*", "", val),
                    base_size=11.0,
                    base_color=RGBColor(0xFF, 0xFF, 0xFF),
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
                    set_cell_shading(cell, "F4F7FB")
                add_formatted_runs(p, val, base_size=10.5, base_color=COLOR_DARK)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def convert_md_to_docx(md_path: Path, docx_path: Path) -> Tuple[int, int, int]:
    md_text = md_path.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    doc = Document()

    # Cấu hình khổ A4 & căn lề chuẩn báo cáo Việt Nam
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = True

    # Normal style mặc định
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(13)
    normal_style.font.color.rgb = COLOR_DARK

    # Header & Footer (ẩn ở trang bìa)
    hdr = section.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("BTL Khai phá Dữ liệu — Hệ thống Hỗ trợ Chẩn đoán Bệnh ICD-10 (Advanced Modular RAG)")
    rh.italic = True
    rh.font.name = "Times New Roman"
    rh.font.size = Pt(9.5)
    rh.font.color.rgb = COLOR_MUTED

    ftr = section.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rf1 = ftr.add_run("Trang ")
    rf1.font.name = "Times New Roman"
    rf1.font.size = Pt(10.5)
    rf1.font.color.rgb = COLOR_MUTED
    rf_num = ftr.add_run()
    rf_num.font.name = "Times New Roman"
    rf_num.font.size = Pt(10.5)
    rf_num.font.color.rgb = COLOR_MUTED
    add_page_number_field(rf_num)

    # 1. Trang bìa chuẩn
    add_cover_page(doc)

    # Bỏ qua phần thông tin bìa đầu file MD (đã vẽ thành trang bìa chuẩn)
    start_idx = 0
    for idx, ln in enumerate(lines):
        if ln.strip().startswith("## TÓM TẮT"):
            start_idx = idx
            break

    img_count = 0
    table_count = 0
    i = start_idx
    n = len(lines)
    in_code_block = False
    code_lang = ""
    code_buffer: List[str] = []

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # 1. Xử lý khối code / Mermaid (```)
        if stripped.startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_lang = stripped[3:].strip().lower()
                code_buffer = []
            else:
                in_code_block = False
                label_txt = "SƠ ĐỒ MERMAID (dán vào mermaid.live hoặc render từ Prompt bên dưới):" if code_lang == "mermaid" else f"MÃ NGUỒN ({code_lang or 'code'}):"
                p_lbl = doc.add_paragraph()
                p_lbl.paragraph_format.space_before = Pt(6)
                p_lbl.paragraph_format.space_after = Pt(2)
                rl = p_lbl.add_run(label_txt)
                rl.bold = True
                rl.font.name = "Times New Roman"
                rl.font.size = Pt(10.5)
                rl.font.color.rgb = COLOR_BLUE

                p_code = doc.add_paragraph()
                p_code.paragraph_format.space_before = Pt(0)
                p_code.paragraph_format.space_after = Pt(6)
                p_code.paragraph_format.line_spacing = 1.08
                p_code.paragraph_format.left_indent = Cm(0.4)
                p_code.paragraph_format.right_indent = Cm(0.4)
                set_paragraph_shading(p_code, "F3F6FA", border_left_hex="1565C0")
                rc = p_code.add_run("\n".join(code_buffer))
                rc.font.name = "Consolas"
                rc.font.size = Pt(8.8)
                rc.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
                code_buffer = []
            i += 1
            continue

        if in_code_block:
            code_buffer.append(line)
            i += 1
            continue

        # 2. Dòng trống hoặc đường kẻ ngang ---
        if not stripped or stripped == "---":
            i += 1
            continue

        # 3. Công thức toán học display $$ ... $$
        if stripped.startswith("$$") and stripped.endswith("$$"):
            p_eq = doc.add_paragraph()
            p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_eq.paragraph_format.space_before = Pt(6)
            p_eq.paragraph_format.space_after = Pt(6)
            set_paragraph_shading(p_eq, "F8FAFC")
            r_eq = p_eq.add_run(clean_latex_to_unicode(stripped))
            r_eq.italic = True
            r_eq.bold = True
            r_eq.font.name = "Cambria Math"
            r_eq.font.size = Pt(12.0)
            r_eq.font.color.rgb = COLOR_NAVY
            i += 1
            continue

        # 4. Ảnh Markdown ![caption](path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", stripped)
        if m_img:
            caption, rel_path = m_img.group(1), m_img.group(2)
            abs_img = (md_path.parent / rel_path).resolve()
            if abs_img.exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(8)
                p_img.paragraph_format.space_after = Pt(3)
                p_img.add_run().add_picture(str(abs_img), width=Cm(15.5))
                img_count += 1

                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_before = Pt(0)
                p_cap.paragraph_format.space_after = Pt(8)
                rcap = p_cap.add_run(caption)
                rcap.italic = True
                rcap.font.name = "Times New Roman"
                rcap.font.size = Pt(11.0)
                rcap.font.color.rgb = COLOR_MUTED
            i += 1
            continue

        # 5. Bảng Markdown
        if stripped.startswith("|") and stripped.endswith("|"):
            tbl_lines: List[str] = []
            while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            render_markdown_table(doc, tbl_lines)
            table_count += 1
            continue

        # 6. Blockquote / Callout / Prompt AI Render (> ...)
        if stripped.startswith(">"):
            quote_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_txt = lines[i].strip().lstrip(">").strip()
                if q_txt:
                    quote_lines.append(q_txt)
                i += 1
            full_q = "\n".join(quote_lines)
            p_q = doc.add_paragraph()
            p_q.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_q.paragraph_format.space_before = Pt(5)
            p_q.paragraph_format.space_after = Pt(7)
            p_q.paragraph_format.left_indent = Cm(0.4)
            p_q.paragraph_format.right_indent = Cm(0.4)
            p_q.paragraph_format.line_spacing = 1.2
            is_prompt = "Prompt" in full_q or "🎨" in full_q
            set_paragraph_shading(
                p_q,
                "FFF8E7" if is_prompt else "EEF4FF",
                border_left_hex="E67700" if is_prompt else "1565C0",
            )
            for q_idx, ql in enumerate(quote_lines):
                if q_idx > 0:
                    p_q.add_run("\n")
                add_formatted_runs(p_q, ql, base_size=11.0, base_color=COLOR_DARK)
            continue

        # 7. Headings (#, ##, ###)
        if stripped.startswith("# "):
            heading_txt = re.sub(r"`([^`]+)`", r"\1", clean_latex_to_unicode(stripped[2:].strip()))
            if heading_txt.upper().startswith("CHƯƠNG "):
                doc.add_page_break()
            p_h1 = doc.add_heading(level=1)
            p_h1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_h1.paragraph_format.space_before = Pt(12)
            p_h1.paragraph_format.space_after = Pt(8)
            r = p_h1.add_run(heading_txt)
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(16.0)
            r.font.color.rgb = COLOR_NAVY
            i += 1
            continue

        if stripped.startswith("## "):
            heading_txt = re.sub(r"`([^`]+)`", r"\1", clean_latex_to_unicode(stripped[3:].strip()))
            p_h2 = doc.add_heading(level=2)
            p_h2.paragraph_format.space_before = Pt(11)
            p_h2.paragraph_format.space_after = Pt(5)
            r = p_h2.add_run(heading_txt)
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(14.0)
            r.font.color.rgb = COLOR_BLUE
            i += 1
            continue

        if stripped.startswith("### "):
            heading_txt = re.sub(r"`([^`]+)`", r"\1", clean_latex_to_unicode(stripped[4:].strip()))
            p_h3 = doc.add_heading(level=3)
            p_h3.paragraph_format.space_before = Pt(8)
            p_h3.paragraph_format.space_after = Pt(4)
            r = p_h3.add_run(heading_txt)
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(13.0)
            r.font.color.rgb = COLOR_DARK
            i += 1
            continue

        # 8. Danh sách gạch đầu dòng (- / *) hoặc số thứ tự (1. )
        m_ul = re.match(r"^(\s*)[-*]\s+(.+)$", line)
        m_ol = re.match(r"^(\s*)(\d+)\.\s+(.+)$", line)
        if m_ul:
            indent_spaces = len(m_ul.group(1))
            content = m_ul.group(2).strip()
            p_li = doc.add_paragraph(style="List Bullet")
            p_li.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p_li.paragraph_format.space_before = Pt(2)
            p_li.paragraph_format.space_after = Pt(3)
            p_li.paragraph_format.line_spacing = 1.25
            if indent_spaces >= 2:
                p_li.paragraph_format.left_indent = Cm(1.3)
            add_formatted_runs(p_li, content, base_size=13.0)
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
            p_ol.paragraph_format.line_spacing = 1.25
            rn = p_ol.add_run(f"{num_str}. ")
            rn.bold = True
            rn.font.name = "Times New Roman"
            rn.font.size = Pt(13.0)
            add_formatted_runs(p_ol, content, base_size=13.0)
            i += 1
            continue

        # 9. Đoạn văn bản thông thường
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.3
        add_formatted_runs(p, stripped, base_size=13.0)
        i += 1

    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(docx_path))
    return len(doc.paragraphs), table_count, img_count


if __name__ == "__main__":
    p_cnt, t_cnt, i_cnt = convert_md_to_docx(INPUT_MD, OUTPUT_DOCX)
    size_kb = os.path.getsize(OUTPUT_DOCX) / 1024.0
    print(f"[SUCCESS] Đã xuất: {OUTPUT_DOCX} ({size_kb:.1f} KB)")
    print(f"          Paragraphs={p_cnt} | Tables={t_cnt} | Embedded PNG Charts={i_cnt}")
