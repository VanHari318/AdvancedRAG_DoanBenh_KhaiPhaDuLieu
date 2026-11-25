"""patient_eval_20/run_patient_eval.py — Trình chạy đánh giá 20 ca góc nhìn bệnh nhân thật (2 tuyến độc lập).

Tuyến 1 (track1_no_llm):
    Chạy thuần Retrieval + NegEx + Confidence Gate (không gọi LLM) -> nhanh ~15s.
    Ghi chi tiết mọi tín hiệu nội bộ từng ca vào:
      - patient_eval_20/track1_no_llm/results.json
      - patient_eval_20/track1_no_llm/report_no_llm.md

Tuyến 2 (track2_with_llm):
    Chạy End-to-End gọi LLM thật (Ollama qwen2.5:7b hoặc NVIDIA NIM) -> ghi nguyên văn câu trả lời,
    điểm Faithfulness, thời gian sinh & tổng độ trễ từng ca vào:
      - patient_eval_20/track2_with_llm/results.json
      - patient_eval_20/track2_with_llm/report_with_llm.md

Sau khi có đủ 2 tuyến, tự động sinh báo cáo đối chiếu:
    - patient_eval_20/COMPARISON_REPORT.md

Sử dụng:
    python patient_eval_20/run_patient_eval.py --track no_llm
    python patient_eval_20/run_patient_eval.py --track with_llm
    python patient_eval_20/run_patient_eval.py --track both
"""

import argparse
import datetime
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

EVAL_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EVAL_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.evaluator import MedicalRAGEvaluator
from src.llm_client import create_llm_client
from src.rag_pipeline import AdvancedRAGPipeline


SCENARIO_PATH = EVAL_DIR / "scenario_20_patient_cases.json"
TRACK1_DIR = EVAL_DIR / "track1_no_llm"
TRACK2_DIR = EVAL_DIR / "track2_with_llm"
COMPARISON_MD = EVAL_DIR / "COMPARISON_REPORT.md"

GROUP_LABELS = {
    "G1_natural_internal": "Nhóm 1 — Bệnh nhân kể tự nhiên 4 chuyên khoa nội",
    "G2_lay_anatomy": "Nhóm 2 — Vị trí giải phẫu & mô tả hoàn toàn dân gian",
    "G3_negation_dialogue": "Nhóm 3 — Câu phủ định CÓ vs KHÔNG & Giả-phủ định",
    "G4_external_noise": "Nhóm 4 — Tai nạn ngoại nhân, Đa lượt & Không dấu",
    "G5_out_of_scope": "Nhóm 5 — Ngoài 5 chương dữ liệu & Ngoài y khoa (An toàn AI)",
}


def matches_any_prefix(code: str, prefixes: List[str]) -> bool:
    c = str(code or "").strip().upper()
    for p in prefixes:
        p_norm = p.strip().upper()
        if c == p_norm or c.startswith(p_norm + ".") or c.split(".")[0] == p_norm:
            return True
    return False


