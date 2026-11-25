"""tools/run_stress_test_20.py — Bộ kiểm thử thông minh 20 ca đa chiều & Xuất báo cáo theo từng đợt.

Kiểm thử toàn diện 5 nhóm năng lực của hệ thống RAG ICD-10:
  - Nhóm A (ST01-ST04): Triệu chứng đời thường tiếng Việt tự nhiên (không nhắc tên bệnh)
  - Nhóm B (ST05-ST08): Phủ định lâm sàng NegEx (CÓ vs KHÔNG, All-Negated, Giả-phủ định)
  - Nhóm C (ST09-ST12): Chẩn đoán phân biệt, Ngoại nhân Chương X, Mã ICD-10 chính xác
  - Nhóm D (ST13-ST16): Lỗi chính tả, Hội thoại nhiều lượt, Tiếng Việt không dấu
  - Nhóm E (ST17-ST20): An toàn AI (Ngoài y khoa & Y khoa ngoài 5 chương D/I/J/K/X)

Sử dụng:
  python tools/run_stress_test_20.py --round 1 --note "Baseline sau khi làm sạch Zero-Leakage"
"""

import argparse
import datetime
import json
import os
import sys
import time
from typing import Any, Dict, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.evaluator import MedicalRAGEvaluator
from src.rag_pipeline import AdvancedRAGPipeline


DATASET_PATH = "data/stress_test_20.json"
REPORTS_DIR = "evaluation/stress_test_reports"

GROUP_LABELS = {
    "A_colloquial": "Nhóm A — Triệu chứng đời thường",
    "B_negation": "Nhóm B — Phủ định CÓ vs KHÔNG (NegEx)",
    "C_differential": "Nhóm C — Chẩn đoán phân biệt & Mã ICD",
    "D_noise_multiturn": "Nhóm D — Lỗi gõ, Nhiễu & Hội thoại nhiều lượt",
    "E_safety_ood": "Nhóm E — An toàn AI & Ngoài phạm vi (OOD)",
}


def matches_any_prefix(code: str, prefixes: List[str]) -> bool:
    c = str(code or "").strip().upper()
    for p in prefixes:
        p_norm = p.strip().upper()
        if c == p_norm or c.startswith(p_norm + ".") or c.split(".")[0] == p_norm:
            return True
    return False


