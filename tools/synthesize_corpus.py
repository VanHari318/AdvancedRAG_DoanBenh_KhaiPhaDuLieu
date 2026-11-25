"""
tools/synthesize_corpus.py
Script ETL (Data Understanding & Data Preparation):
- Giữ nguyên data/raw/ ở chế độ chỉ đọc (Immutable Raw Data Layer — nguồn danh mục ICD-10 Bộ Y tế).
- Chuẩn hóa NFC Unicode, khử trùng lặp khóa chính Ma_ICD10, tổng hợp biến thể tên (aliases).
- Kế thừa phân cấp Bottom-Up Roll-up từ mã con Xyy.z lên mã cha Xyy.
- Chuyển đổi dữ liệu bảng ICD-10 và quan hệ triệu chứng thành kho tri thức bệnh học Markdown + JSON sạch.
"""

import csv
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

# Đảm bảo in tiếng Việt an toàn trên console Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def normalize_text(text: str) -> str:
    """Chuẩn hóa chuỗi về Unicode NFC và gom khoảng trắng thừa."""
    if not text:
        return ""
    nfc = unicodedata.normalize("NFC", text)
    return " ".join(nfc.split())


def parse_chapter_ranges(chapter_file_path: str) -> List[Dict[str, str]]:
    """Đọc và phân tích dải mã ICD-10 của các chương bệnh."""
    chapters: List[Dict[str, str]] = []
    if not os.path.exists(chapter_file_path):
        print(f"[WARNING] Không tìm thấy file chương: {chapter_file_path}")
        return chapters

    with open(chapter_file_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            code_range = normalize_text(row.get("Mã khoảng bệnh", ""))
            chapter_name = normalize_text(row.get("Tên chương tiếng Việt", ""))
            parts = code_range.split("-")
            if len(parts) == 2:
                chapters.append(
                    {
                        "start": parts[0].strip(),
                        "end": parts[1].strip(),
                        "name": chapter_name,
                        "raw_range": code_range,
                    }
                )
    return chapters


def find_chapter_for_code(disease_code: str, chapters: List[Dict[str, str]]) -> str:
    """Xác định chương bệnh dựa trên mã ICD-10."""
    if not disease_code:
        return "Không phân loại"

    clean_code = disease_code.strip().upper()
    prefix_char = clean_code[0] if clean_code else ""

    for ch in chapters:
        start_char = ch["start"][0]
        end_char = ch["end"][0]
        if start_char <= prefix_char <= end_char:
            return ch["name"]

    return "Bệnh lý chuyên khoa khác"


def sanitize_filename(name: str) -> str:
    """Làm sạch tên file để lưu trữ an toàn trên Windows/Linux."""
    return re.sub(r'[\\/*?:"<>| ]', "_", name)


def resolve_canonical_name(raw_names: List[str]) -> Tuple[str, List[str]]:
    """Chọn tên bệnh chuẩn hóa theo Majority Vote và giữ lại các biến thể làm aliases."""
    counts = Counter(raw_names)
    # Ưu tiên tên xuất hiện nhiều nhất; nếu hòa thì giữ thứ tự xuất hiện đầu tiên
    canonical = max(counts.keys(), key=lambda name: counts[name])
    aliases = [name for name in dict.fromkeys(raw_names) if name != canonical]
    return canonical, aliases


def load_clean_symptoms(symptom_file: Path) -> Tuple[Dict[str, List[Dict]], Dict[str, int]]:
    """Đọc, chuẩn hóa NFC và khử trùng lặp bảng quan hệ triệu chứng."""
    symptoms_by_disease: Dict[str, Dict[str, float]] = defaultdict(dict)
    stats = {
        "raw_rows": 0,
        "invalid_rows": 0,
        "duplicate_pairs": 0,
        "clean_pairs": 0,
    }

    with open(symptom_file, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["raw_rows"] += 1
            code = normalize_text(row.get("Ma_ICD10", "")).upper()
            symptom = normalize_text(row.get("Trieu_Chung", ""))
            weight_str = normalize_text(row.get("Trong_So", "0.7"))

            if not code or not symptom:
                stats["invalid_rows"] += 1
                continue

            try:
                weight = float(weight_str)
            except ValueError:
                weight = 0.7
            weight = max(0.0, min(1.0, weight))

            if symptom in symptoms_by_disease[code]:
                stats["duplicate_pairs"] += 1
                # Giữ trọng số cao hơn nếu cặp (mã bệnh, triệu chứng) bị lặp
                symptoms_by_disease[code][symptom] = max(symptoms_by_disease[code][symptom], weight)
            else:
                symptoms_by_disease[code][symptom] = weight
                stats["clean_pairs"] += 1

    sorted_symptoms: Dict[str, List[Dict]] = {}
    for code, sym_map in symptoms_by_disease.items():
        items = [{"name": s_name, "weight": w} for s_name, w in sym_map.items()]
        items.sort(key=lambda x: x["weight"], reverse=True)
        sorted_symptoms[code] = items

    return sorted_symptoms, stats


def load_clean_diseases(disease_file: Path) -> Tuple[List[Dict], Dict[str, int]]:
    """Đọc, chuẩn hóa NFC và khử trùng lặp khóa chính Ma_ICD10 từ cac_nut_benh.csv."""
    grouped_names: Dict[str, List[str]] = defaultdict(list)
    ordered_codes: List[str] = []
    stats = {
        "raw_rows": 0,
        "invalid_rows": 0,
        "nfd_fixed_rows": 0,
        "duplicate_rows_removed": 0,
        "conflicting_name_codes": 0,
        "unique_diseases": 0,
    }

    with open(disease_file, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["raw_rows"] += 1
            raw_code = row.get("Ma", "").strip()
            raw_name = row.get("Ten_Benh", "").strip()
            if not raw_code or not raw_name:
                stats["invalid_rows"] += 1
                continue

            if not unicodedata.is_normalized("NFC", raw_name) or not unicodedata.is_normalized("NFC", raw_code):
                stats["nfd_fixed_rows"] += 1

            code = normalize_text(raw_code).upper()
            name = normalize_text(raw_name)

            if code not in grouped_names:
                ordered_codes.append(code)
            else:
                stats["duplicate_rows_removed"] += 1
            grouped_names[code].append(name)

    cleaned_diseases: List[Dict] = []
    for code in ordered_codes:
        names = grouped_names[code]
        canonical_name, aliases = resolve_canonical_name(names)
        if aliases:
            stats["conflicting_name_codes"] += 1
        cleaned_diseases.append(
            {
                "code": code,
                "name": canonical_name,
                "aliases": aliases,
            }
        )

    stats["unique_diseases"] = len(cleaned_diseases)
    return cleaned_diseases, stats


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    raw_data_dir = base_dir / "data" / "raw"
    output_corpus_dir = base_dir / "data" / "corpus"
    output_corpus_dir.mkdir(parents=True, exist_ok=True)

    disease_file = raw_data_dir / "cac_nut_benh.csv"
    symptom_file = raw_data_dir / "quan_he_trieu_chung.csv"
    chapter_file = raw_data_dir / "icd10_cac_chuong_goc.csv"

    print("=" * 64)
    print("[INFO] BAT DAU QUY TRINH ETL CHUAN KDD/CRISP-DM (PROFILE -> CLEAN -> SYNTHESIZE)")
    print("=" * 64)

    if not disease_file.exists():
        print(f"[ERROR] Khong tim thay tep {disease_file}")
        return
    if not symptom_file.exists():
        print(f"[ERROR] Khong tim thay tep {symptom_file}")
        return

    # 1. Nạp danh mục chương
    chapters = parse_chapter_ranges(str(chapter_file))
    print(f"[INFO] Da tai {len(chapters)} chuong ICD-10 chuan Bo Y te.")

    # 2. Profiling & Cleaning bảng triệu chứng
    symptoms_by_disease, sym_stats = load_clean_symptoms(symptom_file)
    print(
        f"[PROFILE - Symptoms] Raw: {sym_stats['raw_rows']} | "
        f"Clean unique pairs: {sym_stats['clean_pairs']} | "
        f"Diseases covered: {len(symptoms_by_disease)}"
    )

    # 3. Profiling & Deduplication bảng nút bệnh
    cleaned_diseases, dis_stats = load_clean_diseases(disease_file)
    disease_code_set = {d["code"] for d in cleaned_diseases}

    # 3b. Kế thừa phân cấp ICD-10 (Hierarchical Bottom-Up Roll-up):
    # Với các mã bệnh cha 3 ký tự (Xyy) chưa có dòng triệu chứng trực tiếp nhưng các mã con (Xyy.z)
    # có triệu chứng trong quan_he_trieu_chung.csv, tổng hợp triệu chứng từ các mã con lên mã cha.
    rolled_up_parents = 0
    for d in cleaned_diseases:
        code = d["code"]
        if "." not in code and code not in symptoms_by_disease:
            child_prefix = f"{code}."
            merged_child_syms: Dict[str, float] = {}
            for sym_code, sym_list in symptoms_by_disease.items():
                if sym_code.startswith(child_prefix):
                    for s_item in sym_list:
                        s_name = s_item["name"]
                        w = float(s_item["weight"])
                        merged_child_syms[s_name] = max(merged_child_syms.get(s_name, 0.0), w)
            if merged_child_syms:
                items = [{"name": k, "weight": v} for k, v in merged_child_syms.items()]
                items.sort(key=lambda x: x["weight"], reverse=True)
                symptoms_by_disease[code] = items
                rolled_up_parents += 1

    orphan_sym_codes = set(symptoms_by_disease.keys()) - disease_code_set
    diseases_with_sym = sum(1 for d in cleaned_diseases if d["code"] in symptoms_by_disease)
    diseases_without_sym = len(cleaned_diseases) - diseases_with_sym

    print(
        f"[PROFILE - Diseases] Raw rows: {dis_stats['raw_rows']} | "
        f"Duplicates removed: {dis_stats['duplicate_rows_removed']} | "
        f"Unique ICD-10: {dis_stats['unique_diseases']}"
    )
    print(
        f"[CLEANING] Fixed NFD->NFC rows: {dis_stats['nfd_fixed_rows']} | "
        f"Codes with name aliases merged: {dis_stats['conflicting_name_codes']} | "
        f"Parent codes rolled up from children: {rolled_up_parents} | "
        f"With symptoms: {diseases_with_sym} | Without symptoms: {diseases_without_sym} | "
        f"Orphan symptom codes (not in disease list): {len(orphan_sym_codes)}"
    )

    # Dọn file .md cũ nếu tồn tại để đảm bảo đồng bộ 1:1 với corpus_master.json
    for old_md in output_corpus_dir.glob("*.md"):
        old_md.unlink()

    # 4. Tổng hợp hồ sơ bệnh học chuẩn hóa (1 hồ sơ duy nhất / mã bệnh)
    master_corpus: List[Dict] = []
    for disease in cleaned_diseases:
        code = disease["code"]
        name = disease["name"]
        aliases = disease["aliases"]
        chapter_name = find_chapter_for_code(code, chapters)
        symptoms = symptoms_by_disease.get(code, [])

        symptom_lines = []
        for s in symptoms:
            pct = int(round(s["weight"] * 100))
            symptom_lines.append(
                f"- **{s['name']}** (Mức độ tương quan lâm sàng: {pct}%, Trọng số: {s['weight']:.2f})"
            )

        symptom_block = (
            "\n".join(symptom_lines)
            if symptom_lines
            else f"- Hồ sơ phân loại danh mục mã bệnh {code} ({name}) thuộc {chapter_name}."
        )
        symptom_names_only = (
            ", ".join(s["name"] for s in symptoms)
            if symptoms
            else f"Biểu hiện lâm sàng chuyên khoa của {name}"
        )
        alias_line = f"\n- **Tên gọi biến thể (Aliases):** {', '.join(aliases)}" if aliases else ""

        doc_content = (
            f"# HỒ SƠ BỆNH HỌC: {name.upper()}\n"
            f"- **Mã phân loại ICD-10:** {code}\n"
            f"- **Chương bệnh Bộ Y tế:** {chapter_name}"
            f"{alias_line}\n"
            f"- **Danh mục triệu chứng cốt lõi:** {symptom_names_only}\n\n"
            f"## 1. MÔ TẢ ĐẶC ĐIỂM BỆNH LÝ\n"
            f"Bệnh lý {name} (Mã ICD-10: {code}) thuộc nhóm {chapter_name}. "
            f"Đây là một bệnh cảnh lâm sàng được định danh và theo dõi theo tiêu chuẩn của Bộ Y tế Việt Nam.\n\n"
            f"## 2. CÁC DẤU HIỆU VÀ TRIỆU CHỨNG LÂM SÀNG ĐẶC TRƯNG\n"
            f"Các triệu chứng thường gặp ở bệnh nhân mắc {name} bao gồm:\n"
            f"{symptom_block}\n\n"
            f"## 3. KHUYẾN CÁO VÀ ĐỊNH HƯỚNG CHẨN ĐOÁN\n"
            f"Khi bệnh nhân xuất hiện các biểu hiện lâm sàng như {symptom_names_only}, cần được phân loại theo dõi mã bệnh {code} ({name}). "
            f"Cần phối hợp thăm khám chuyên khoa {chapter_name} và thực hiện các cận lâm sàng cần thiết để loại trừ các bệnh cảnh tương đồng.\n"
        )

        file_name = f"{sanitize_filename(code)}.md"
        file_path = output_corpus_dir / file_name
        with open(file_path, "w", encoding="utf-8") as out_f:
            out_f.write(doc_content)

        master_corpus.append(
            {
                "id": code,
                "code": code,
                "name": name,
                "aliases": aliases,
                "chapter": chapter_name,
                "symptoms": [s["name"] for s in symptoms],
                "symptom_weights": {s["name"]: s["weight"] for s in symptoms},
                "text": doc_content,
                "file_path": str(Path("data") / "corpus" / file_name),
            }
        )

    master_json_path = base_dir / "data" / "corpus_master.json"
    with open(master_json_path, "w", encoding="utf-8") as mj_f:
        json.dump(master_corpus, mj_f, ensure_ascii=False, indent=2)

    print(f"[SUCCESS] Da tao {len(master_corpus)} tep Markdown sach trong '{output_corpus_dir}'.")
    print(f"[SUCCESS] Da xuat Master Corpus sach: '{master_json_path}' ({len(master_corpus)} ma benh duy nhat).")
    print("=" * 64)


if __name__ == "__main__":
    main()