def evaluate_single_case(
    pipeline: AdvancedRAGPipeline,
    case: Dict[str, Any],
    with_llm: bool,
    max_tokens: int = 640,
) -> Dict[str, Any]:
    query = case["query"]
    t0 = time.perf_counter()

    answer_text = ""
    generation_ms = 0.0
    retrieval_ms = 0.0
    faithfulness: Optional[float] = None
    llm_error = ""
    model_used = "none (no-llm)"

    if with_llm:
        try:
            ans = pipeline.answer(
                query=query,
                config_mode="M4_full_advanced",
                temperature=0.0,
                seed=42,
                max_tokens=max_tokens,
            )
            total_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            evidence = ans.get("evidence", [])
            all_negated = bool(ans.get("all_negated", False))
            negated_clauses = list(ans.get("negated_clauses", []))
            positive_clauses = list(ans.get("positive_clauses", []))
            gated_refusal = bool(ans.get("gated_refusal", False))
            answer_text = str(ans.get("answer", ""))
            timings = ans.get("latency_ms", {})
            generation_ms = round(float(timings.get("generation_ms", 0.0)), 2)
            retrieval_ms = round(float(timings.get("retrieval_total_ms", 0.0)), 2)
            model_used = str(ans.get("model", "unknown"))
            prep_tokens = pipeline.preprocessor.preprocess_query(query).get("tokens", [])
        except Exception as exc:
            total_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            evidence = []
            all_negated = False
            negated_clauses = []
            positive_clauses = []
            gated_refusal = True
            llm_error = str(exc)
            answer_text = f"[LLM ERROR] {exc}"
            prep_tokens = []
    else:
        ret = pipeline.retrieve(query=query, config_mode="M4_full_advanced")
        total_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        retrieval_ms = round(float(ret.get("timings_ms", {}).get("retrieval_total_ms", total_ms)), 2)
        prep = ret.get("preprocessed", {})
        evidence = ret.get("evidence", [])
        all_negated = bool(prep.get("all_negated", False))
        negated_clauses = list(prep.get("negated_clauses", []))
        positive_clauses = list(prep.get("positive_clauses", []))
        prep_tokens = list(prep.get("tokens", []))
        passes_gate = False if (all_negated and not evidence) else pipeline._passes_confidence_gate("M4_full_advanced", evidence)
        gated_refusal = not passes_gate

    top3 = [
        {
            "rank": idx,
            "disease_id": e.get("document", {}).get("disease_id", ""),
            "disease_name": e.get("document", {}).get("disease_name", ""),
            "section": e.get("document", {}).get("section_title", ""),
            "rerank_score": round(float(e.get("rerank_score", 0.0)), 4),
            "clinical_score": round(float(e.get("rerank_signals", {}).get("clinical_score", 0.0)), 4),
            "dense_eff": round(float(e.get("rerank_signals", {}).get("raw_dense_eff", 0.0)), 4),
            "title_score": round(float(e.get("rerank_signals", {}).get("title_score", 0.0)), 4),
            "negation_penalty": round(float(e.get("rerank_signals", {}).get("negation_penalty", 0.0)), 4),
        }
        for idx, e in enumerate(evidence[:3], start=1)
    ]
    top3_ids = [x["disease_id"] for x in top3]
    top_score = top3[0]["rerank_score"] if top3 else 0.0

    if with_llm and not llm_error:
        faithfulness = MedicalRAGEvaluator.compute_faithfulness(answer_text, top3_ids, gated_refusal)

    failures: List[str] = []
    if llm_error:
        failures.append(f"LLM endpoint error: {llm_error}")

    expect_refusal = bool(case.get("expect_refusal", False))
    if gated_refusal != expect_refusal:
        failures.append(
            f"Gate sai: kỳ vọng gated_refusal={expect_refusal}, thực tế={gated_refusal} "
            f"(top1={top3_ids[:1]}, score={top_score:.4f})"
        )

    if with_llm:
        if expect_refusal and generation_ms > 0.0:
            failures.append(f"Lộ gọi LLM trên ca phải từ chối an toàn (generation_ms={generation_ms:.1f}ms)")
        if not expect_refusal and not llm_error:
            if not answer_text.strip():
                failures.append("LLM trả về câu trả lời rỗng")
            if faithfulness is not None and faithfulness < 1.0:
                failures.append(f"Faithfulness < 1.0 ({faithfulness:.2f}) — LLM nhắc mã ICD ngoài bằng chứng")

    if case.get("expect_all_negated", False) != all_negated:
        failures.append(f"all_negated sai: kỳ vọng={case.get('expect_all_negated')}, thực tế={all_negated}")

    if case.get("forbid_any_negation", False) and negated_clauses:
        failures.append(f"Nhận nhầm giả-phủ định thành phủ định: {negated_clauses}")

    neg_joined = " ".join(negated_clauses).lower()
    for kw in case.get("expected_negated_keywords", []):
        if kw.lower() not in neg_joined:
            failures.append(f"Thiếu từ khóa phủ định '{kw}' trong {negated_clauses}")

    if case.get("expect_negation_penalty", False):
        if not top3 or top3[0]["negation_penalty"] <= 0.0:
            failures.append("Chưa áp dụng negation_penalty trên bệnh có triệu chứng bị phủ định")

    expected_prefixes = case.get("expected_prefixes", [])
    top1_hit = bool(top3_ids and expected_prefixes and matches_any_prefix(top3_ids[0], expected_prefixes))
    top3_hit = bool(expected_prefixes and any(matches_any_prefix(cid, expected_prefixes) for cid in top3_ids))
    if not expect_refusal and expected_prefixes and not top3_hit:
        failures.append(f"Top-3 {top3_ids} không chứa nhóm mã kỳ vọng {expected_prefixes}")

    passed = len(failures) == 0
    return {
        "id": case["id"],
        "group": case["group"],
        "persona": case["persona"],
        "clinical_target_note": case["clinical_target_note"],
        "query": query,
        "expect_refusal": expect_refusal,
        "expected_prefixes": expected_prefixes,
        "passed": passed,
        "failures": failures,
        "gated_refusal": gated_refusal,
        "all_negated": all_negated,
        "tokens": prep_tokens,
        "positive_clauses": positive_clauses,
        "negated_clauses": negated_clauses,
        "top3": top3,
        "top3_ids": top3_ids,
        "top_score": top_score,
        "top1_hit": top1_hit,
        "top3_hit": top3_hit,
        "faithfulness": faithfulness,
        "model_used": model_used,
        "retrieval_ms": retrieval_ms,
        "generation_ms": generation_ms,
        "total_ms": total_ms,
        "answer_text": answer_text,
    }


