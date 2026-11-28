"""app.py — Giao diện Chat Web Hệ thống Chẩn đoán RAG ICD-10 (Streamlit).

Hỗ trợ hội thoại nhiều lượt (multi-turn):
- Người dùng có thể mô tả triệu chứng, trả lời các câu hỏi sàng lọc của AI,
  và bổ sung triệu chứng liên tục trong cùng một phiên khám.
- Hệ thống tự động tổng hợp triệu chứng xuyên suốt các lượt (có thể bật/tắt
  hoặc bấm "Ca bệnh mới" để bắt đầu cuộc trò chuyện mới).

Khởi chạy:
    streamlit run app.py

Yêu cầu: Ollama đang chạy tại http://localhost:11434 với model qwen2.5:7b.
"""

import html
from typing import Any, Dict, List, Optional

import streamlit as st

from src.llm_client import (
    DEFAULT_OLLAMA_MODEL,
    DEFAULT_OLLAMA_URL,
    OllamaClient,
)

# ------------------------------------------------------------------ #
#  CẤU HÌNH TRANG                                                      #
# ------------------------------------------------------------------ #

st.set_page_config(
    page_title="Hệ thống Chẩn đoán ICD-10 | RAG Chat",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------ #
#  CUSTOM CSS                                                           #
# ------------------------------------------------------------------ #

st.markdown(
    """
    <style>
    /* Tiêu đề chính */
    .main-header {
        background: linear-gradient(135deg, #1a73e8 0%, #0d47a1 100%);
        color: white;
        padding: 1.0rem 1.8rem;
        border-radius: 12px;
        margin-bottom: 1.2rem;
        text-align: center;
    }
    .main-header h1 { margin: 0; font-size: 1.65rem; }
    .main-header p  { margin: 0.25rem 0 0; opacity: 0.9; font-size: 0.9rem; }

    /* Thẻ bệnh */
    .disease-card {
        border: 1px solid #e0e0e0;
        border-left: 5px solid #1a73e8;
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.8rem;
        background: #fafafa;
        color: #1f2937;
    }
    .disease-card.rank-1 { border-left-color: #34a853; background: #f6fef9; }
    .disease-card.rank-2 { border-left-color: #fbbc04; background: #fffef5; }
    .disease-card.rank-3 { border-left-color: #ea4335; background: #fff8f7; }

    /* ICD code badge */
    .icd-badge {
        display: inline-block;
        background: #1a73e8;
        color: white;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: bold;
        margin-right: 8px;
    }

    /* Score bar */
    .score-bar-container { margin: 6px 0; }
    .score-label { font-size: 0.8rem; color: #555; }

    /* Gated refusal box */
    .refusal-box {
        background: #fff3cd;
        border: 1px solid #ffc107;
        border-left: 5px solid #ff9800;
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.6rem;
        color: #5c4000;
    }

    /* Citation excerpt */
    .citation-excerpt {
        background: #f1f3f4;
        border-left: 3px solid #9e9e9e;
        padding: 0.5rem 0.8rem;
        border-radius: 4px;
        font-size: 0.84rem;
        color: #333;
        margin-top: 4px;
        white-space: pre-wrap;
    }

    /* Metric chip */
    .metric-chip {
        display: inline-block;
        background: #e8f0fe;
        color: #1a73e8;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        margin: 2px 3px;
    }

    /* Context pill */
    .context-pill {
        background: #eef2ff;
        border-left: 3px solid #4f46e5;
        color: #312e81;
        padding: 0.45rem 0.75rem;
        border-radius: 6px;
        font-size: 0.82rem;
        margin-bottom: 0.6rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ #
#  KHỞI TẠO SESSION STATE                                               #
# ------------------------------------------------------------------ #

if "messages" not in st.session_state:
    st.session_state["messages"] = []  # List[Dict[str, Any]]
if "pending_prompt" not in st.session_state:
    st.session_state["pending_prompt"] = None

# ------------------------------------------------------------------ #
#  LOAD PIPELINE (cache — chỉ tải 1 lần)                               #
# ------------------------------------------------------------------ #

INDEX_DIR = "data/index"
CORPUS_PATH = "data/corpus_master.json"


@st.cache_resource(show_spinner="⏳ Đang tải mô hình embedding và chỉ mục y khoa...")
def load_pipeline():
    """Khởi tạo AdvancedRAGPipeline một lần duy nhất."""
    import os
    from src.rag_pipeline import AdvancedRAGPipeline

    required_files = [
        os.path.join(INDEX_DIR, "bm25_index.json"),
        os.path.join(INDEX_DIR, "embeddings.npy"),
        os.path.join(INDEX_DIR, "metadata.json"),
    ]
    missing = [p for p in required_files if not os.path.exists(p)]
    if missing:
        raise FileNotFoundError(
            f"Chưa tìm thấy chỉ mục tìm kiếm ({', '.join(missing)}). "
            "Nếu bạn vừa clone/pull dự án, hãy chạy 1 lần lệnh: "
            "python tools/build_indices.py"
        )

    return AdvancedRAGPipeline.from_index_dir(
        index_dir=INDEX_DIR,
        corpus_master_path=CORPUS_PATH,
        reranker_mode="clinical_cross",
        embedder_device="cpu",
        local_files_only=True,
        retrieval_pool_k=400,
        rrf_k=60,
        final_top_k=3,
        min_rerank_score=0.12,
    )


def build_effective_query(
    messages: List[Dict[str, Any]],
    new_user_text: str,
    keep_context: bool,
) -> str:
    """Tổng hợp triệu chứng từ các lượt hợp lệ trước đó + lượt hiện tại.

    Nếu một lượt trước bị từ chối an toàn (ngoài phạm vi y khoa), không gộp lượt đó
    vào ngữ cảnh truy xuất để tránh làm nhiễu câu hỏi y khoa mới.
    """
    clean_new = new_user_text.strip()
    if not keep_context or not messages:
        return clean_new

    prior_valid_user_turns: List[str] = []
    # Duyệt từng cặp (user -> assistant) trong lịch sử
    idx = 0
    while idx < len(messages):
        msg = messages[idx]
        if msg.get("role") == "user":
            next_msg = messages[idx + 1] if (idx + 1) < len(messages) else None
            was_refused = bool(
                next_msg
                and next_msg.get("role") == "assistant"
                and (next_msg.get("result") or {}).get("gated_refusal", False)
            )
            if not was_refused:
                text = str(msg.get("content", "")).strip()
                if text:
                    prior_valid_user_turns.append(text)
        idx += 1

    # Giới hạn 4 lượt gần nhất để tránh query quá dài
    recent_turns = prior_valid_user_turns[-4:]
    if not recent_turns:
        return clean_new

    return "; ".join(recent_turns + [clean_new])


def render_latency_chips(latency: Dict[str, Any]) -> None:
    """Hiển thị các thẻ thời gian xử lý gọn gàng."""
    if not latency:
        return
    total_ms = float(latency.get("total_ms", 0.0))
    rw_ms = float(latency.get("rewrite_ms", 0.0))
    retr_ms = float(latency.get("retrieval_total_ms", 0.0))
    gen_ms = float(latency.get("generation_ms", 0.0))
    rw_chip = f"<span class='metric-chip'>🧠 Chuẩn hóa: {rw_ms / 1000:.1f}s</span>" if rw_ms > 0 else ""
    st.markdown(
        f"<div style='margin-top:6px'>"
        f"<span class='metric-chip'>⏱ Tổng: {total_ms / 1000:.1f}s</span>"
        f"{rw_chip}"
        f"<span class='metric-chip'>🔍 Truy xuất: {retr_ms / 1000:.1f}s</span>"
        f"<span class='metric-chip'>🤖 Sinh văn bản: {gen_ms / 1000:.1f}s</span>"
        f"</div>",
        unsafe_allow_html=True,
    )


def render_evidence_cards(result: Optional[Dict[str, Any]]) -> None:
    """Hiển thị Top-3 thẻ bằng chứng lâm sàng từ kết quả RAG."""
    if not result:
        st.markdown(
            """
            <div style="color:#9e9e9e; text-align:center; margin-top:3rem;">
              <p style="font-size:3rem">🩺</p>
              <p>Nhập triệu chứng ở khung chat bên dưới<br>
              để xem bằng chứng lâm sàng ICD-10 tại đây.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    gated = bool(result.get("gated_refusal", False))
    citations_list = result.get("citations", [])

    if gated or not citations_list:
        st.info("Không có tài liệu nào đủ ngưỡng tin cậy làm bằng chứng lâm sàng cho lượt này.")
        return

    rank_classes = ["rank-1", "rank-2", "rank-3"]
    rank_icons = ["🥇", "🥈", "🥉"]

    for idx, cit in enumerate(citations_list[:3]):
        icd_code = html.escape(str(cit.get("disease_id", "?")))
        title = html.escape(str(cit.get("disease_name", "")))
        section = html.escape(str(cit.get("section_title", "")))
        score = float(cit.get("score", 0.0))
        raw_excerpt = str(cit.get("excerpt", ""))
        excerpt = html.escape(raw_excerpt[:380])
        suffix = "..." if len(raw_excerpt) > 380 else ""
        rank_cls = rank_classes[idx] if idx < 3 else ""
        rank_icon = rank_icons[idx] if idx < 3 else "📄"

        st.markdown(
            f"""<div class="disease-card {rank_cls}">
            <div>
              <span class="icd-badge">{icd_code}</span>
              <strong>{rank_icon} {title}</strong>
            </div>
            <div style="font-size:0.82rem; color:#555; margin-top:4px;">
              📂 {section}
            </div>
            <div class="score-bar-container">
              <span class="score-label">Điểm liên quan: <strong>{score:.4f}</strong></span>
            </div>
            <div class="citation-excerpt">{excerpt}{suffix}</div>
            </div>""",
            unsafe_allow_html=True,
        )


# ------------------------------------------------------------------ #
#  SIDEBAR                                                              #
# ------------------------------------------------------------------ #

with st.sidebar:
    st.markdown("## 💬 Phiên hội thoại")
    if st.button("🆕 Bắt đầu ca bệnh mới", type="primary", use_container_width=True):
        st.session_state["messages"] = []
        st.session_state["pending_prompt"] = None
        st.rerun()

    keep_context = st.toggle(
        "🔗 Giữ ngữ cảnh các lượt trước",
        value=True,
        help=(
            "Bật: Gộp triệu chứng các lượt trước với câu trả lời bổ sung của bạn "
            "để thu hẹp chẩn đoán.\n"
            "Tắt: Mỗi tin nhắn được phân tích độc lập như một ca mới."
        ),
    )

    st.markdown("---")
    st.markdown("## ⚙️ Cấu hình RAG")

    config_mode = st.selectbox(
        "Chế độ RAG",
        options=["M4_full_advanced", "M3_hybrid_rrf", "M2_naive_dense"],
        index=0,
        help=(
            "M4: Hybrid + RRF + Reranker + Chống bịa mã (tốt nhất)\n"
            "M3: Hybrid + RRF\n"
            "M2: Chỉ Dense Vector Search"
        ),
    )

    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.0, step=0.05)
    max_tokens = st.slider("Max Tokens", min_value=256, max_value=2048, value=768, step=128)
    use_query_rewriter = st.toggle(
        "🧠 Chuẩn hóa câu hỏi bằng LLM (Query Rewriter)",
        value=False,
        help=(
            "Bật: Dùng LLM cục bộ dịch tiếng địa phương/dân gian sang triệu chứng lâm sàng chuẩn & tách CÓ/KHÔNG "
            "trước khi tìm kiếm (không cần sửa từ điển). Khuyến nghị bật khi chạy trên máy có GPU (~2s); trên CPU sẽ cộng thêm thời gian chuẩn hóa."
        ),
    )

    st.markdown("---")
    st.markdown("## 🤖 Máy chủ LLM (Ollama)")
    ollama_mode = st.radio(
        "Chọn địa chỉ Ollama Server:",
        options=[
            f"Localhost Offline ({DEFAULT_OLLAMA_URL})",
            "Remote Ollama URL (tự nhập — vd GPU Server / Colab)",
        ],
        index=0,
    )
    if ollama_mode.startswith("Localhost"):
        llm_base_url = DEFAULT_OLLAMA_URL
    else:
        custom_url = st.text_input(
            "Nhập Ollama URL",
            value=st.session_state.get("custom_ollama_url", ""),
            placeholder="https://xxxx.trycloudflare.com",
            help="Dán URL máy chủ Ollama từ xa (vd Google Colab GPU T4 hoặc máy chủ GPU nội bộ).",
        ).strip().rstrip("/")
        st.session_state["custom_ollama_url"] = custom_url
        llm_base_url = custom_url or DEFAULT_OLLAMA_URL
        if not custom_url:
            st.caption("⚠️ Chưa nhập URL từ xa — đang tạm dùng mặc định localhost.")

    llm_model = st.text_input("Model Ollama", value=DEFAULT_OLLAMA_MODEL).strip() or DEFAULT_OLLAMA_MODEL

    if st.button("🔌 Kiểm tra kết nối Ollama", use_container_width=True):
        try:
            probe_client = OllamaClient(base_url=llm_base_url, model=llm_model, timeout=15)
            models = probe_client.list_models()
            has_model = any(m == llm_model or m.startswith(f"{llm_model}:") for m in models)
            if has_model:
                st.success(f"✅ Kết nối OK! Model `{llm_model}` đã sẵn sàng.")
            else:
                st.warning(f"⚠️ Đã kết nối tới server nhưng chưa thấy `{llm_model}`. Có sẵn: {', '.join(models) or '(trống)'}")
        except Exception as exc:
            st.error(f"❌ Không kết nối được tới `{llm_base_url}`: {exc}")

    st.markdown("---")
    st.markdown("### 📋 Ví dụ triệu chứng (nhấn để hỏi ngay)")
    example_queries = [
        "tôi cảm thấy cơ thể nóng hừng hực, đau đầu, chóng mặt",
        "da tôi ngứa, đặc biệt ngứa ở lòng bàn tay",
        "tôi ho nhiều, khó thở, đau tức ngực",
        "bụng tôi đau âm ỉ vùng thượng vị, buồn nôn",
        "tôi thường xuyên mệt mỏi, da xanh xao, hoa mắt",
        "mắt tôi bị đau và trở nên đỏ, sưng tấy",  # out-of-domain test
    ]
    for i, q in enumerate(example_queries):
        if st.button(q, key=f"example_btn_{i}", use_container_width=True):
            st.session_state["pending_prompt"] = q
            st.rerun()

    st.markdown("---")
    st.markdown(
        f"<small>🔒 Retrieval 100% offline (bkai-vi-bi-encoder + BM25) · LLM: <code>{html.escape(llm_model)}</code></small>",
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------ #
#  HEADER                                                               #
# ------------------------------------------------------------------ #

st.markdown(
    """
    <div class="main-header">
      <h1>🏥 Trợ lý Chẩn đoán Hỗ trợ ICD-10 (RAG Chat)</h1>
      <p>Hội thoại liên tục theo triệu chứng · Trích dẫn trực tiếp danh mục Bộ Y tế · Chỉ mang tính tham khảo</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ #
#  NHẬN INPUT TỪ KHUNG CHAT HOẶC NÚT VÍ DỤ                              #
# ------------------------------------------------------------------ #

chat_input_text = st.chat_input(
    "Nhập triệu chứng hoặc trả lời câu hỏi sàng lọc của bác sĩ AI..."
)

incoming_query: Optional[str] = None
if chat_input_text and chat_input_text.strip():
    incoming_query = chat_input_text.strip()
elif st.session_state.get("pending_prompt"):
    incoming_query = str(st.session_state["pending_prompt"]).strip()
    st.session_state["pending_prompt"] = None

# ------------------------------------------------------------------ #
#  MAIN LAYOUT: 2 CỘT (Chat bên trái | Bằng chứng bên phải)            #
# ------------------------------------------------------------------ #

col_chat, col_evidence = st.columns([1.25, 1.0], gap="large")

with col_chat:
    st.markdown("### 💬 Hội thoại lâm sàng")

    # Tin nhắn chào mở đầu nếu chưa có lịch sử
    if not st.session_state["messages"] and not incoming_query:
        with st.chat_message("assistant", avatar="🩺"):
            st.markdown(
                "Xin chào! Tôi là trợ lý AI hỗ trợ sàng lọc bệnh theo danh mục **ICD-10 Bộ Y tế**.\n\n"
                "- Hãy mô tả các triệu chứng bạn đang gặp ở khung chat phía dưới (hoặc chọn 1 ví dụ ở thanh bên trái).\n"
                "- Sau khi tôi phân tích và đặt câu hỏi sàng lọc, bạn có thể **nhắn tiếp để bổ sung thông tin** — "
                "hệ thống sẽ tự động ghi nhớ triệu chứng các lượt trước.\n"
                "- Khi muốn hỏi sang một ca bệnh khác, bấm **🆕 Bắt đầu ca bệnh mới** ở thanh bên trái."
            )

    # Hiển thị toàn bộ lịch sử hội thoại
    for msg in st.session_state["messages"]:
        role = msg["role"]
        avatar = "🧑" if role == "user" else "🩺"
        with st.chat_message(role, avatar=avatar):
            if role == "user":
                st.markdown(msg["content"])
            else:
                eff_q = msg.get("effective_query")
                res = msg.get("result") or {}
                rw_info = res.get("rewrite_info") or {}
                if rw_info.get("used_rewriter") and not rw_info.get("fallback", True):
                    rw_q = html.escape(str(rw_info.get("rewritten_query", "")))
                    st.markdown(
                        f"<div class='context-pill'>🧠 <strong>Query Rewriter chuẩn hóa:</strong> {rw_q}</div>",
                        unsafe_allow_html=True,
                    )
                pos_clauses = res.get("positive_clauses") or []
                neg_clauses = res.get("negated_clauses") or []
                if neg_clauses:
                    pos_html = html.escape("; ".join(pos_clauses)) if pos_clauses else "(chưa có)"
                    neg_html = html.escape("; ".join(neg_clauses))
                    st.markdown(
                        f"<div class='context-pill'>"
                        f"✅ <strong>Triệu chứng CÓ:</strong> {pos_html}<br>"
                        f"❌ <strong>Triệu chứng KHÔNG CÓ (đã loại trừ):</strong> {neg_html}"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                elif eff_q and eff_q != msg.get("raw_user_query"):
                    safe_eff = html.escape(eff_q)
                    st.markdown(
                        f"<div class='context-pill'>🔗 <strong>Triệu chứng tổng hợp:</strong> {safe_eff}</div>",
                        unsafe_allow_html=True,
                    )

                if res.get("all_negated", False):
                    st.markdown(msg["content"])
                elif res.get("gated_refusal", False):
                    st.markdown(
                        """<div class="refusal-box">
                        ⚠️ <strong>Ngoài phạm vi dữ liệu y tế hoặc chưa đủ bằng chứng</strong><br>
                        Hệ thống không tìm thấy bệnh án ICD-10 khớp đủ tin cậy trong kho dữ liệu hiện có.
                        Bạn có thể mô tả chi tiết hơn các triệu chứng cơ năng/thực thể hoặc thăm khám trực tiếp bác sĩ chuyên khoa.
                        </div>""",
                        unsafe_allow_html=True,
                    )
                    if msg.get("content"):
                        with st.expander("Xem chi tiết thông báo an toàn AI"):
                            st.markdown(msg["content"])
                else:
                    st.markdown(msg["content"])

                render_latency_chips(res.get("latency_ms", {}))

    # Nếu vừa có câu hỏi mới → xử lý ngay trong luồng chat
    if incoming_query:
        effective_query = build_effective_query(
            st.session_state["messages"],
            incoming_query,
            keep_context=keep_context,
        )

        # Hiển thị tin nhắn user vừa gửi
        st.session_state["messages"].append({"role": "user", "content": incoming_query})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(incoming_query)

        # Chạy pipeline & hiển thị phản hồi AI
        with st.chat_message("assistant", avatar="🩺"):
            if effective_query != incoming_query:
                safe_eff = html.escape(effective_query)
                st.markdown(
                    f"<div class='context-pill'>🔗 <strong>Triệu chứng tổng hợp:</strong> {safe_eff}</div>",
                    unsafe_allow_html=True,
                )

            with st.spinner("🔄 Đang truy xuất kho tri thức ICD-10 và phân tích lâm sàng..."):
                try:
                    pipeline = load_pipeline()
                    pipeline.llm_client = OllamaClient(
                        base_url=llm_base_url,
                        model=llm_model,
                    )
                    result = pipeline.answer(
                        query=effective_query,
                        config_mode=config_mode,
                        temperature=temperature,
                        seed=42,
                        max_tokens=max_tokens,
                        use_query_rewriter=use_query_rewriter,
                    )
                    answer_text = result.get("answer", "")
                    st.session_state["messages"].append(
                        {
                            "role": "assistant",
                            "content": answer_text,
                            "result": result,
                            "raw_user_query": incoming_query,
                            "effective_query": effective_query,
                        }
                    )
                except Exception as exc:
                    err_text = f"❌ Lỗi hệ thống khi xử lý: `{exc}`\n\nVui lòng kiểm tra Ollama (`qwen2.5:7b`) đang chạy."
                    st.session_state["messages"].append(
                        {
                            "role": "assistant",
                            "content": err_text,
                            "result": {"gated_refusal": False, "citations": [], "latency_ms": {}},
                            "raw_user_query": incoming_query,
                            "effective_query": effective_query,
                        }
                    )

        st.rerun()


# ===================== CỘT PHẢI: Evidence Panel ====================== #
with col_evidence:
    st.markdown("### 📚 Bằng chứng lâm sàng")

    # Thu thập danh sách các lượt trả lời có kết quả
    assistant_turns = [
        (i, m) for i, m in enumerate(st.session_state["messages"]) if m.get("role") == "assistant"
    ]

    if not assistant_turns:
        render_evidence_cards(None)
    else:
        if len(assistant_turns) > 1:
            turn_labels = [
                f"Lượt {idx + 1}: {m.get('raw_user_query', '')[:45]}..."
                if len(m.get("raw_user_query", "")) > 45
                else f"Lượt {idx + 1}: {m.get('raw_user_query', '')}"
                for idx, (_, m) in enumerate(assistant_turns)
            ]
            selected_idx = st.selectbox(
                "Xem bằng chứng của lượt hỏi:",
                options=list(range(len(assistant_turns))),
                index=len(assistant_turns) - 1,
                format_func=lambda i: turn_labels[i],
            )
            chosen_msg = assistant_turns[selected_idx][1]
        else:
            chosen_msg = assistant_turns[-1][1]

        render_evidence_cards(chosen_msg.get("result"))


# ------------------------------------------------------------------ #
#  FOOTER                                                               #
# ------------------------------------------------------------------ #

st.markdown("---")
st.markdown(
    """
    <div style="text-align:center; color:#9e9e9e; font-size:0.8rem; margin-top:0.3rem;">
    ⚠️ <strong>CẢNH BÁO Y TẾ</strong>: Kết quả chỉ mang tính <em>tham khảo hỗ trợ sàng lọc</em>,
    không thay thế chẩn đoán của bác sĩ chuyên khoa.
    </div>
    """,
    unsafe_allow_html=True,
)
