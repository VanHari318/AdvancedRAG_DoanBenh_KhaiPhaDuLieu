import os
import re
import docx
from docx.oxml.ns import qn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCX_FILE = os.path.join(BASE_DIR, "BTL_Nhom4_final.docx")
ASSETS_DIR = "assets"  # Đường dẫn tương đối dùng trong Markdown
OUTPUT_MD = os.path.join(BASE_DIR, "BTL_Nhom4_final_full.md")

doc = docx.Document(DOCX_FILE)
md_lines = []

for block in doc.element.body:
    # 1. Xử lý đoạn văn (Paragraph)
    if block.tag.endswith('p'):
        p = docx.text.paragraph.Paragraph(block, doc)
        
        # Tìm chính xác file ảnh gắn với đoạn văn này qua Relationships
        blips = block.xpath('.//a:blip')
        for blip in blips:
            rId = blip.get(qn('r:embed'))
            if rId and rId in doc.part.rels:
                rel = doc.part.rels[rId]
                target_img = os.path.basename(rel.target_ref)
                md_lines.append(f"\n![{target_img}]({ASSETS_DIR}/{target_img})\n")
        
        text = p.text.strip()
        if not text:
            continue
            
        style = p.style.name.lower()
        if 'heading 1' in style:
            md_lines.append(f"\n# {text}\n")
        elif 'heading 2' in style:
            md_lines.append(f"\n## {text}\n")
        elif 'heading 3' in style:
            md_lines.append(f"\n### {text}\n")
        else:
            md_lines.append(f"{text}\n")
            
    # 2. Xử lý bảng biểu (Table)
    elif block.tag.endswith('tbl'):
        table = docx.table.Table(block, doc)
        rows_data = []
        for row in table.rows:
            rows_data.append([cell.text.replace('\n', ' ').strip() for cell in row.cells])
        if rows_data:
            md_lines.append("\n| " + " | ".join(rows_data[0]) + " |")
            md_lines.append("| " + " | ".join(['---'] * len(rows_data[0])) + " |")
            for r in rows_data[1:]:
                md_lines.append("| " + " | ".join(r) + " |")
            md_lines.append("\n")

with open(OUTPUT_MD, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))

print(f"Hoàn tất! Đã map ảnh theo đúng liên kết gốc của file Word vào: {OUTPUT_MD}")