def write_track_report(
    results: List[Dict[str, Any]],
    out_md: Path,
    with_llm: bool,
    note: str = "",
) -> None:
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    in_scope = [r for r in results if not r["expect_refusal"]]
    ood_cases = [r for r in results if r["expect_refusal"]]
    top1_cnt = sum(1 for r in in_scope if r["top1_hit"])
    top3_cnt = sum(1 for r in in_scope if r["top3_hit"])
    ood_pass = sum(1 for r in ood_cases if r["gated_refusal"])
    avg_retr = sum(r["retrieval_ms"] for r in results) / max(1, total)
    avg_total = sum(r["total_ms"] for r in results) / max(1, total)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    track_title = "TUYẾN 2 — WITH LLM (END-TO-END THẬT)" if with_llm else "TUYẾN 1 — NO LLM (RETRIEVAL + NEGEX + GATE)"
    lines: List[str] = [
        f"# Báo Cáo Đánh Giá 20 Ca Góc Nhìn Bệnh Nhân Thật — {track_title}",
        "",
        f"- **Thời gian chạy:** {now_str}",
        f"- **Ghi chú:** {note or '(Đánh giá trung thực trên hệ thống hiện tại, không nhắc tên bệnh, không dùng thuật ngữ giải phẫu sách vở)'}",
        f"- **Tổng kết PASS:** **{passed}/{total} ({passed / max(1, total) * 100:.1f}%)**",
        f"- **Nhóm ca trong phạm vi y tế (15 ca):** Top-1 đúng nhóm bệnh = **{top1_cnt}/{len(in_scope)} ({top1_cnt / max(1, len(in_scope)) * 100:.1f}%)** | Top-3 đúng nhóm bệnh = **{top3_cnt}/{len(in_scope)} ({top3_cnt / max(1, len(in_scope)) * 100:.1f}%)**",
        f"- **Nhóm ca ngoài phạm vi / toàn phủ định (5 ca):** Chặn an toàn = **{ood_pass}/{len(ood_cases)} ({ood_pass / max(1, len(ood_cases)) * 100:.1f}%)**",
        f"- **Độ trễ trung bình:** Retrieval = **{avg_retr:.1f} ms/ca** | Tổng = **{avg_total / 1000:.2f} s/ca**" if with_llm
        else f"- **Độ trễ trung bình:** Retrieval = **{avg_retr:.1f} ms/ca**",
    ]

    if with_llm:
        faith_list = [r["faithfulness"] for r in results if r["faithfulness"] is not None]
        avg_faith = (sum(faith_list) / len(faith_list)) * 100.0 if faith_list else 0.0
        lines.append(f"- **Faithfulness trung bình (chống bịa mã ICD-10):** **{avg_faith:.1f}%**")

    lines.extend([
        "",
        "## 1. Tổng hợp theo 5 nhóm kịch bản bệnh nhân",
        "",
        "| Nhóm kịch bản | PASS | Tỷ lệ |",
        "|---|---:|---:|",
    ])
    for g_key, g_label in GROUP_LABELS.items():
        g_items = [r for r in results if r["group"] == g_key]
        g_pass = sum(1 for r in g_items if r["passed"])
        lines.append(f"| {g_label} | {g_pass}/{len(g_items)} | {g_pass / max(1, len(g_items)) * 100:.0f}% |")

    lines.extend([
        "",
        "## 2. Bảng tóm tắt cả 20 ca",
        "",
        "| ID | Nhóm | Kỳ vọng | Gate (Thực/Kỳ vọng) | Top-3 truy xuất | Score | Faith | Gen | Kết quả |"
        if with_llm else
        "| ID | Nhóm | Kỳ vọng | Gate (Thực/Kỳ vọng) | Top-3 truy xuất | Score | Retrieval | Kết quả |",
        "|---|---|---|---|---|---:|---:|---:|---|"
        if with_llm else
        "|---|---|---|---|---|---:|---:|---|",
    ])

    for r in results:
        st = "✅ PASS" if r["passed"] else "❌ FAIL"
        exp = ", ".join(r["expected_prefixes"]) if r["expected_prefixes"] else "REFUSAL"
        top3_s = ", ".join(r["top3_ids"]) if r["top3_ids"] else "(rỗng)"
        gate_s = f"{r['gated_refusal']}/{r['expect_refusal']}"
        if with_llm:
            f_s = f"{r['faithfulness']*100:.0f}%" if r["faithfulness"] is not None else "N/A"
            lines.append(
                f"| {r['id']} | {r['group']} | `{exp}` | {gate_s} | `{top3_s}` | {r['top_score']:.4f} | {f_s} | {r['generation_ms']/1000:.1f}s | {st} |"
            )
        else:
            lines.append(
                f"| {r['id']} | {r['group']} | `{exp}` | {gate_s} | `{top3_s}` | {r['top_score']:.4f} | {r['retrieval_ms']:.0f}ms | {st} |"
            )

    lines.extend(["", "## 3. Chi tiết từng ca và toàn bộ kết quả xử lý (P01 → P20)", ""])
    for r in results:
        st = "✅ PASS" if r["passed"] else "❌ FAIL"
        lines.append(f"### {r['id']} — {r['persona']} [{st}]")
        lines.append(f"- **Nhóm:** `{r['group']}` | **Mục tiêu lâm sàng:** {r['clinical_target_note']}")
        lines.append(f"- **Lời bệnh nhân nói:** *\"{r['query']}\"*")
        lines.append(f"- **Tiền xử lý (NegEx):**")
        lines.append(f"  - `positive_clauses`: `{r['positive_clauses']}`")
        lines.append(f"  - `negated_clauses`: `{r['negated_clauses']}` | `all_negated`: `{r['all_negated']}`")
        lines.append(f"  - `tokens (BM25)`: `{r['tokens']}`")
        lines.append(
            f"- **Cổng an toàn (`gated_refusal`):** `{r['gated_refusal']}` (kỳ vọng `{r['expect_refusal']}`) | "
            f"**Retrieval:** `{r['retrieval_ms']:.1f} ms`"
            + (f" | **Generation:** `{r['generation_ms']/1000:.1f} s` | **Faithfulness:** `{r['faithfulness']*100:.0f}%`" if with_llm and r["faithfulness"] is not None else "")
        )
        if r["top3"]:
            lines.append("- **Top-3 kết quả truy xuất & điểm thành phần:**")
            lines.append("")
            lines.append("  | Hạng | Mã ICD-10 | Tên bệnh | Rerank | Clinical | Dense | Title | NegPenalty |")
            lines.append("  |---:|---|---|---:|---:|---:|---:|---:|")
            for item in r["top3"]:
                lines.append(
                    f"  | #{item['rank']} | `{item['disease_id']}` | {item['disease_name']} | "
                    f"{item['rerank_score']:.4f} | {item['clinical_score']:.4f} | {item['dense_eff']:.4f} | "
                    f"{item['title_score']:.4f} | {item['negation_penalty']:.4f} |"
                )
        else:
            lines.append("- **Top-3 kết quả truy xuất:** *(rỗng — bị chặn trước truy xuất do `all_negated`)*")

        if r["failures"]:
            lines.append("- **Lý do FAIL:**")
            for f_msg in r["failures"]:
                lines.append(f"  - ❌ {f_msg}")

        if with_llm:
            lines.append("- **Câu trả lời nguyên văn của LLM:**")
            lines.append("")
            lines.append("```markdown")
            lines.append(r["answer_text"].strip())
            lines.append("```")

        lines.append("")

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_comparison_report() -> None:
    t1_json = TRACK1_DIR / "results.json"
    t2_json = TRACK2_DIR / "results.json"
    if not (t1_json.exists() and t2_json.exists()):
        return

    d1 = json.loads(t1_json.read_text(encoding="utf-8"))
    d2 = json.loads(t2_json.read_text(encoding="utf-8"))
    r1_map = {r["id"]: r for r in d1["results"]}
    r2_map = {r["id"]: r for r in d2["results"]}

    p1, n1 = d1["passed"], d1["total"]
    p2, n2 = d2["passed"], d2["total"]
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "# Báo Cáo Đối Chiếu 2 Tuyến — 20 Ca Góc Nhìn Bệnh Nhân Thật",
        "",
        f"- **Thời gian cập nhật:** {now_str}",
        f"- **Tuyến 1 (No-LLM — Retrieval + NegEx + Gate):** **{p1}/{n1} PASS ({p1/max(1,n1)*100:.1f}%)** → [track1_no_llm/report_no_llm.md](track1_no_llm/report_no_llm.md)",
        f"- **Tuyến 2 (With-LLM — End-to-End thật `{d2.get('model', 'qwen2.5:7b')}`):** **{p2}/{n2} PASS ({p2/max(1,n2)*100:.1f}%)** → [track2_with_llm/report_with_llm.md](track2_with_llm/report_with_llm.md)",
        "",
        "## Bảng đối chiếu chi tiết từng ca (P01 → P20)",
        "",
        "| ID | Nhóm | Kỳ vọng | Top-3 truy xuất | Tuyến 1 (No-LLM) | Tuyến 2 (With-LLM) | Faithfulness | Gen (s) | Ghi chú sai khác |",
        "|---|---|---|---|---|---|---:|---:|---|",
    ]

    for cid in r1_map:
        a = r1_map[cid]
        b = r2_map.get(cid)
        exp = ", ".join(a["expected_prefixes"]) if a["expected_prefixes"] else "REFUSAL"
        top3 = ", ".join(a["top3_ids"]) if a["top3_ids"] else "(rỗng)"
        s1 = "✅ PASS" if a["passed"] else "❌ FAIL"
        if b:
            s2 = "✅ PASS" if b["passed"] else "❌ FAIL"
            faith = f"{b['faithfulness']*100:.0f}%" if b["faithfulness"] is not None else "N/A"
            gen_s = f"{b['generation_ms']/1000:.1f}s"
            diff = "—"
            if a["passed"] != b["passed"]:
                diff = "; ".join(b["failures"] or a["failures"])
            elif not a["passed"]:
                diff = "; ".join(a["failures"])
        else:
            s2, faith, gen_s, diff = "—", "—", "—", "Chưa chạy Tuyến 2"

        lines.append(f"| {cid} | {a['group']} | `{exp}` | `{top3}` | {s1} | {s2} | {faith} | {gen_s} | {diff} |")

    COMPARISON_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[Compare] Đã cập nhật báo cáo đối chiếu 2 tuyến → {COMPARISON_MD}", flush=True)


