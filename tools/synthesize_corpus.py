"""
tools/synthesize_corpus.py
Script ETL: Chuyển đổi dữ liệu bảng ICD-10 và quan hệ triệu chứng thành kho tri thức bệnh học Markdown có cấu trúc chuẩn cho hệ thống RAG.
"""

import os
import sys
import csv
import json
import re
from pathlib import Path
from collections import defaultdict

# Đảm bảo in tiếng Việt an toàn trên console Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def parse_chapter_ranges(chapter_file_path: str):
    """Đọc và phân tích dải mã ICD-10 của các chương bệnh."""
    chapters = []
    if not os.path.exists(chapter_file_path):
        print(f"⚠️ Không tìm thấy file chương: {chapter_file_path}")
        return chapters

    with open(chapter_file_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            code_range = row.get("Mã khoảng bệnh", "").strip()
            chapter_name = row.get("Tên chương tiếng Việt", "").strip()
            # Ví dụ dải mã: A00-B99, J00-J99, V01-Y98
            parts = code_range.split("-")
            if len(parts) == 2:
                start_code = parts[0].strip()
                end_code = parts[1].strip()
                chapters.append({
                    "start": start_code,
                    "end": end_code,
                    "name": chapter_name,
                    "raw_range": code_range
                })
    return chapters


def find_chapter_for_code(disease_code: str, chapters: list) -> str:
    """Xác định chương bệnh dựa trên mã ICD-10."""
    if not disease_code:
        return "Không phân loại"
    
    clean_code = disease_code.strip().upper()
    prefix_char = clean_code[0] if clean_code else ""
    
    # Tìm nhanh theo chữ cái đầu
    for ch in chapters:
        start_char = ch["start"][0]
        end_char = ch["end"][0]
        if start_char <= prefix_char <= end_char:
            return ch["name"]
            
    return "Bệnh lý chuyên khoa khác"


def sanitize_filename(name: str) -> str:
    """Làm sạch tên file để lưu trữ an toàn trên Windows/Linux."""
    return re.sub(r'[\\/*?:"<>| ]', '_', name)


def main():
    base_dir = Path(__file__).resolve().parent.parent
    ref_data_dir = base_dir / "TaiLieuThamKhao" / "data"
    output_corpus_dir = base_dir / "data" / "corpus"
    output_corpus_dir.mkdir(parents=True, exist_ok=True)
    
    disease_file = ref_data_dir / "cac_nut_benh.csv"
    symptom_file = ref_data_dir / "quan_he_trieu_chung.csv"
    chapter_file = ref_data_dir / "icd10_cac_chuong_goc.csv"
    
    print("=" * 60)
    print("[INFO] BAT DAU QUY TRINH ETL TONG HOP MEDICAL CORPUS CHO RAG")
    print("=" * 60)
    
    # 1. Đọc danh mục chương
    chapters = parse_chapter_ranges(str(chapter_file))
    print(f"[SUCCESS] Da tai {len(chapters)} chuong ICD-10 chuan Bo Y te.")
    
    # 2. Đọc triệu chứng theo mã bệnh
    symptoms_by_disease = defaultdict(list)
    symptom_count = 0
    if symptom_file.exists():
        with open(symptom_file, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                code = row.get("Ma_ICD10", "").strip()
                symptom = row.get("Trieu_Chung", "").strip()
                weight_str = row.get("Trong_So", "0.7").strip()
                try:
                    weight = float(weight_str)
                except ValueError:
                    weight = 0.7
                
                if code and symptom:
                    symptoms_by_disease[code].append({
                        "name": symptom,
                        "weight": weight
                    })
                    symptom_count += 1
        print(f"[SUCCESS] Da nap {symptom_count} lien ket trieu chung cho {len(symptoms_by_disease)} mat benh.")
    else:
        print(f"[ERROR] Khong tim thay tep {symptom_file}")
        return

    # 3. Đọc danh mục bệnh và tổng hợp thành hồ sơ Markdown
    master_corpus = []
    diseases_processed = 0
    
    if disease_file.exists():
        with open(disease_file, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                code = row.get("Ma", "").strip()
                name = row.get("Ten_Benh", "").strip()
                
                if not code or not name:
                    continue
                
                chapter_name = find_chapter_for_code(code, chapters)
                symptoms = symptoms_by_disease.get(code, [])
                
                # Sắp xếp triệu chứng theo trọng số giảm dần
                symptoms.sort(key=lambda x: x["weight"], reverse=True)
                
                # Tạo nội dung văn bản Markdown chuẩn ngữ cảnh lâm sàng
                symptom_lines = []
                for s in symptoms:
                    pct = int(round(s["weight"] * 100))
                    symptom_lines.append(f"- **{s['name']}** (Mức độ tương quan lâm sàng: {pct}%, Trọng số: {s['weight']:.2f})")
                
                symptom_block = "\n".join(symptom_lines) if symptom_lines else "- Chưa có dữ liệu triệu chứng đặc thù chi tiết."
                
                symptom_names_only = ", ".join([s["name"] for s in symptoms]) if symptoms else "Không rõ"
                
                doc_content = f"""# HỒ SƠ BỆNH HỌC: {name.upper()}
- **Mã phân loại ICD-10:** {code}
- **Chương bệnh Bộ Y tế:** {chapter_name}
- **Danh mục triệu chứng cốt lõi:** {symptom_names_only}

## 1. MÔ TẢ ĐẶC ĐIỂM BỆNH LÝ
Bệnh lý {name} (Mã ICD-10: {code}) thuộc nhóm {chapter_name}. Đây là một bệnh cảnh lâm sàng được định danh và theo dõi theo tiêu chuẩn của Bộ Y tế Việt Nam.

## 2. CÁC DẤU HIỆU VÀ TRIỆU CHỨNG LÂM SÀNG ĐẶC TRƯNG
Các triệu chứng thường gặp ở bệnh nhân mắc {name} bao gồm:
{symptom_block}

## 3. KHUYẾN CÁO VÀ ĐỊNH HƯỚNG CHẨN ĐOÁN
Khi bệnh nhân xuất hiện các biểu hiện lâm sàng như {symptom_names_only}, cần được phân loại theo dõi mã bệnh {code} ({name}). Cần phối hợp thăm khám chuyên khoa {chapter_name} và thực hiện các cận lâm sàng cần thiết để loại trừ các bệnh cảnh tương đồng.
"""
                
                # Lưu file Markdown đơn lẻ
                file_name = f"{sanitize_filename(code)}.md"
                file_path = output_corpus_dir / file_name
                with open(file_path, "w", encoding="utf-8") as out_f:
                    out_f.write(doc_content)
                
                # Thêm vào master corpus record
                master_corpus.append({
                    "id": code,
                    "code": code,
                    "name": name,
                    "chapter": chapter_name,
                    "symptoms": [s["name"] for s in symptoms],
                    "symptom_weights": {s["name"]: s["weight"] for s in symptoms},
                    "text": doc_content,
                    "file_path": str(Path("data") / "corpus" / file_name)
                })
                
                diseases_processed += 1
                
        print(f"[SUCCESS] Da tao thanh cong {diseases_processed} tep Markdown benh hoc trong '{output_corpus_dir}'.")
        
        # Lưu file master corpus JSON
        master_json_path = base_dir / "data" / "corpus_master.json"
        with open(master_json_path, "w", encoding="utf-8") as mj_f:
            json.dump(master_corpus, mj_f, ensure_ascii=False, indent=2)
            
        print(f"[SUCCESS] Da xuat tep tong hop Master Corpus: '{master_json_path}' ({len(master_corpus)} ban ghi).")
        print("=" * 60)
        print("[SUCCESS] HOAN THANH BUOC 1.1: ETL & CAU TRUC HOA MEDICAL CORPUS!")
        print("=" * 60)
    else:
        print(f"[ERROR] Khong tim thay tep {disease_file}")


if __name__ == "__main__":
    main()
