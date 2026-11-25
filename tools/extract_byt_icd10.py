"""tools/extract_byt_icd10.py — Trích xuất trực tiếp danh mục ICD-10 từ tệp Excel gốc của Bộ Y tế Việt Nam.

Đọc trực tiếp tệp công khai: data/raw/DM ICD10-19_8_BYT.xlsx (36.694 dòng) bằng bộ phân tích
OOXML chuẩn Python (zipfile + xml.etree.ElementTree — không phụ thuộc openpyxl/xlrd).
Tự động dò dòng tiêu đề, trích lọc 5 chương trọng điểm (D, I, J, K, X), kiểm định chất lượng
dữ liệu thô (trùng lặp khóa chính, lệch chuẩn Unicode NFD/NFC) và xuất:
  - data/raw/icd10_byt_extracted.csv
  - evaluation/raw_byt_audit.json
"""

import csv
import json
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
EXCEL_PATH = RAW_DIR / "DM ICD10-19_8_BYT.xlsx"
OUT_DISEASE_CSV = RAW_DIR / "icd10_byt_extracted.csv"
OUT_AUDIT_JSON = PROJECT_ROOT / "evaluation" / "raw_byt_audit.json"
TARGET_CHAPTERS = ("D", "I", "J", "K", "X")

_NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
_T_TAG = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"


def _col_ref_to_index(cell_ref: str) -> int:
    """Chuyển tham chiếu ô Excel (vd 'A5', 'C12') sang chỉ số cột 0-based."""
    col = 0
    for ch in cell_ref:
        if ch.isalpha():
            col = col * 26 + (ord(ch.upper()) - ord("A") + 1)
        else:
            break
    return max(0, col - 1)