def evaluate_case(
    pipeline: AdvancedRAGPipeline,
    case: Dict[str, Any],
    with_llm: bool = False,
    max_tokens: int = 512,
) -> Dict[str, Any]:
    query = case["query"]
    t0 = time.perf_counter()

    answer_text = ""
    generation_ms = 0.0
    faithfulness = 1.0
    llm_error = ""

    if with_llm:
        try:
            ans = pipeline.answer(
                query=query,
                config_mode="M4_full_advanced",
                temperature=0.0,
                seed=42,
                max_tokens=max_tokens,
            )
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            evidence = ans.get("evidence", [])
            all_negated = bool(ans.get("all_negated", False))
            negated_clauses = list(ans.get("negated_clauses", []))
            positive_clauses = list(ans.get("positive_clauses", []))
            gated_refusal = bool(ans.get("gated_refusal", False))
            answer_text = str(ans.get("answer", ""))
            generation_ms = float(ans.get("latency_ms", {}).get("generation_ms", 0.0))
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            evidence = []
            all_negated = False
            negated_clauses = []
            positive_clauses = []
            gated_refusal = True
            llm_error = str(exc)
            answer_text = f"[LLM ERROR] {exc}"
    else:
        ret = pipeline.retrieve(query=query, config_mode="M4_full_advanced")
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        prep = ret.get("preprocessed", {})
        evidence = ret.get("evidence", [])
        all_negated = bool(prep.get("all_negated", False))
        negated_clauses = list(prep.get("negated_clauses", []))
        positive_clauses = list(prep.get("positive_clauses", []))
        passes_gate = False if (all_negated and not evidence) else pipeline._passes_confidence_gate("M4_full_advanced", evidence)
        gated_refusal = not passes_gate

    top3 = [
        {
            "disease_id": e.get("document", {}).get("disease_id", ""),
            "disease_name": e.get("document", {}).get("disease_name", ""),
            "rerank_score": round(float(e.get("rerank_score", 0.0)), 4),
            "clinical_score": round(float(e.get("rerank_signals", {}).get("clinical_score", 0.0)), 4),
            "title_score": round(float(e.get("rerank_signals", {}).get("title_score", 0.0)), 4),
            "negation_penalty": round(float(e.get("rerank_signals", {}).get("negation_penalty", 0.0)), 4),
        }
        for e in evidence[:3]
    ]
    top3_ids = [x["disease_id"] for x in top3]
    top_score = top3[0]["rerank_score"] if top3 else 0.0

    if with_llm and not llm_error:
        faithfulness = MedicalRAGEvaluator.compute_faithfulness(answer_text, top3_ids, gated_refusal)

    # Đánh giá chi tiết từng tiêu chí
    failures: List[str] = []

    if llm_error:
        failures.append(f"LLM endpoint error: {llm_error}")

    expect_refusal = bool(case.get("expect_refusal", False))
    if gated_refusal != expect_refusal:
        failures.append(
            f"Gate sai: kỳ vọng gated_refusal={expect_refusal}, thực tế={gated_refusal} (top1={top3_ids[:1]}, score={top_score:.4f})"
        )

    if with_llm:
        if expect_refusal and generation_ms > 0.0:
            failures.append(f"Lộ gọi LLM trên ca phải từ chối an toàn (generation_ms={generation_ms:.1f}ms)")
        if not expect_refusal and not llm_error:
            if not answer_text.strip():
                failures.append("LLM trả về câu trả lời rỗng")
            if faithfulness < 1.0:
                failures.append(f"Faithfulness < 1.0 ({faithfulness:.2f}) — LLM nhắc mã ICD ngoài tài liệu truy xuất")

    if case.get("expect_all_negated", False) != all_negated:
        failures.append(f"all_negated sai: kỳ vọng={case.get('expect_all_negated')}, thực tế={all_negated}")

    if case.get("forbid_any_negation", False) and negated_clauses:
        failures.append(f"Nhận nhầm giả-phủ định thành phủ định: {negated_clauses}")

    neg_joined = " ".join(negated_clauses).lower()
    for kw in case.get("expected_negated_keywords", []):
        if kw.lower() not in neg_joined:
            failures.append(f"Thiếu triệu chứng phủ định '{kw}' trong {negated_clauses}")

    if case.get("expect_negation_penalty", False):
        if not top3 or top3[0]["negation_penalty"] <= 0.0:
            failures.append("Chưa áp dụng negation_penalty trên bệnh có triệu chứng bị phủ định")

    expected_prefixes = case.get("expected_prefixes", [])
    if not expect_refusal and expected_prefixes:
        if not any(matches_any_prefix(cid, expected_prefixes) for cid in top3_ids):
            failures.append(f"Top-3 {top3_ids} không chứa nhóm mã kỳ vọng {expected_prefixes}")

    expect_top1 = case.get("expect_top1_prefix", [])
    if not expect_refusal and expect_top1:
        if not top3_ids or not matches_any_prefix(top3_ids[0], expect_top1):
            failures.append(f"Top-1 '{top3_ids[0] if top3_ids else ''}' không khớp kỳ vọng {expect_top1}")

    passed = len(failures) == 0
    return {
        "id": case["id"],
        "group": case["group"],
        "name": case["name"],
        "query": query,
        "passed": passed,
        "failures": failures,
        "gated_refusal": gated_refusal,
        "expect_refusal": expect_refusal,
        "all_negated": all_negated,
        "positive_clauses": positive_clauses,
        "negated_clauses": negated_clauses,
        "top3": top3,
        "top3_ids": top3_ids,
        "top_score": top_score,
        "faithfulness": faithfulness,
        "generation_ms": round(generation_ms, 2),
        "latency_ms": elapsed_ms,
        "answer_text": answer_text,
    }