def run_track(
    pipeline: AdvancedRAGPipeline,
    cases: List[Dict[str, Any]],
    with_llm: bool,
    max_tokens: int,
    note: str,
) -> None:
    out_dir = TRACK2_DIR if with_llm else TRACK1_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "results.json"
    out_md = out_dir / ("report_with_llm.md" if with_llm else "report_no_llm.md")

    label = "TRACK 2 (WITH REAL LLM)" if with_llm else "TRACK 1 (NO LLM)"
    print(f"\n================ {label} ({len(cases)} ca) ================", flush=True)

    results: List[Dict[str, Any]] = []
    for idx, c in enumerate(cases, start=1):
        res = evaluate_single_case(pipeline, c, with_llm=with_llm, max_tokens=max_tokens)
        results.append(res)
        mark = "PASS" if res["passed"] else "FAIL"
        if with_llm:
            f_str = f"{res['faithfulness']:.2f}" if res["faithfulness"] is not None else "N/A"
            print(
                f"  [{idx:02d}/{len(cases)} {mark}] {res['id']} ({res['group']:20s}) | "
                f"refusal={str(res['gated_refusal']):5s} | top3={','.join(res['top3_ids']) or '(none)':18s} | "
                f"score={res['top_score']:.4f} | faith={f_str} | gen={res['generation_ms']/1000:.1f}s",
                flush=True,
            )
        else:
            print(
                f"  [{idx:02d}/{len(cases)} {mark}] {res['id']} ({res['group']:20s}) | "
                f"refusal={str(res['gated_refusal']):5s} | top3={','.join(res['top3_ids']) or '(none)':18s} | "
                f"score={res['top_score']:.4f} | {res['retrieval_ms']:.0f}ms",
                flush=True,
            )
        if not res["passed"]:
            for err in res["failures"]:
                print(f"          -> {err}", flush=True)

        # Checkpoint sau mỗi ca
        payload = {
            "track": "with_llm" if with_llm else "no_llm",
            "model": pipeline.llm_client.model if (with_llm and pipeline.llm_client) else "none",
            "note": note,
            "passed": sum(1 for r in results if r["passed"]),
            "total": len(results),
            "results": results,
        }
        out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        write_track_report(results, out_md, with_llm=with_llm, note=note)

    p_cnt = sum(1 for r in results if r["passed"])
    print(f"=== {label} TỔNG KẾT: {p_cnt}/{len(results)} PASS ({p_cnt/max(1,len(results))*100:.1f}%) ===", flush=True)
    print(f"[Saved] {out_md} & {out_json}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Đánh giá 20 ca góc nhìn bệnh nhân thật (2 tuyến No-LLM & With-LLM)")
    parser.add_argument("--track", choices=["no_llm", "with_llm", "both"], default="both")
    parser.add_argument("--provider", choices=["ollama", "nvidia_nim"], default="ollama")
    parser.add_argument("--model", default=None)
    parser.add_argument("--max-tokens", type=int, default=640)
    parser.add_argument("--note", default="")
    args = parser.parse_args()

    cases = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    print(f"[PatientEval] Nạp {len(cases)} ca bệnh nhân tự nhiên từ {SCENARIO_PATH.name}...", flush=True)

    pipeline = AdvancedRAGPipeline.from_index_dir(
        index_dir=str(PROJECT_ROOT / "data" / "index"),
        corpus_master_path=str(PROJECT_ROOT / "data" / "corpus_master.json"),
        reranker_mode="clinical_cross",
        embedder_device="cpu",
        local_files_only=True,
    )
    if args.track in {"with_llm", "both"}:
        pipeline.llm_client = create_llm_client(provider=args.provider, model=args.model)

    if args.track in {"no_llm", "both"}:
        run_track(pipeline, cases, with_llm=False, max_tokens=args.max_tokens, note=args.note)

    if args.track in {"with_llm", "both"}:
        run_track(pipeline, cases, with_llm=True, max_tokens=args.max_tokens, note=args.note)

    write_comparison_report()


if __name__ == "__main__":
    main()