def read_xlsx_rows(xlsx_path: Path) -> List[List[str]]:
    """Đọc toàn bộ dòng của sheet đầu tiên trong tệp .xlsx bằng thư viện chuẩn Python."""
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings: List[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall("s:si", _NS):
                shared_strings.append("".join(t.text or "" for t in si.iter(_T_TAG)))

        sheet_names = sorted(
            n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")
        )
        if not sheet_names:
            raise FileNotFoundError(f"Không tìm thấy worksheet nào trong {xlsx_path}")

        ws_root = ET.fromstring(zf.read(sheet_names[0]))
        rows: List[List[str]] = []
        for row_el in ws_root.findall(".//s:sheetData/s:row", _NS):
            cells = row_el.findall("s:c", _NS)
            if not cells:
                rows.append([])
                continue
            row_vals: List[str] = []
            for c_el in cells:
                ref = c_el.attrib.get("r", "")
                col_idx = _col_ref_to_index(ref) if ref else len(row_vals)
                while len(row_vals) <= col_idx:
                    row_vals.append("")
                c_type = c_el.attrib.get("t", "")
                v_el = c_el.find("s:v", _NS)
                val = ""
                if v_el is not None and v_el.text is not None:
                    if c_type == "s":
                        s_idx = int(v_el.text)
                        val = shared_strings[s_idx] if 0 <= s_idx < len(shared_strings) else ""
                    else:
                        val = v_el.text
                elif c_type == "inlineStr":
                    val = "".join(t.text or "" for t in c_el.iter(_T_TAG))
                row_vals[col_idx] = val
            rows.append(row_vals)
        return rows


def detect_header_columns(rows: List[List[str]], scan_limit: int = 20) -> Tuple[int, int, int]:
    """Tự động nhận diện dòng tiêu đề và vị trí cột (Mã, Tên bệnh) trong tệp hành chính BYT."""
    for idx, row in enumerate(rows[:scan_limit]):
        norm_cells = [unicodedata.normalize("NFC", c).strip() for c in row]
        if "Mã" in norm_cells:
            code_col = norm_cells.index("Mã")
            name_col = next(
                (i for i, c in enumerate(norm_cells) if c.lower().startswith("tên bệnh")),
                code_col + 1,
            )
            return idx, code_col, name_col
    raise ValueError("Không nhận diện được dòng tiêu đề chứa cột 'Mã' trong tệp Excel BYT.")


def extract_target_chapters(xlsx_path: Path, chapters: Tuple[str, ...] = TARGET_CHAPTERS) -> Tuple[List[Dict[str, str]], Dict]:
    """Trích lọc 5 chương bệnh mục tiêu từ DM ICD10-19_8_BYT.xlsx và tính thống kê kiểm định."""
    all_rows = read_xlsx_rows(xlsx_path)
    header_idx, code_col, name_col = detect_header_columns(all_rows)
    chapter_set = {c.upper() for c in chapters}

    records: List[Dict[str, str]] = []
    chapter_raw_counts: Counter = Counter()
    unique_by_chapter: Dict[str, set] = {c: set() for c in chapters}
    nfd_count = 0

    for row in all_rows[header_idx + 1 :]:
        if len(row) <= max(code_col, name_col):
            continue
        raw_code = row[code_col].strip()
        raw_name = row[name_col].strip()
        if not raw_code or not raw_name:
            continue
        prefix = raw_code[0].upper()
        if prefix not in chapter_set:
            continue

        if not unicodedata.is_normalized("NFC", raw_name) or not unicodedata.is_normalized("NFC", raw_code):
            nfd_count += 1

        records.append({"Ma": raw_code, "Ten_Benh": raw_name})
        chapter_raw_counts[prefix] += 1
        unique_by_chapter[prefix].add(unicodedata.normalize("NFC", raw_code).upper())

    all_unique = {u for s in unique_by_chapter.values() for u in s}
    audit = {
        "source_file": str(xlsx_path.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        "excel_total_rows": len(all_rows),
        "detected_header_row_index": header_idx,
        "target_chapters": list(chapters),
        "extracted_raw_rows": len(records),
        "unique_icd10_codes": len(all_unique),
        "duplicate_raw_rows": len(records) - len(all_unique),
        "nfd_unicode_rows_detected": nfd_count,
        "per_chapter": {
            ch: {
                "raw_rows": chapter_raw_counts[ch],
                "unique_codes": len(unique_by_chapter[ch]),
            }
            for ch in chapters
        },
    }
    return records, audit


def main() -> None:
    print("=" * 68)
    print("[INFO] TRICH XUAT TRUC TIEP TU TEP EXCEL GOC BO Y TE (DM ICD10-19_8_BYT.xlsx)")
    print("=" * 68)

    if not EXCEL_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp nguồn Bộ Y tế: {EXCEL_PATH}")

    records, audit = extract_target_chapters(EXCEL_PATH)

    OUT_DISEASE_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_DISEASE_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["Ma", "Ten_Benh"])
        writer.writeheader()
        writer.writerows(records)

    OUT_AUDIT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_AUDIT_JSON.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[EXCEL] Tong so dong tep goc BYT : {audit['excel_total_rows']:,} (header tai dong {audit['detected_header_row_index']})")
    print(f"[FILTER] 5 chuong D/I/J/K/X      : {audit['extracted_raw_rows']:,} dong tho -> {audit['unique_icd10_codes']:,} ma ICD-10 duy nhat")
    print(f"[AUDIT] Dong trung lap phat hien : {audit['duplicate_raw_rows']:,} | Dong lech ma NFD: {audit['nfd_unicode_rows_detected']:,}")
    for ch, st in audit["per_chapter"].items():
        print(f"        - Chuong {ch}: {st['raw_rows']:,} dong tho -> {st['unique_codes']:,} ma duy nhat")
    print(f"[SUCCESS] Da xuat: {OUT_DISEASE_CSV}")
    print(f"[SUCCESS] Da luu bao cao audit: {OUT_AUDIT_JSON}")
    print("=" * 68)


if __name__ == "__main__":
    main()