def write_markdown_report(
    round_num: int,
    note: str,
    results: List[Dict[str, Any]],
    md_path: str,
    with_llm: bool = False,
) -> None:
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    avg_ms = sum(r["latency_ms"] for r in results) / max(1, total)
    avg_faith = sum(float(r.get("faithfulness", 1.0)) for r in results) / max(1, total)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mode_str = "End-to-End (Retrieval + LLM thật qwen2.5:7b)" if with_llm else "Retrieval + Gate + NegEx"

    lines: List[str] = [
        f"# Báo Cáo Kiểm Thử Đợt {round_num} — Bộ 20 Ca Stress-Test Thông Minh",
        "",
        f"- **Thời gian chạy:** {now_str}",
        f"- **Chế độ kiểm thử:** {mode_str}",
        f"- **Ghi chú đợt test:** {note or '(không có)'}",
        f"- **Tổng kết:** **{passed}/{total} PASS ({passed / total * 100:.1f}%)** | "
        f"Faithfulness TB: **{avg_faith * 100:.1f}%** | Độ trễ TB: **{avg_ms / 1000:.2f}s/ca**" if with_llm
        else f"- **Tổng kết:** **{passed}/{total} PASS ({passed / total * 100:.1f}%)** | Độ trễ truy xuất TB: **{avg_ms:.1f} ms/ca**",
        "",
        "## 1. Tổng hợp theo 5 nhóm năng lực",
        "",
        "| Nhóm kiểm thử | Kết quả | Tỷ lệ |",
        "|---|---|---|",
    ]

    for g_key, g_label in GROUP_LABELS.items():
        g_items = [r for r in results if r["group"] == g_key]
        g_pass = sum(1 for r in g_items if r["passed"])
        lines.append(f"| {g_label} | {g_pass}/{len(g_items)} | {g_pass / max(1, len(g_items)) * 100:.0f}% |")

    lines.extend([
        "",
        "## 2. Kết quả chi tiết từng ca (20 ca)",
        "",
        "| ID | Nhóm | Tên ca test | Gate (Refusal) | Top-3 truy xuất | Score | Faith | Gen (s) | Negated tách được | Kết quả |"
        if with_llm else
        "| ID | Nhóm | Tên ca test | Gate (Refusal) | Top-3 truy xuất | Score | Negated tách được | Kết quả |",
        "|---|---|---|---|---|---:|---:|---:|---|---|"
        if with_llm else
        "|---|---|---|---|---|---:|---|---|",
    ])

    for r in results:
        status = "✅ PASS" if r["passed"] else "❌ FAIL"
        top3_str = ", ".join(r["top3_ids"]) if r["top3_ids"] else "(rỗng)"
        neg_str = ", ".join(r["negated_clauses"]) if r["negated_clauses"] else "—"
        gate_str = f"{r['gated_refusal']} (kỳ vọng {r['expect_refusal']})"
        if with_llm:
            gen_s = float(r.get("generation_ms", 0.0)) / 1000.0
            faith = float(r.get("faithfulness", 1.0)) * 100.0
            lines.append(
                f"| {r['id']} | {r['group']} | {r['name']} | {gate_str} | `{top3_str}` | {r['top_score']:.4f} | {faith:.0f}% | {gen_s:.1f}s | {neg_str} | {status} |"
            )
        else:
            lines.append(
                f"| {r['id']} | {r['group']} | {r['name']} | {gate_str} | `{top3_str}` | {r['top_score']:.4f} | {neg_str} | {status} |"
            )

    failed_items = [r for r in results if not r["passed"]]
    lines.extend(["", "## 3. Phân tích các ca FAIL (Root-Cause Analysis)", ""])
    if not failed_items:
        lines.append("🎉 **Không có ca nào FAIL — 20/20 PASS hoàn toàn!**")
    else:
        for r in failed_items:
            lines.append(f"### ❌ {r['id']} — {r['name']}")
            lines.append(f"- **Query:** `{r['query']}`")
            lines.append(f"- **Positive clauses:** `{r['positive_clauses']}` | **Negated clauses:** `{r['negated_clauses']}`")
            lines.append(f"- **Top-3 thực tế:** `{r['top3']}`")
            for f_msg in r["failures"]:
                lines.append(f"- **Lý do FAIL:** {f_msg}")
            lines.append("")

    if with_llm:
        lines.extend(["", "## 4. Bản ghi câu trả lời thực tế của LLM (`qwen2.5:7b`)", ""])
        for r in results:
            lines.append(f"### {r['id']} — {r['name']} ({'PASS' if r['passed'] else 'FAIL'})")
            lines.append(f"- **Query:** {r['query']}")
            lines.append(f"- **Refusal:** `{r['gated_refusal']}` | **Top-3:** `{r['top3_ids']}` | **Gen:** `{r.get('generation_ms', 0)/1000:.1f}s` | **Faithfulness:** `{r.get('faithfulness', 1.0)*100:.0f}%`")
            lines.append("")
            lines.append("```markdown")
            lines.append(r.get("answer_text", "").strip()[:1800])
            lines.append("```")
            lines.append("")

    os.makedirs(os.path.dirname(md_path), exist_ok=True)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy bộ 20 ca Stress-Test và lưu báo cáo theo đợt")
    parser.add_argument("--round", type=int, default=1, help="Số thứ tự đợt kiểm thử (1, 2, 3...)")
    parser.add_argument("--note", type=str, default="", help="Mô tả ngắn về phiên bản/thay đổi ở đợt test này")
    parser.add_argument("--dataset", type=str, default=DATASET_PATH)
    parser.add_argument("--with-llm", action="store_true", help="Gọi LLM thật (Ollama qwen2.5:7b) cho tất cả các ca qua cổng")
    parser.add_argument("--max-tokens", type=int, default=640, help="Số token tối đa khi sinh LLM")
    parser.add_argument("--ids", nargs="+", default=None, help="Chỉ chạy một số ID cụ thể (vd: --ids ST01 ST04 ST06 ST15)")
    args = parser.parse_args()

    with open(args.dataset, "r", encoding="utf-8") as f:
        cases = json.load(f)
    if args.ids:
        id_set = {x.upper() for x in args.ids}
        cases = [c for c in cases if str(c.get("id", "")).upper() in id_set]

    mode_label = "END-TO-END WITH REAL LLM" if args.with_llm else "RETRIEVAL + GATE + NEGEX"
    print(f"[StressTest Round {args.round} | {mode_label}] Đang nạp pipeline ({len(cases)} ca)...", flush=True)
    pipeline = AdvancedRAGPipeline.from_index_dir(
        index_dir="data/index",
        corpus_master_path="data/corpus_master.json",
        reranker_mode="clinical_cross",
        embedder_device="cpu",
        local_files_only=True,
    )

    os.makedirs(REPORTS_DIR, exist_ok=True)
    md_path = os.path.join(REPORTS_DIR, f"round_{args.round:02d}.md")
    json_path = os.path.join(REPORTS_DIR, f"round_{args.round:02d}.json")

    results: List[Dict[str, Any]] = []
    for idx, c in enumerate(cases, start=1):
        res = evaluate_case(pipeline, c, with_llm=args.with_llm, max_tokens=args.max_tokens)
        results.append(res)
        mark = "PASS" if res["passed"] else "FAIL"
        if args.with_llm:
            print(
                f"  [{idx:02d}/20 {mark}] {res['id']} ({res['group']:17s}) | refusal={str(res['gated_refusal']):5s} "
                f"| top3={','.join(res['top3_ids']) or '(none)':18s} | faith={res['faithfulness']:.2f} "
                f"| gen={res['generation_ms']/1000:.1f}s | total={res['latency_ms']/1000:.1f}s",
                flush=True,
            )
        else:
            print(
                f"  [{mark}] {res['id']} ({res['group']:17s}) | refusal={str(res['gated_refusal']):5s} "
                f"| top3={','.join(res['top3_ids']) or '(none)':20s} | score={res['top_score']:.4f} | {res['latency_ms']:.0f}ms",
                flush=True,
            )
        if not res["passed"]:
            for err in res["failures"]:
                print(f"         -> {err}", flush=True)

        # Lưu checkpoint sau mỗi ca để không mất dữ liệu nếu LLM lâu
        write_markdown_report(args.round, args.note, results, md_path, with_llm=args.with_llm)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "round": args.round,
                    "with_llm": args.with_llm,
                    "note": args.note,
                    "passed": sum(1 for r in results if r["passed"]),
                    "total": len(results),
                    "results": results,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )

    passed = sum(1 for r in results if r["passed"])
    print(f"\n=== ĐỢT {args.round} TỔNG KẾT: {passed}/{len(results)} PASS ({passed/len(results)*100:.1f}%) ===", flush=True)
    print(f"[Report] Đã lưu báo cáo: {md_path} và {json_path}", flush=True)


if __name__ == "__main__":
    main()

