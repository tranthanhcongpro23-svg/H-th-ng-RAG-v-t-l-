import os
import re
import json
import math
import uuid
import html
import pandas as pd
from PIL import Image
from dotenv import load_dotenv
from google import genai
import streamlit as st

# ==========================================
# 1. CẤU HÌNH TRANG & CSS CHUẨN MẪU PHYSICAL AI
# ==========================================
st.set_page_config(
    page_title="PHYSICAL AI - Trợ lý Vật lý",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Nền chính Xanh Navy đậm */
    .stApp {
        background-color: #081C2E;
        color: #F1F5F9;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Ẩn hoàn toàn dòng chữ nhỏ "Press Enter to submit form" / "Press Enter to apply" */
    [data-testid="InputInstructions"] {
        display: none !important;
    }

    /* Thanh bên trái (Sidebar) Navy tối hơn một tông */
    [data-testid="stSidebar"] {
        background-color: #051320;
        border-right: 1px solid rgba(56, 189, 248, 0.14);
    }
    [data-testid="stSidebar"] * {
        color: #E2E8F0;
    }

    /* Header trong Sidebar: Logo + Badge xanh lá */
    .sidebar-brand {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 4px 2px 16px 2px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 16px;
    }
    .brand-left {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.15rem;
        font-weight: 700;
        color: #FFFFFF !important;
    }
    .brand-badge {
        background-color: rgba(16, 185, 129, 0.18);
        color: #34D399 !important;
        border: 1px solid rgba(52, 211, 153, 0.35);
        font-size: 0.72rem;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 999px;
    }

    /* Nhãn mục Không gian học tập */
    .sidebar-section-label {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.8px;
        color: #94A3B8 !important;
        margin: 18px 0 8px 4px;
    }

    /* Menu item trong Sidebar */
    .sidebar-menu-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 10px;
        border-radius: 8px;
        font-size: 0.94rem;
        color: #E2E8F0 !important;
        margin-bottom: 4px;
        background: transparent;
    }
    .sidebar-empty-history {
        font-size: 0.82rem;
        color: #64748B !important;
        padding: 2px 12px 10px 12px;
        font-style: italic;
    }

    /* Nút trong Sidebar */
    [data-testid="stSidebar"] .stButton > button {
        background-color: #0D2740 !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(56, 189, 248, 0.22) !important;
        border-radius: 10px;
        font-weight: 500;
        font-size: 0.9rem;
        padding: 0.45rem 0.7rem;
        justify-content: flex-start !important;
        text-align: left;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background-color: #143A5E !important;
        border-color: #38BDF8 !important;
    }
    [data-testid="stSidebar"] .stButton > button p {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        margin: 0;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background-color: #164873 !important;
        border: 1px solid #38BDF8 !important;
        font-weight: 600;
    }

    /* Nút bấm chung trong vùng chính */
    [data-testid="stMainBlockContainer"] .stButton button {
        background-color: #10324F !important;
        border: 1px solid rgba(56, 189, 248, 0.45) !important;
        border-radius: 8px !important;
    }
    [data-testid="stMainBlockContainer"] .stButton button p {
        color: #F8FAFC !important;
        font-weight: 600 !important;
        font-size: 0.98rem !important;
    }
    [data-testid="stMainBlockContainer"] .stButton button:hover {
        background-color: #164873 !important;
        border-color: #38BDF8 !important;
    }

    /* Nút chính nổi bật */
    [data-testid="stMainBlockContainer"] .stButton button[kind="primary"] {
        background-color: #38BDF8 !important;
        border: 2px solid #7DD3FC !important;
    }
    [data-testid="stMainBlockContainer"] .stButton button[kind="primary"] p {
        color: #051320 !important;
        font-weight: 800 !important;
    }
    [data-testid="stMainBlockContainer"] .stButton button[kind="primary"]:hover {
        background-color: #7DD3FC !important;
    }

    /* Nút Tải PDF: Ô vuông nhỏ gọn góc phải, màu Cyan sáng, chữ đen đậm */
    [data-testid="stElementContainer"]:has([data-testid="stDownloadButton"]),
    .element-container:has([data-testid="stDownloadButton"]),
    [data-testid="stDownloadButton"] {
        width: 100% !important;
        display: flex !important;
        justify-content: flex-end !important;
    }
    [data-testid="stDownloadButton"] button {
        background-color: #38BDF8 !important;
        border: 2px solid #7DD3FC !important;
        border-radius: 8px !important;
        width: 105px !important;
        min-width: 105px !important;
        height: 46px !important;
        padding: 0 8px !important;
        box-shadow: 0 3px 10px rgba(56, 189, 248, 0.35) !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stDownloadButton"] button p,
    [data-testid="stDownloadButton"] button span {
        color: #051320 !important;
        font-weight: 800 !important;
        font-size: 0.95rem !important;
        margin: 0 !important;
    }
    [data-testid="stDownloadButton"] button:hover {
        background-color: #7DD3FC !important;
        border-color: #E0F2FE !important;
        transform: translateY(-1px);
    }

    /* Ô nhập văn bản & nhãn trong vùng chính (bỏ viền đỏ khi focus) */
    section[data-testid="stMain"] [data-testid="stTextInput"] div[data-baseweb="input"],
    section[data-testid="stMain"] [data-testid="stTextInput"] div[data-baseweb="base-input"] {
        background-color: #F8FAFC !important;
        border: 1.5px solid #38BDF8 !important;
        border-radius: 10px !important;
        box-shadow: none !important;
    }
    section[data-testid="stMain"] [data-testid="stTextInput"] input {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        border: none !important;
        font-size: 1.05rem !important;
    }
    section[data-testid="stMain"] label p {
        color: #E2E8F0 !important;
        font-weight: 600 !important;
        font-size: 1.02rem !important;
    }

    /* Thẻ khung viền (SGK & Câu hỏi Quiz) */
    section[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #0E2A44 !important;
        border: 1px solid rgba(56, 189, 248, 0.24) !important;
        border-radius: 14px !important;
        padding: 16px 20px !important;
        margin-bottom: 16px !important;
    }

    /* Ô TRI THỨC GỢI Ý (EXPANDER): Tone Navy-Vàng dịu mắt, chữ to rõ */
    .quiz-hint-box {
        display: inline-block;
        max-width: 100%;
        background-color: #0A2238;
        border: 1px solid rgba(251, 191, 36, 0.5);
        border-radius: 8px;
        margin: 4px 0 12px 0;
        overflow: hidden;
    }
    .quiz-hint-box[open] {
        display: block;
    }
    .quiz-hint-box summary {
        background-color: #133554;
        color: #FDE68A;
        font-weight: 600;
        font-size: 0.9rem;
        line-height: 1.3;
        padding: 6px 12px;
        cursor: pointer;
        list-style: none;
        user-select: none;
    }
    .quiz-hint-box summary::-webkit-details-marker {
        display: none;
    }
    .quiz-hint-box summary::before {
        content: "▸ ";
        color: #FDE68A;
        margin-right: 4px;
    }
    .quiz-hint-box[open] summary::before {
        content: "▾ ";
    }
    .quiz-hint-box summary:hover {
        background-color: #1A4469;
    }
    .quiz-hint-box[open] summary {
        background-color: #163E63;
        border-bottom: 1px solid rgba(251, 191, 36, 0.28);
    }
    .quiz-hint-content {
        padding: 10px 14px;
        color: #FEF3C7;
        font-size: 1rem;
        line-height: 1.6;
        background-color: #0A2238;
    }

    /* Fix nền tối cho các st.expander khác (như mục xem bằng chứng trong Chat) */
    [data-testid="stExpander"],
    [data-testid="stExpander"] details {
        background-color: #0A2238 !important;
        border: 1px solid rgba(56, 189, 248, 0.35) !important;
        border-radius: 10px !important;
    }
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary:hover,
    [data-testid="stExpander"] summary:focus,
    [data-testid="stExpander"] details[open] > summary {
        background-color: #133554 !important;
        color: #F8FAFC !important;
    }
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary svg {
        color: #F8FAFC !important;
        fill: #F8FAFC !important;
    }
    [data-testid="stExpanderDetails"] {
        background-color: #0A2238 !important;
        color: #F1F5F9 !important;
    }

    /* Đáp án A, B, C, D: Chữ TO rõ, trắng sáng nổi bật trên nền Navy */
    [data-testid="stRadio"] div[role="radiogroup"],
    div[role="radiogroup"] {
        gap: 12px !important;
        margin-top: 6px !important;
    }
    label[data-baseweb="radio"] {
        align-items: center !important;
    }
    label[data-baseweb="radio"] > div:last-child,
    label[data-baseweb="radio"] > div:last-child *,
    [data-testid="stRadio"] [data-testid="stMarkdownContainer"] p,
    div[role="radiogroup"] label p {
        color: #F8FAFC !important;
        font-size: 1.28rem !important;
        font-weight: 500 !important;
        line-height: 1.6 !important;
    }

    /* Thẻ Kho tri thức hiện có */
    .knowledge-card {
        background-color: #0D2740;
        border: 1px solid rgba(56, 189, 248, 0.18);
        border-radius: 12px;
        padding: 14px 16px;
        margin-top: 16px;
    }
    .knowledge-label {
        font-size: 0.72rem;
        color: #94A3B8 !important;
        letter-spacing: 0.6px;
        margin-bottom: 6px;
    }
    .knowledge-num {
        font-size: 1.55rem;
        font-weight: 700;
        color: #38BDF8 !important;
        line-height: 1.2;
    }
    .knowledge-sub {
        font-size: 0.8rem;
        color: #CBD5E1 !important;
        margin-top: 4px;
    }

    /* Màn hình chào ở giữa */
    .welcome-box {
        text-align: center;
        margin-top: 20vh;
        margin-bottom: 2.5rem;
    }
    .welcome-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: 3px;
        margin-top: 14px;
    }

    /* Tiêu đề trang SGK & Quiz: CHỮ TO RÕ */
    .sgk-header {
        margin-bottom: 1.2rem;
        padding-bottom: 0.9rem;
        border-bottom: 1px solid rgba(56, 189, 248, 0.22);
    }
    .sgk-header h2 {
        color: #FFFFFF;
        margin: 0 0 8px 0;
        font-size: 1.85rem;
    }
    .sgk-header p {
        color: #CBD5E1;
        margin: 0;
        font-size: 1.08rem;
        line-height: 1.55;
    }
    .sgk-row-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
    }
    .sgk-grade-badge {
        background-color: rgba(56, 189, 248, 0.18);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.45);
        font-size: 0.85rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
    }
    .sgk-row-meta {
        font-size: 0.92rem;
        color: #94A3B8;
    }

    /* Hộp câu hỏi & kết quả Quiz: FONT CHỮ TO RÕ */
    .quiz-topic-tag {
        display: inline-block;
        background-color: rgba(56, 189, 248, 0.16);
        color: #7DD3FC;
        border: 1px solid rgba(56, 189, 248, 0.38);
        font-size: 0.9rem;
        font-weight: 600;
        padding: 3px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .quiz-q-title {
        font-size: 1.32rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 12px;
        line-height: 1.6;
    }
    .quiz-stats-bar {
        background: linear-gradient(135deg, #0E2A44 0%, #143A5E 100%);
        border: 1px solid rgba(56, 189, 248, 0.45);
        border-radius: 12px;
        padding: 14px 20px;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
        color: #E2E8F0;
        font-size: 1.1rem;
    }
    .quiz-stats-bar b {
        color: #38BDF8;
    }
    .quiz-result-ok {
        background-color: rgba(16, 185, 129, 0.16);
        border-left: 4px solid #10B981;
        padding: 14px 18px;
        border-radius: 10px;
        margin-top: 12px;
        color: #ECFDF5;
        font-size: 1.15rem;
        line-height: 1.65;
    }
    .quiz-result-err {
        background-color: rgba(239, 68, 68, 0.16);
        border-left: 4px solid #EF4444;
        padding: 14px 18px;
        border-radius: 10px;
        margin-top: 12px;
        color: #FEF2F2;
        font-size: 1.15rem;
        line-height: 1.65;
    }

    /* ======================================================
       KHUNG CHATBOT NỔI DẠNG MESSENGER (THU NHỎ ICON <-> PHÓNG TO BOX)
       
       ====================================================== */
    /* Bong bóng icon tròn khi thu nhỏ ở góc dưới bên phải */
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab,
    .st-key-quiz_mess_fab {
        position: fixed !important;
        bottom: 76px !important;
        right: 24px !important;
        width: auto !important;
        z-index: 99999 !important;
    }
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button,
    .st-key-quiz_mess_fab button {
        position: relative !important;
        width: 58px !important;
        height: 58px !important;
        min-width: 58px !important;
        min-height: 58px !important;
        border-radius: 50% !important;
        padding: 0 !important;
        background: linear-gradient(135deg, #0284C7 0%, #38BDF8 100%) !important;
        border: 2px solid #BAE6FD !important;
        box-shadow: 0 6px 22px rgba(56, 189, 248, 0.55) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button:hover,
    .st-key-quiz_mess_fab button:hover {
        transform: scale(1.08) !important;
        box-shadow: 0 10px 28px rgba(56, 189, 248, 0.78) !important;
        background: linear-gradient(135deg, #0369A1 0%, #7DD3FC 100%) !important;
        border-color: #E0F2FE !important;
    }
    /* Ẩn toàn bộ nội dung con bên trong nút để không đẩy lệch icon */
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button > *,
    .st-key-quiz_mess_fab button > * {
        display: none !important;
    }
    /* Căn tuyệt đối icon SVG trắng vào tâm hình tròn */
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button::after,
    .st-key-quiz_mess_fab button::after {
        content: "";
        position: absolute !important;
        top: 50% !important;
        left: 50% !important;
        transform: translate(-50%, -50%) !important;
        pointer-events: none;
        width: 30px;
        height: 30px;
        background-repeat: no-repeat;
        background-position: center;
        background-size: contain;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='white'%3E%3Cpath d='M12 3C6.5 3 2 6.8 2 11.5c0 2.5 1.3 4.8 3.4 6.4-.2 1.4-.9 2.7-1.7 3.5-.2.2-.1.6.2.6 1.8 0 3.7-.6 5.1-1.5.9.2 2 .4 3 .4 5.5 0 10-3.8 10-8.4S17.5 3 12 3z'/%3E%3Ccircle cx='8' cy='11.5' r='1.35' fill='%230284C7'/%3E%3Ccircle cx='12' cy='11.5' r='1.35' fill='%230284C7'/%3E%3Ccircle cx='16' cy='11.5' r='1.35' fill='%230284C7'/%3E%3C/svg%3E");
    }

    /* Cửa sổ popup Messenger khi phóng to (ghim nổi ở góc dưới phải, phía trên Manage app) */
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_popup,
    .st-key-quiz_mess_popup {
        position: fixed !important;
        bottom: 72px !important;
        right: 24px !important;
        width: 420px !important;
        max-width: calc(100vw - 28px) !important;
        z-index: 99999 !important;
        background-color: #0B2239 !important;
        border: 1.5px solid #38BDF8 !important;
        border-radius: 16px !important;
        box-shadow: 0 16px 46px rgba(0, 0, 0, 0.78) !important;
        padding: 12px 14px 10px 14px !important;
        gap: 0.45rem !important;
    }
    .mess-header-info {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 2px 0;
    }
    .mess-avatar {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: linear-gradient(135deg, #0284C7, #38BDF8);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.25rem;
        flex-shrink: 0;
    }
    .mess-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.2;
    }
    .mess-status {
        font-size: 0.8rem;
        color: #34D399;
        margin-top: 2px;
    }
    .mess-divider {
        height: 1px;
        background: rgba(56, 189, 248, 0.25);
        margin: 4px 0 6px 0;
    }
    /* Nút Thu nhỏ (−) & Đóng (✕) trên thanh tiêu đề Messenger */
    .st-key-quiz_mess_popup .stButton button {
        padding: 0.2rem 0.4rem !important;
        min-height: 34px !important;
        border-radius: 8px !important;
    }
    .st-key-quiz_mess_popup .stButton button p {
        font-size: 1.15rem !important;
        font-weight: 800 !important;
        line-height: 1 !important;
    }
    /* Tin nhắn trong cửa sổ Messenger */
    .st-key-quiz_mess_popup [data-testid="stChatMessage"] {
        background-color: #133452 !important;
        border: 1px solid rgba(56, 189, 248, 0.22) !important;
        border-radius: 14px !important;
        padding: 0.65rem 0.9rem !important;
        margin-bottom: 0.55rem !important;
    }
    .st-key-quiz_mess_popup [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
    .st-key-quiz_mess_popup [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li {
        font-size: 1.02rem !important;
        line-height: 1.55 !important;
        color: #F8FAFC !important;
    }
    .st-key-quiz_mess_popup [data-testid="stFormSubmitButton"] button {
        background-color: #38BDF8 !important;
        border: 1.5px solid #7DD3FC !important;
        border-radius: 10px !important;
        min-height: 42px !important;
    }
    .st-key-quiz_mess_popup [data-testid="stFormSubmitButton"] button p {
        color: #051320 !important;
        font-weight: 800 !important;
        font-size: 1.1rem !important;
    }
    .st-key-quiz_mess_popup [data-testid="stFormSubmitButton"] button:hover {
        background-color: #7DD3FC !important;
    }
    .st-key-quiz_mess_fab {
        position: fixed !important;
        bottom: 76px !important;
        right: 24px !important;
        width: auto !important;
        z-index: 99999 !important;
    }
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button,
    .st-key-quiz_mess_fab button {
        width: 58px !important;
        height: 58px !important;
        min-width: 58px !important;
        min-height: 58px !important;
        border-radius: 50% !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        background: linear-gradient(135deg, #0284C7 0%, #38BDF8 100%) !important;
        border: 2px solid #BAE6FD !important;
        box-shadow: 0 6px 22px rgba(56, 189, 248, 0.55) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button:hover,
    .st-key-quiz_mess_fab button:hover {
        transform: scale(1.08) !important;
        box-shadow: 0 10px 28px rgba(56, 189, 248, 0.78) !important;
        background: linear-gradient(135deg, #0369A1 0%, #7DD3FC 100%) !important;
        border-color: #E0F2FE !important;
    }
    /* Ẩn emoji cũ và thay bằng icon bong bóng chat SVG trắng sắc nét */
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button,
    .st-key-quiz_mess_fab button {
        position: relative !important;
        width: 58px !important;
        height: 58px !important;
        min-width: 58px !important;
        min-height: 58px !important;
        border-radius: 50% !important;
        padding: 0 !important;
        background: linear-gradient(135deg, #0284C7 0%, #38BDF8 100%) !important;
        border: 2px solid #BAE6FD !important;
        box-shadow: 0 6px 22px rgba(56, 189, 248, 0.55) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button:hover,
    .st-key-quiz_mess_fab button:hover {
        transform: scale(1.08) !important;
        box-shadow: 0 10px 28px rgba(56, 189, 248, 0.78) !important;
        background: linear-gradient(135deg, #0369A1 0%, #7DD3FC 100%) !important;
        border-color: #E0F2FE !important;
    }
    /* Ẩn toàn bộ nội dung con bên trong nút để không đẩy lệch icon */
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button > *,
    .st-key-quiz_mess_fab button > * {
        display: none !important;
    }
    /* Căn tuyệt đối icon SVG trắng vào tâm hình tròn */
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button::after,
    .st-key-quiz_mess_fab button::after {
        content: "";
        position: absolute !important;
        top: 50% !important;
        left: 50% !important;
        transform: translate(-50%, -50%) !important;
        width: 30px;
        height: 30px;
        background-repeat: no-repeat;
        background-position: center;
        background-size: contain;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='white'%3E%3Cpath d='M12 3C6.5 3 2 6.8 2 11.5c0 2.5 1.3 4.8 3.4 6.4-.2 1.4-.9 2.7-1.7 3.5-.2.2-.1.6.2.6 1.8 0 3.7-.6 5.1-1.5.9.2 2 .4 3 .4 5.5 0 10-3.8 10-8.4S17.5 3 12 3z'/%3E%3Ccircle cx='8' cy='11.5' r='1.35' fill='%230284C7'/%3E%3Ccircle cx='12' cy='11.5' r='1.35' fill='%230284C7'/%3E%3Ccircle cx='16' cy='11.5' r='1.35' fill='%230284C7'/%3E%3C/svg%3E");
    }
    
    /* Tin nhắn trong cửa sổ Messenger */
    .st-key-quiz_mess_popup [data-testid="stChatMessage"] {
        background-color: #133452 !important;
        border: 1px solid rgba(56, 189, 248, 0.22) !important;
        border-radius: 14px !important;
        padding: 0.65rem 0.9rem !important;
        margin-bottom: 0.55rem !important;
    }
    .st-key-quiz_mess_popup [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
    .st-key-quiz_mess_popup [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li {
        font-size: 1.02rem !important;
        line-height: 1.55 !important;
        color: #F8FAFC !important;
    }
    .st-key-quiz_mess_popup [data-testid="stFormSubmitButton"] button {
        background-color: #38BDF8 !important;
        border: 1.5px solid #7DD3FC !important;
        border-radius: 10px !important;
        min-height: 42px !important;
    }
    .st-key-quiz_mess_popup [data-testid="stFormSubmitButton"] button p {
        color: #051320 !important;
        font-weight: 800 !important;
        font-size: 1.1rem !important;
    }
    .st-key-quiz_mess_popup [data-testid="stFormSubmitButton"] button:hover {
        background-color: #7DD3FC !important;
    }

    /* Khung tin nhắn chat chính trên nền Navy: CHỮ TO, DỄ ĐỌC */
    [data-testid="stChatMessage"] {
        background-color: #0E2A44;
        border: 1px solid rgba(56, 189, 248, 0.18);
        border-radius: 14px;
        padding: 1rem 1.35rem;
        margin-bottom: 0.85rem;
        color: #F8FAFC;
    }
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li {
        color: #F8FAFC !important;
        font-size: 1.18rem !important;
        line-height: 1.65 !important;
    }
    [data-testid="stChatMessage"] .katex {
        font-size: 1.2rem !important;
        color: #F8FAFC !important;
    }

    /* Ô nhập chat dưới đáy: NỀN TRẮNG, CHỮ ĐEN TO RÕ */
    [data-testid="stBottom"], [data-testid="stBottom"] > div {
        background-color: #081C2E !important;
    }
    [data-testid="stChatInput"] {
        background-color: #F8FAFC !important;
        border-radius: 16px !important;
        border: 1.5px solid #38BDF8 !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #0F172A !important;
        caret-color: #0F172A !important;
        font-size: 1.12rem !important;
        line-height: 1.5 !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #64748B !important;
        font-size: 1.12rem !important;
    }
    [data-testid="stChatInput"] svg {
        color: #0C2D48 !important;
        fill: #0C2D48 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. QUÉT THƯ MỤC PDF & TỰ ĐỘNG NẠP FILE EXCEL TRẮC NGHIỆM
# ==========================================
THU_MUC_PDF = "tai_lieu_pdf"
TEN_EXCEL_UU_TIEN = [
    "quiz_vat_ly.xlsx",
    "Lý-Data.xlsx",
    "Lý cho hệ thống trắc nghiệm.xlsx",
    "Ly-Data.xlsx"
]


def lay_so_lop(van_ban):
    """Nhận diện số lớp 6..12 trong tên file hoặc giá trị cột Lớp."""
    khop = re.search(r"(?<!\d)(1[0-2]|[6-9])(?!\d)", str(van_ban))
    return int(khop.group(1)) if khop else 99


def lay_danh_sach_pdf(thu_muc=THU_MUC_PDF):
    if not os.path.isdir(thu_muc):
        return []
    ds = []
    for ten_file in os.listdir(thu_muc):
        if ten_file.lower().endswith(".pdf"):
            duong_dan = os.path.join(thu_muc, ten_file)
            dung_luong_mb = os.path.getsize(duong_dan) / (1024 * 1024)
            ten_dep = os.path.splitext(ten_file)[0].replace("_", " ").replace("-", " ")
            so_lop = lay_so_lop(ten_file)
            ds.append({
                "ten_file": ten_file,
                "ten_hien_thi": ten_dep,
                "duong_dan": duong_dan,
                "dung_luong_mb": dung_luong_mb,
                "lop": so_lop
            })
    ds.sort(key=lambda x: (x["lop"], x["ten_file"].lower()))
    return ds


def tim_file_excel_quiz():
    """Ưu tiên tìm quiz_vat_ly.xlsx / Lý-Data.xlsx; nếu đổi tên khác vẫn tự tìm file .xlsx lớn nhất."""
    for ten in TEN_EXCEL_UU_TIEN:
        if os.path.exists(ten):
            return ten

    cac_file_excel = [
        f for f in os.listdir(".")
        if f.lower().endswith((".xlsx", ".xls")) and not f.startswith("~$")
    ]
    if cac_file_excel:
        cac_file_excel.sort(key=lambda x: os.path.getsize(x), reverse=True)
        return cac_file_excel[0]
    return None


def tach_cac_phuong_an(chuoi_phuong_an):
    """Tách chuỗi các phương án A, B, C, D từ Excel."""
    s = str(chuoi_phuong_an).strip()
    if "\n" in s:
        return [p.strip().rstrip(";") for p in re.split(r"\r?\n+", s) if p.strip()]
    if ";" in s:
        return [p.strip().rstrip(";") for p in re.split(r";\s*(?=[A-E]\.)", s) if p.strip()]
    return [p.strip().rstrip(";") for p in re.split(r"\s+(?=[B-E]\.\s)", s) if p.strip()]


def xac_dinh_chu_cai_dung(dap_an_raw, ds_lua_chon):
    """Xác định chữ cái đáp án đúng (A/B/C/D), xử lý cả ô ghi thiếu chữ cái đầu."""
    s = str(dap_an_raw).strip()
    if not s:
        return ""
    dau = s[0].upper()
    if dau in ["A", "B", "C", "D", "E"]:
        return dau

    noi_dung_sach = re.sub(r"^[\.\-\:\s]+", "", s).lower()
    for opt in ds_lua_chon:
        opt_noi_dung = re.sub(r"^[A-E]\.\s*", "", opt).strip().lower()
        if noi_dung_sach and noi_dung_sach == opt_noi_dung:
            return opt.strip()[0].upper()
    return ""


def chuyen_link_anh_drive(url_raw):
    """Chuyển link Google Drive thành link ảnh hiển thị và link mở gốc."""
    if pd.isna(url_raw):
        return None, None
    s = str(url_raw).strip()
    if not s.startswith("http"):
        return None, None
    khop = re.search(r"/file/d/([a-zA-Z0-9_-]+)", s)
    if khop:
        file_id = khop.group(1)
        return f"https://drive.google.com/thumbnail?id={file_id}&sz=w800", s
    return None, s


@st.cache_resource
def doc_ngan_hang_quiz_cached(duong_dan_excel):
    """Đọc file Excel và chuyển toàn bộ thành ngân hàng câu hỏi trắc nghiệm."""
    try:
        df = pd.read_excel(duong_dan_excel)
    except Exception as e:
        return [], f"Không đọc được file `{duong_dan_excel}`: {e}"

    cot_bat_buoc = ["Lớp", "Câu hỏi", "Các phương án", "Đáp án đúng"]
    thieu_cot = [c for c in cot_bat_buoc if c not in df.columns]
    if thieu_cot:
        return [], f"File `{duong_dan_excel}` thiếu cột: {', '.join(thieu_cot)}"

    df_hop_le = df[
        df["Lớp"].notna() & df["Câu hỏi"].notna() & df["Các phương án"].notna() & df["Đáp án đúng"].notna()
    ].copy()

    ds_cau_hoi = []
    for stt, (_, row) in enumerate(df_hop_le.iterrows(), start=1):
        so_lop = lay_so_lop(row["Lớp"])
        if so_lop == 99:
            continue

        lua_chon = tach_cac_phuong_an(row["Các phương án"])
        if len(lua_chon) < 2:
            continue

        chu_cai_dung = xac_dinh_chu_cai_dung(row["Đáp án đúng"], lua_chon)
        if not chu_cai_dung:
            continue

        chu_de = str(row["Chủ đề"]).strip() if "Chủ đề" in df.columns and pd.notna(row["Chủ đề"]) else "Chung"
        giai_thich = (
            str(row["Giải thích ngắn"]).strip()
            if "Giải thích ngắn" in df.columns and pd.notna(row["Giải thích ngắn"])
            else ""
        )
        tri_thuc_goi_y = (
            str(row["Tri thức gợi ý"]).strip()
            if "Tri thức gợi ý" in df.columns and pd.notna(row["Tri thức gợi ý"])
            else ""
        )
        if not tri_thuc_goi_y:
            if "Vùng hoặc đối tượng liên quan" in df.columns and pd.notna(row["Vùng hoặc đối tượng liên quan"]):
                tri_thuc_goi_y = f"Chú ý quan sát các đối tượng liên quan: {str(row['Vùng hoặc đối tượng liên quan']).strip()}."
            else:
                tri_thuc_goi_y = f"Ôn lại kiến thức trọng tâm trong chủ đề **{chu_de}** (Lớp {so_lop})."

        ten_nguon = str(row["Tên nguồn"]).strip() if "Tên nguồn" in df.columns and pd.notna(row["Tên nguồn"]) else ""
        trang_nguon = (
            str(row["Trang hoặc URL nguồn"]).strip()
            if "Trang hoặc URL nguồn" in df.columns and pd.notna(row["Trang hoặc URL nguồn"])
            else ""
        )
        nguon_day_du = " - ".join([x for x in [ten_nguon, trang_nguon] if x])

        url_anh_nhung, url_drive_goc = (
            chuyen_link_anh_drive(row["Thư mục ảnh trên Drive"])
            if "Thư mục ảnh trên Drive" in df.columns
            else (None, None)
        )

        ds_cau_hoi.append({
            "id": stt,
            "lop": so_lop,
            "chu_de": chu_de,
            "cau_hoi": str(row["Câu hỏi"]).strip(),
            "lua_chon": lua_chon,
            "dap_an_dung": chu_cai_dung,
            "dap_an_day_du": str(row["Đáp án đúng"]).strip(),
            "giai_thich": giai_thich,
            "goi_y": tri_thuc_goi_y,
            "nguon": nguon_day_du,
            "anh_url": url_anh_nhung,
            "drive_url": url_drive_goc
        })

    return ds_cau_hoi, None


duong_dan_excel = tim_file_excel_quiz()
if duong_dan_excel:
    ngan_hang_quiz, loi_nap_excel = doc_ngan_hang_quiz_cached(duong_dan_excel)
else:
    ngan_hang_quiz, loi_nap_excel = [], "Chưa tìm thấy file Excel câu hỏi (`quiz_vat_ly.xlsx`) trong thư mục dự án."


# ==========================================
# 3. NẠP API KEY VÀ KHO TRI THỨC RAG
# ==========================================
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Chưa tìm thấy GEMINI_API_KEY trong file .env hoặc Streamlit Secrets!")
    st.stop()

client = genai.Client(api_key=api_key)


def tach_tu(van_ban):
    return re.findall(r"\w+", van_ban.lower())


def tao_bang_dem(cac_tu):
    bang_dem = {}
    for tu in cac_tu:
        bang_dem[tu] = bang_dem.get(tu, 0) + 1
    return bang_dem


@st.cache_resource
def tai_kho_va_bm25():
    with open("kho_tri_thuc.json", "r", encoding="utf-8") as f:
        kho = json.load(f)

    danh_sach_dem = []
    danh_sach_do_dai = []
    so_tai_lieu_chua_tu = {}
    tong_do_dai = 0

    for muc in kho:
        cac_tu = tach_tu(muc["noi_dung"])
        do_dai = len(cac_tu)
        danh_sach_do_dai.append(do_dai)
        tong_do_dai += do_dai

        bang_dem = tao_bang_dem(cac_tu)
        danh_sach_dem.append(bang_dem)

        for tu in bang_dem:
            so_tai_lieu_chua_tu[tu] = so_tai_lieu_chua_tu.get(tu, 0) + 1

    N = len(kho)
    do_dai_trung_binh = tong_do_dai / N if N > 0 else 1.0
    return kho, danh_sach_dem, danh_sach_do_dai, so_tai_lieu_chua_tu, N, do_dai_trung_binh


kho_tri_thuc, danh_sach_dem, danh_sach_do_dai, so_tai_lieu_chua_tu, N, do_dai_trung_binh = tai_kho_va_bm25()


def tim_kiem_bm25(truy_van, top_k=6):
    cac_tu_truy_van = tach_tu(truy_van)
    k1 = 1.5
    b = 0.75
    ket_qua = []

    for i in range(N):
        bang_dem = danh_sach_dem[i]
        do_dai_doc = danh_sach_do_dai[i]

        diem = 0.0
        for tu in cac_tu_truy_van:
            if tu not in bang_dem:
                continue
            tf = bang_dem[tu]
            df = so_tai_lieu_chua_tu[tu]
            idf = math.log((N - df + 0.5) / (df + 0.5) + 1.0)
            tu_so = tf * (k1 + 1.0)
            mau_so = tf + k1 * (1.0 - b + b * (do_dai_doc / do_dai_trung_binh))
            diem += idf * (tu_so / mau_so)

        if diem > 0:
            ket_qua.append((diem, i))

    ket_qua.sort(reverse=True)
    return ket_qua[:top_k]


def nen_anh(anh_goc, kich_thuoc_toi_da=800):
    anh_nho = anh_goc.copy()
    anh_nho.thumbnail((kich_thuoc_toi_da, kich_thuoc_toi_da))
    return anh_nho


def trich_tu_khoa_tu_anh(anh_da_nen):
    try:
        res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                anh_da_nen,
                "Liệt kê ngắn gọn bằng tiếng Việt (tối đa 15 từ) các dụng cụ, chữ viết và hiện tượng Vật lý trong ảnh, ngăn cách bằng dấu phẩy."
            ]
        )
        return res.text.strip()
    except Exception:
        return ""


def goi_gemini_stream(noi_dung_gui):
    cac_model = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
    for ten_model in cac_model:
        try:
            luong = client.models.generate_content_stream(
                model=ten_model,
                contents=noi_dung_gui
            )
            for chunk in luong:
                if chunk.text:
                    yield chunk.text
            return
        except Exception as e:
            if "503" in str(e) or "429" in str(e):
                continue
            else:
                raise e
    yield "Máy chủ Gemini đang bận tạm thời, bạn thử gửi lại sau vài giây nhé."


def tao_prompt_mess_quiz(cau_hoi_user, lop_hien_tai, ds_hien_thi, lich_su_mess):
    """Tạo prompt cho khung chat nhanh: bắt đa dạng cách gọi số câu, nhớ ngữ cảnh khi phản bác và giải thích rõ."""
    mau_so_cau = r"(?:câu(?:\s+hỏi)?(?:\s+số|\s+thứ)?|bài(?:\s+tập)?(?:\s+số)?|#)\s*(\d+)"
    cac_so_cau = re.findall(mau_so_cau, cau_hoi_user.lower())

    # Nếu tin nhắn hiện tại chỉ phản bác (vd: "tôi không đồng ý", "sao không phải B?") -> tự lấy lại số câu từ lịch sử gần nhất
    if not cac_so_cau and lich_su_mess:
        for m in reversed(lich_su_mess[-4:]):
            tim_lai = re.findall(mau_so_cau, m["content"].lower())
            if tim_lai:
                cac_so_cau = tim_lai
                break

    ngu_canh_cau_quiz = []
    tu_khoa_them = ""

    for so_str in dict.fromkeys(cac_so_cau[:2]):
        so_int = int(so_str)
        if 1 <= so_int <= len(ds_hien_thi):
            q = ds_hien_thi[so_int - 1]
            opts = "\n".join(q["lua_chon"])
            ngu_canh_cau_quiz.append(
                f"--- Câu {so_int} (Lớp {lop_hien_tai} - Chủ đề: {q['chu_de']}) ---\n"
                f"Đề bài: {q['cau_hoi']}\n"
                f"Các phương án:\n{opts}\n"
                f"Đáp án chuẩn trong ngân hàng: {q['dap_an_day_du']}\n"
                f"Tri thức gợi ý: {q['goi_y']}\n"
                f"Giải thích ngắn: {q['giai_thich']}\n"
                f"Nguồn: {q['nguon']}"
            )
            tu_khoa_them += f" {q['cau_hoi']} {q['chu_de']}"

    top_sgk = tim_kiem_bm25(f"Lớp {lop_hien_tai} {cau_hoi_user} {tu_khoa_them}", top_k=4)
    tai_lieu_sgk = "\n\n".join(
        f"[{kho_tri_thuc[idx]['nguon']} - {kho_tri_thuc[idx]['trang']}]\n{kho_tri_thuc[idx]['noi_dung']}"
        for _, idx in top_sgk
    ) if top_sgk else "Không có đoạn trích SGK trực tiếp."

    lich_su_gan = "\n".join(
        f"{'Học sinh' if m['role'] == 'user' else 'Trợ lý'}: {m['content']}"
        for m in lich_su_mess[-6:]
    ) or "Chưa có tin nhắn trước đó."

    phan_cau_quiz = "\n\n".join(ngu_canh_cau_quiz) if ngu_canh_cau_quiz else "Học sinh chưa nêu rõ số câu cụ thể."

    return f"""Bạn là giáo viên trợ lý Vật lý (KHTN lớp 6–9 và Vật lí lớp 10–12) đang hỗ trợ trực tiếp trong khung chat nhanh của trang Ôn tập Trắc nghiệm Lớp {lop_hien_tai}.

QUY TẮC BẮT BUỘC:
1. PHẠM VI CHUYÊN MÔN:
   - CHỈ trả lời đúng 4 chữ "Không có dữ liệu." khi tin nhắn HOÀN TOÀN không liên quan đến Vật lý, không hỏi về bài tập/công thức lớp 6–12 và không hỏi/phản bác về câu trắc nghiệm đang làm (ví dụ: hỏi môn Văn, Sử, Địa, Hóa, Sinh, chuyện đời sống, tán gẫu).
   - Với MỌI câu hỏi lý thuyết, công thức, bài tập Vật lý từ lớp 6 đến lớp 12 hoặc thắc mắc về câu trắc nghiệm: LUÔN trả lời đầy đủ bằng kiến thức Vật lý chuẩn chương trình phổ thông kết hợp với Tài liệu SGK và Thông tin câu trắc nghiệm bên dưới (không từ chối kể cả khi đoạn trích SGK không chứa nguyên văn câu hỏi).
2. XỬ LÝ KHI NGƯỜI DÙNG PHẢN BÁC / KHÔNG ĐỒNG TÌNH:
   - Tuyệt đối KHÔNG trả lời "Không có dữ liệu." và KHÔNG hùa theo một cách mù quáng.
   - Tự kiểm tra lại lập luận Vật lý (định nghĩa, công thức, đơn vị, điều kiện đề bài).
   - Nếu phương án đáp án đúng thực sự chính xác: bình tĩnh giải thích tường minh từng bước (nêu bản chất Vật lý, công thức/dẫn chứng SGK), bảo vệ phương án đúng và phân tích rõ vì sao các phương án còn lại (hoặc phương án người dùng nghi ngờ) chưa chính xác.
   - Nếu sau khi kiểm tra kỹ thấy câu hỏi/đáp án trước đó thực sự có sai sót về mặt khoa học: thẳng thắn thừa nhận, chỉ rõ chỗ sai và đưa ra lời giải chính xác.
3. TRÌNH BÀY:
   - Ngắn gọn, rõ ràng, dễ hiểu, dùng LaTeX `$...$` cho công thức và đại lượng Vật lý.

Lịch sử chat gần nhất:
{lich_su_gan}

Thông tin câu trắc nghiệm học sinh đang hỏi tới:
{phan_cau_quiz}

Tài liệu SGK tham khảo:
{tai_lieu_sgk}

Tin nhắn hiện tại của học sinh: {cau_hoi_user}
"""


def rut_gon_tieu_de(van_ban, gioi_han=26):
    van_ban_sach = " ".join(van_ban.split())
    if len(van_ban_sach) > gioi_han:
        return van_ban_sach[:gioi_han].rstrip() + "..."
    return van_ban_sach


# ==========================================
# 4. QUẢN LÝ PHIÊN, CHẾ ĐỘ XEM & SIDEBAR
# ==========================================
if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

if "active_view" not in st.session_state:
    st.session_state.active_view = "chat"  # "chat", "quiz", hoặc "sgk"

if "quiz_menu_open" not in st.session_state:
    st.session_state.quiz_menu_open = False

if "selected_quiz_grade" not in st.session_state:
    st.session_state.selected_quiz_grade = None

if "quiz_reset_version" not in st.session_state:
    st.session_state.quiz_reset_version = {}

if "mess_chat_open" not in st.session_state:
    st.session_state.mess_chat_open = False

if "quiz_mess_chats" not in st.session_state:
    st.session_state.quiz_mess_chats = {}

if "quiz_mess_pending" not in st.session_state:
    st.session_state.quiz_mess_pending = {}

ATOM_SVG_SMALL = (
    '<svg width="28" height="28" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<circle cx="32" cy="32" r="5" fill="#38BDF8"/>'
    '<ellipse cx="32" cy="32" rx="25" ry="10" stroke="#38BDF8" stroke-width="3"/>'
    '<ellipse cx="32" cy="32" rx="25" ry="10" transform="rotate(60 32 32)" stroke="#38BDF8" stroke-width="3"/>'
    '<ellipse cx="32" cy="32" rx="25" ry="10" transform="rotate(120 32 32)" stroke="#38BDF8" stroke-width="3"/>'
    '</svg>'
)

with st.sidebar:
    st.markdown(
        f'<div class="sidebar-brand">'
        f'<div class="brand-left">{ATOM_SVG_SMALL} PHYSICAL AI</div>'
        f'<span class="brand-badge">Trợ lý Vật lý</span>'
        f'</div>',
        unsafe_allow_html=True
    )

    if st.button("＋  Cuộc trò chuyện mới", width="stretch", key="btn_new_chat"):
        st.session_state.current_chat_id = None
        st.session_state.active_view = "chat"
        st.rerun()

    st.markdown(
        '<div class="sidebar-section-label">KHÔNG GIAN HỌC TẬP</div>'
        '<div class="sidebar-menu-item">💬 <span><b>Lịch sử trò chuyện</b></span></div>',
        unsafe_allow_html=True
    )

    if not st.session_state.conversations:
        st.markdown(
            '<div class="sidebar-empty-history">Chưa có cuộc trò chuyện nào</div>',
            unsafe_allow_html=True
        )
    else:
        for cid, data in reversed(list(st.session_state.conversations.items())):
            dang_mo = (st.session_state.active_view == "chat" and cid == st.session_state.current_chat_id)
            col_chat, col_del = st.columns([5, 1], gap="small")
            with col_chat:
                icon = "🔵" if dang_mo else "💬"
                if st.button(
                    f"{icon} {data['title']}",
                    key=f"open_{cid}",
                    width="stretch",
                    type="primary" if dang_mo else "secondary"
                ):
                    st.session_state.current_chat_id = cid
                    st.session_state.active_view = "chat"
                    st.rerun()
            with col_del:
                if st.button("✕", key=f"del_{cid}", width="stretch", help="Xóa cuộc trò chuyện này"):
                    del st.session_state.conversations[cid]
                    if st.session_state.current_chat_id == cid:
                        st.session_state.current_chat_id = None
                    st.rerun()

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    # Nút Luyện tập Trắc nghiệm: Bấm để xổ ra danh sách Lớp 6 -> 12 ngay bên dưới
    mui_ten = "▾" if st.session_state.quiz_menu_open else "▸"
    if st.button(
        f"🎯  Luyện tập Trắc nghiệm  {mui_ten}",
        key="btn_toggle_quiz_menu",
        width="stretch",
        type="primary" if (st.session_state.active_view == "quiz" and not st.session_state.quiz_menu_open) else "secondary"
    ):
        st.session_state.quiz_menu_open = not st.session_state.quiz_menu_open
        st.rerun()

    if st.session_state.quiz_menu_open:
        for lop in [6, 7, 8, 9, 10, 11, 12]:
            so_cau_lop = sum(1 for q in ngan_hang_quiz if q["lop"] == lop)
            dang_chon_lop = (
                st.session_state.active_view == "quiz"
                and st.session_state.selected_quiz_grade == lop
            )
            _, col_sub = st.columns([0.12, 0.88])
            with col_sub:
                nhan_lop = f"📘 Lớp {lop} ({so_cau_lop} câu)" if so_cau_lop > 0 else f"📘 Lớp {lop}"
                if st.button(
                    nhan_lop,
                    key=f"sidebar_quiz_lop_{lop}",
                    width="stretch",
                    type="primary" if dang_chon_lop else "secondary"
                ):
                    st.session_state.selected_quiz_grade = lop
                    st.session_state.active_view = "quiz"
                    st.rerun()

    # Nút mở Kho học liệu SGK
    if st.button(
        "📖  Kho học liệu SGK",
        key="btn_open_sgk",
        width="stretch",
        type="primary" if st.session_state.active_view == "sgk" else "secondary"
    ):
        st.session_state.active_view = "sgk"
        st.rerun()

    st.markdown(
        '<div class="sidebar-menu-item" style="margin-top:4px;">🧮 <span>Công cụ Vật lý</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="knowledge-card">'
        f'<div class="knowledge-label">KHO TRI THỨC HIỆN CÓ</div>'
        f'<div class="knowledge-num">{len(kho_tri_thuc)}</div>'
        f'<div class="knowledge-sub">Đoạn SGK & {len(ngan_hang_quiz)} câu Quiz</div>'
        f'</div>',
        unsafe_allow_html=True
    )

# ==========================================
# 5. CHẾ ĐỘ ÔN TẬP TRẮC NGHIỆM TOÀN BỘ THEO KHỐI LỚP (6 -> 12) + CHATBOT MESSENGER NỔI
# ==========================================
if st.session_state.active_view == "quiz":
    lop_hien_tai = st.session_state.selected_quiz_grade

    col_back, _ = st.columns([1.6, 5])
    with col_back:
        if st.button("← Quay lại trò chuyện", width="stretch", key="back_from_quiz"):
            st.session_state.active_view = "chat"
            st.rerun()

    if loi_nap_excel:
        st.error(loi_nap_excel)
    elif lop_hien_tai is None:
        st.info("👈 Hãy chọn một khối lớp (**Lớp 6 → Lớp 12**) ở mục **🎯 Luyện tập Trắc nghiệm** bên thanh trái để hiện toàn bộ câu hỏi ôn tập.")
    else:
        cau_cua_lop = [q for q in ngan_hang_quiz if q["lop"] == lop_hien_tai]
        mon_hoc = "Khoa học tự nhiên (Phần Vật lý)" if lop_hien_tai <= 9 else "Vật lí"

        st.markdown(
            f'<div class="sgk-header">'
            f'<h2>🎯 Ôn tập Trắc nghiệm Lớp {lop_hien_tai} — {mon_hoc}</h2>'
            f'<p>Tổng cộng <b>{len(cau_cua_lop)} câu hỏi</b>. Chọn đáp án ở từng câu để xem ngay kết quả và giải thích ngắn; bấm <b>💡 Tri thức gợi ý</b> nếu cần trợ giúp, hoặc bấm icon <b>💬</b> ở góc dưới bên phải để hỏi nhanh AI.</p>'
            f'</div>',
            unsafe_allow_html=True
        )

        if not cau_cua_lop:
            st.warning(f"Chưa có câu hỏi nào cho **Lớp {lop_hien_tai}** trong file Excel hiện tại.")
        else:
            ds_chu_de = ["Tất cả chủ đề"] + sorted(list({q["chu_de"] for q in cau_cua_lop if q["chu_de"]}))
            c_loc, c_reset = st.columns([4.2, 1.4], vertical_alignment="bottom")
            with c_loc:
                chu_de_loc = st.selectbox(
                    "Lọc nhanh theo chủ đề (mặc định hiển thị tất cả câu hỏi của lớp)",
                    options=ds_chu_de,
                    key=f"filter_topic_lop_{lop_hien_tai}"
                )
            with c_reset:
                if st.button("🔄 Làm lại lớp này", width="stretch", key=f"reset_lop_{lop_hien_tai}"):
                    ver_cu = st.session_state.quiz_reset_version.get(lop_hien_tai, 0)
                    st.session_state.quiz_reset_version[lop_hien_tai] = ver_cu + 1
                    st.rerun()

            ds_hien_thi = (
                cau_cua_lop
                if chu_de_loc == "Tất cả chủ đề"
                else [q for q in cau_cua_lop if q["chu_de"] == chu_de_loc]
            )

            ver = st.session_state.quiz_reset_version.get(lop_hien_tai, 0)

            da_lam = 0
            so_dung = 0
            for q in ds_hien_thi:
                val = st.session_state.get(f"q_{lop_hien_tai}_{ver}_{q['id']}")
                if val is not None:
                    da_lam += 1
                    if val.strip()[0].upper() == q["dap_an_dung"]:
                        so_dung += 1

            ti_le = f"{(so_dung / da_lam * 100):.0f}%" if da_lam > 0 else "0%"
            st.markdown(
                f'<div class="quiz-stats-bar">'
                f'<span>📋 Hiển thị: <b>{len(ds_hien_thi)} câu</b></span>'
                f'<span>✍️ Đã trả lời: <b>{da_lam}/{len(ds_hien_thi)}</b></span>'
                f'<span>✅ Trả lời đúng: <b>{so_dung}/{da_lam}</b> ({ti_le})</span>'
                f'</div>',
                unsafe_allow_html=True
            )

            # Hiển thị toàn bộ câu hỏi của khối lớp
            for idx, q in enumerate(ds_hien_thi, start=1):
                with st.container(border=True):
                    st.markdown(
                        f'<span class="quiz-topic-tag">Lớp {lop_hien_tai} • {html.escape(q["chu_de"])}</span>'
                        f'<div class="quiz-q-title">Câu {idx}: {html.escape(q["cau_hoi"])}</div>',
                        unsafe_allow_html=True
                    )

                    if q.get("anh_url"):
                        st.markdown(
                            f'<div style="margin: 6px 0 8px 0;">'
                            f'<img src="{q["anh_url"]}" loading="lazy" '
                            f'style="max-width: 460px; max-height: 340px; width: auto; border-radius: 10px; '
                            f'border: 1px solid rgba(56,189,248,0.35); background: #FFFFFF;" />'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                    if q.get("drive_url"):
                        st.markdown(
                            f'<div style="margin-bottom:8px;"><a href="{q["drive_url"]}" target="_blank" '
                            f'style="color:#7DD3FC; font-size:0.95rem; text-decoration:none;">'
                            f'🖼️ Mở ảnh gốc trên Google Drive</a></div>',
                            unsafe_allow_html=True
                        )

                    # Ô Tri thức gợi ý
                    goi_y_sach = html.escape(q["goi_y"]).replace("\n", "<br>")
                    goi_y_sach = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", goi_y_sach)
                    st.markdown(
                        f'<details class="quiz-hint-box">'
                        f'<summary>💡 Tri thức gợi ý (nhấn để xem gợi ý)</summary>'
                        f'<div class="quiz-hint-content">{goi_y_sach}</div>'
                        f'</details>',
                        unsafe_allow_html=True
                    )

                    lua_chon_user = st.radio(
                        label=f"Chọn đáp án câu {idx}",
                        options=q["lua_chon"],
                        index=None,
                        key=f"q_{lop_hien_tai}_{ver}_{q['id']}",
                        label_visibility="collapsed"
                    )

                    if lua_chon_user is not None:
                        chu_cai_user = lua_chon_user.strip()[0].upper()
                        la_dung = (chu_cai_user == q["dap_an_dung"])
                        giai_thich_html = (
                            f'<br><b>Giải thích ngắn:</b> {html.escape(q["giai_thich"])}'
                            if q.get("giai_thich")
                            else ""
                        )
                        nguon_html = (
                            f'<br><span style="font-size:0.95rem; opacity:0.9;">📖 Nguồn: {html.escape(q["nguon"])}</span>'
                            if q.get("nguon")
                            else ""
                        )

                        if la_dung:
                            st.markdown(
                                f'<div class="quiz-result-ok">'
                                f'<b>✅ Chính xác!</b><br>'
                                f'<b>Đáp án đúng:</b> {html.escape(q["dap_an_day_du"])}'
                                f'{giai_thich_html}{nguon_html}'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                        else:
                            st.markdown(
                                f'<div class="quiz-result-err">'
                                f'<b>❌ Chưa đúng</b> (Bạn vừa chọn: <b>{chu_cai_user}</b>)<br>'
                                f'<b>Đáp án đúng:</b> {html.escape(q["dap_an_day_du"])}'
                                f'{giai_thich_html}{nguon_html}'
                                f'</div>',
                                unsafe_allow_html=True
                            )

            # Chừa khoảng trống cuối trang để icon Messenger nổi không che câu cuối
            st.markdown("<div style='height: 95px;'></div>", unsafe_allow_html=True)

            # ------------------------------------------------------
            # KHUNG CHATBOT NỔI DẠNG MESSENGER (THU NHỎ ICON <-> PHÓNG TO BOX)
            # ------------------------------------------------------
            if lop_hien_tai not in st.session_state.quiz_mess_chats:
                st.session_state.quiz_mess_chats[lop_hien_tai] = []
            ds_mess = st.session_state.quiz_mess_chats[lop_hien_tai]
            cau_dang_cho = st.session_state.quiz_mess_pending.get(lop_hien_tai)

            if not st.session_state.mess_chat_open:
                # Dạng thu nhỏ thành icon tròn nổi ở góc phải (bấm để phóng to thành box chat)
                with st.container(key="quiz_mess_fab"):
                    if st.button("💬", key="btn_open_mess_fab", help=f"Mở khung chat nhanh AI (Lớp {lop_hien_tai})"):
                        st.session_state.mess_chat_open = True
                        st.rerun()
            else:
                with st.container(key="quiz_mess_popup"):
                    # Thanh tiêu đề kiểu Messenger: Dấu − (thu nhỏ thành icon) và ✕ (đóng & làm mới)
                    m_info, m_min, m_close = st.columns([4.2, 0.9, 0.9], gap="small", vertical_alignment="center")
                    with m_info:
                        st.markdown(
                            f'<div class="mess-header-info">'
                            f'<div class="mess-avatar">⚛️</div>'
                            f'<div>'
                            f'<div class="mess-title">PHYSICAL AI • Lớp {lop_hien_tai}</div>'
                            f'<div class="mess-status">● Sẵn sàng giải đáp thắc mắc</div>'
                            f'</div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                    with m_min:
                        if st.button("−", key="btn_min_mess", width="stretch", help="Thu nhỏ thành icon (vẫn giữ tin nhắn)"):
                            st.session_state.mess_chat_open = False
                            st.rerun()
                    with m_close:
                        if st.button("✕", key="btn_close_mess", width="stretch", help="Đóng và làm mới đoạn chat"):
                            st.session_state.quiz_mess_chats[lop_hien_tai] = []
                            st.session_state.quiz_mess_pending[lop_hien_tai] = None
                            st.session_state.mess_chat_open = False
                            st.rerun()

                    st.markdown('<div class="mess-divider"></div>', unsafe_allow_html=True)

                    # Vùng tin nhắn cuộn độc lập
                    cho_ai_tra_loi = None
                    with st.container(height=340, border=False):
                        if not ds_mess:
                            with st.chat_message("assistant", avatar="⚛️"):
                                st.markdown(
                                    f"Chào bạn! Đang ôn bài **Lớp {lop_hien_tai}** gặp câu nào khó cứ nhắn mình nhé "
                                    f"(ví dụ: *\"Giải thích chi tiết câu 3\"* hoặc hỏi bất kỳ công thức Vật lý nào)."
                                )
                        else:
                            for msg in ds_mess:
                                avatar = "🎓" if msg["role"] == "user" else "⚛️"
                                with st.chat_message(msg["role"], avatar=avatar):
                                    st.markdown(msg["content"])

                        # Nếu vừa gửi câu hỏi: hiện ngay bong bóng AI báo "Đang suy nghĩ câu trả lời..."
                        if cau_dang_cho:
                            with st.chat_message("assistant", avatar="⚛️"):
                                cho_ai_tra_loi = st.empty()
                                cho_ai_tra_loi.markdown("⏳ *Đang suy nghĩ câu trả lời...*")

                    # Thanh nhập tin nhắn ở đáy khung Messenger (đã ẩn dòng chữ Press Enter)
                    with st.form(key=f"mess_form_{lop_hien_tai}", clear_on_submit=True, border=False):
                        col_in, col_send = st.columns([4.3, 1], gap="small")
                        with col_in:
                            cau_hoi_mess = st.text_input(
                                "Tin nhắn hỏi nhanh",
                                placeholder="Nhập câu hỏi (vd: Giải thích câu 5)...",
                                label_visibility="collapsed"
                            )
                        with col_send:
                            nut_gui_mess = st.form_submit_button("➤", width="stretch")

                    # Bước 1: Khi người dùng bấm gửi -> hiện câu hỏi lên khung chat NGAY LẬP TỨC rồi mới gọi AI
                    if nut_gui_mess and cau_hoi_mess.strip():
                        noi_dung_hoi = cau_hoi_mess.strip()
                        ds_mess.append({"role": "user", "content": noi_dung_hoi})
                        st.session_state.quiz_mess_pending[lop_hien_tai] = noi_dung_hoi
                        st.rerun()

                    # Bước 2: Sau khi câu hỏi + dòng "Đang suy nghĩ..." đã hiện trên màn hình -> stream câu trả lời của AI
                    if cau_dang_cho and cho_ai_tra_loi is not None:
                        prompt_mess = tao_prompt_mess_quiz(cau_dang_cho, lop_hien_tai, ds_hien_thi, ds_mess[:-1])
                        phan_hoi = ""
                        try:
                            for chunk in goi_gemini_stream(prompt_mess):
                                phan_hoi += chunk
                                cho_ai_tra_loi.markdown(phan_hoi + " ▌")
                            if not phan_hoi.strip():
                                phan_hoi = "Mình chưa nhận được phản hồi, bạn thử gửi lại nhé."
                        except Exception as e:
                            phan_hoi = f"Đã xảy ra lỗi kết nối: {e}"

                        cho_ai_tra_loi.markdown(phan_hoi)
                        ds_mess.append({"role": "assistant", "content": phan_hoi})
                        st.session_state.quiz_mess_pending[lop_hien_tai] = None
                        st.rerun()

# ==========================================
# 6. HIỂN THỊ KHO HỌC LIỆU SGK (XẾP DỌC LỚP 6 -> 12, TẢI PDF)
# ==========================================
elif st.session_state.active_view == "sgk":
    ds_pdf = lay_danh_sach_pdf()

    col_back, _ = st.columns([1.6, 5])
    with col_back:
        if st.button("← Quay lại trò chuyện", width="stretch", key="back_from_sgk"):
            st.session_state.active_view = "chat"
            st.rerun()

    st.markdown(
        f'<div class="sgk-header">'
        f'<h2>📖 Kho học liệu SGK ({len(ds_pdf)} file PDF)</h2>'
        f'<p>Danh sách sách giáo khoa xếp theo thứ tự lớp 6 → 12. Nhấn nút bên phải từng mục để tải trực tiếp về máy.</p>'
        f'</div>',
        unsafe_allow_html=True
    )

    if not ds_pdf:
        st.warning(
            f"Chưa tìm thấy file PDF nào trong thư mục **`{THU_MUC_PDF}/`**. "
            f"Hãy đặt các file PDF SGK vào thư mục `{THU_MUC_PDF}` (và tải thư mục này lên GitHub nếu chạy trên Streamlit Cloud)."
        )
    else:
        tu_khoa_loc = st.text_input(
            "Tìm nhanh sách giáo khoa",
            placeholder="🔍 Nhập số lớp hoặc tên sách (ví dụ: 6, 7, 10, 12, KHTN)...",
            label_visibility="collapsed"
        ).strip().lower()

        ds_hien_thi = [
            s for s in ds_pdf
            if tu_khoa_loc in s["ten_hien_thi"].lower()
            or tu_khoa_loc in s["ten_file"].lower()
            or (s["lop"] != 99 and tu_khoa_loc == f"lớp {s['lop']}")
        ] if tu_khoa_loc else ds_pdf

        if not ds_hien_thi:
            st.info("Không tìm thấy cuốn sách nào khớp với từ khóa bạn nhập.")
        else:
            for idx, sach in enumerate(ds_hien_thi):
                nhan_lop = f'<span class="sgk-grade-badge">Lớp {sach["lop"]}</span>' if sach["lop"] != 99 else ""
                with st.container(border=True):
                    col_info, col_btn = st.columns([5.2, 1.3], vertical_alignment="center")
                    with col_info:
                        st.markdown(
                            f'<div class="sgk-row-title">{nhan_lop}<span>📘 {sach["ten_hien_thi"]}</span></div>'
                            f'<div class="sgk-row-meta">📄 {sach["ten_file"]} &nbsp;•&nbsp; {sach["dung_luong_mb"]:.1f} MB</div>',
                            unsafe_allow_html=True
                        )
                    with col_btn:
                        with open(sach["duong_dan"], "rb") as f_pdf:
                            st.download_button(
                                "↓ Tải PDF",
                                data=f_pdf,
                                file_name=sach["ten_file"],
                                mime="application/pdf",
                                key=f"dl_pdf_{idx}"
                            )

# ==========================================
# 7. KHUNG CHAT VẬT LÝ CHÍNH
# ==========================================
else:
    cid_hien_tai = st.session_state.current_chat_id
    tin_nhan_hien_tai = (
        st.session_state.conversations[cid_hien_tai]["messages"]
        if cid_hien_tai and cid_hien_tai in st.session_state.conversations
        else []
    )

    if len(tin_nhan_hien_tai) == 0:
        st.markdown(
            '<div class="welcome-box">'
            '<svg width="68" height="68" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
            '<circle cx="32" cy="32" r="5.5" fill="#38BDF8"/>'
            '<ellipse cx="32" cy="32" rx="25" ry="10" stroke="#38BDF8" stroke-width="3"/>'
            '<ellipse cx="32" cy="32" rx="25" ry="10" transform="rotate(60 32 32)" stroke="#38BDF8" stroke-width="3"/>'
            '<ellipse cx="32" cy="32" rx="25" ry="10" transform="rotate(120 32 32)" stroke="#38BDF8" stroke-width="3"/>'
            '</svg>'
            '<div class="welcome-title">PHYSICAL AI</div>'
            '</div>',
            unsafe_allow_html=True
        )
    else:
        for msg in tin_nhan_hien_tai:
            avatar = "🎓" if msg["role"] == "user" else "⚛️"
            with st.chat_message(msg["role"], avatar=avatar):
                if msg.get("image") is not None:
                    st.image(msg["image"], width=320)
                st.markdown(msg["content"])
                if msg.get("tai_lieu"):
                    with st.expander("📚 Xem bằng chứng tìm được trong kho"):
                        if msg.get("tu_khoa_anh"):
                            st.caption(f"Từ khóa đọc từ ảnh: {msg['tu_khoa_anh']}")
                        st.markdown(msg["tai_lieu"])

    du_lieu_nhap = st.chat_input(
        "Nhập câu hỏi hoặc bấm 📎 để tải ảnh bài tập...",
        accept_file=True,
        file_type=["png", "jpg", "jpeg", "webp"]
    )

    if du_lieu_nhap is not None:
        cau_hoi_thuc_te = du_lieu_nhap.text.strip()
        anh_hien_tai = Image.open(du_lieu_nhap.files[0]) if du_lieu_nhap.files else None

        if cau_hoi_thuc_te == "" and anh_hien_tai is None:
            st.warning("Bạn hãy nhập câu hỏi hoặc đính kèm ảnh ngay trong ô chat nhé.")
        else:
            noi_dung_hien_thi = cau_hoi_thuc_te if cau_hoi_thuc_te != "" else "Giải thích nội dung Vật lý trong hình ảnh này."
            anh_da_nen = nen_anh(anh_hien_tai) if anh_hien_tai is not None else None

            if cid_hien_tai is None or cid_hien_tai not in st.session_state.conversations:
                cid_moi = str(uuid.uuid4())[:8]
                tieu_de_tam = rut_gon_tieu_de(cau_hoi_thuc_te) if cau_hoi_thuc_te != "" else "🖼️ Hỏi đáp hình ảnh"
                st.session_state.conversations[cid_moi] = {
                    "title": tieu_de_tam,
                    "messages": []
                }
                st.session_state.current_chat_id = cid_moi
                cid_hien_tai = cid_moi

            ds_tin_nhan = st.session_state.conversations[cid_hien_tai]["messages"]

            lich_su_truoc = ds_tin_nhan[-4:]
            lich_su_list = []
            cau_hoi_truoc = ""
            tu_khoa_lich_su = ""
            for m in lich_su_truoc:
                vai_tro = "Người dùng" if m["role"] == "user" else "Trợ lý"
                lich_su_list.append(f"{vai_tro}: {m['content']}")
                if m["role"] == "user":
                    cau_hoi_truoc = m["content"]
                if m.get("tu_khoa_anh"):
                    tu_khoa_lich_su += " " + m["tu_khoa_anh"]

            ngu_canh_chat = "\n".join(lich_su_list) if lich_su_list else "Chưa có lịch sử trước đó."

            ds_tin_nhan.append({
                "role": "user",
                "content": noi_dung_hien_thi,
                "image": anh_da_nen
            })

            with st.chat_message("user", avatar="🎓"):
                if anh_da_nen is not None:
                    st.image(anh_da_nen, width=320)
                st.markdown(noi_dung_hien_thi)

            with st.chat_message("assistant", avatar="⚛️"):
                tu_khoa_anh = ""
                if anh_da_nen is not None:
                    with st.spinner("Đang đọc nhanh nội dung ảnh để tra nguồn SGK..."):
                        tu_khoa_anh = trich_tu_khoa_tu_anh(anh_da_nen)
                    if cau_hoi_thuc_te == "" and len(ds_tin_nhan) == 1 and tu_khoa_anh:
                        st.session_state.conversations[cid_hien_tai]["title"] = "🖼️ " + rut_gon_tieu_de(tu_khoa_anh, 22)

                la_cau_noi_tiep = any(
                    cum in noi_dung_hien_thi.lower()
                    for cum in ["câu này", "hình trên", "ảnh trên", "trên", "đáp án",
                        "không đồng ý", "phản bác", "sai rồi", "nhầm", "vì sao",
                        "tại sao", "chắc không", "giải thích lại", "phương án"
                    ]
                )
                truy_van = f"{noi_dung_hien_thi} {tu_khoa_anh}".strip()
                if la_cau_noi_tiep and lich_su_truoc:
                    truy_van = f"{truy_van} {cau_hoi_truoc} {tu_khoa_lich_su}".strip()

                top_ket_qua = tim_kiem_bm25(truy_van, top_k=6)

                bang_chung_list = []
                for diem, chi_so in top_ket_qua:
                    muc = kho_tri_thuc[chi_so]
                    dong_nguon = f"**[{muc['nguon']} - {muc['trang']}]** *(Điểm khớp: {diem:.2f})*"
                    bang_chung_list.append(f"{dong_nguon}\n\n{muc['noi_dung']}")

                tai_lieu = "\n\n---\n\n".join(bang_chung_list) if bang_chung_list else "Không tìm thấy tài liệu liên quan trong kho."

                if anh_da_nen is not None:
                    loai_cau_hoi = (
                        "Đây là câu hỏi CÓ HÌNH ẢNH. Hãy quan sát hình ảnh kết hợp Tài liệu tham khảo để trả lời "
                        "(hoặc chọn đáp án nếu là trắc nghiệm) và ghi rõ số trang, tên Chủ đề cùng tên SGK Vật lý."
                    )
                    dinh_dang_nguon = (
                        "- **Nguồn:** Trang [số trang lấy đúng từ Tài liệu tham khảo], "
                        "Chủ đề [tên chủ đề/chương tương ứng trong SGK], [Tên SGK Vật lý]"
                    )
                else:
                    loai_cau_hoi = (
                        "Đây là câu hỏi dạng chữ (lý thuyết hoặc trắc nghiệm). Hãy dựa vào Tài liệu tham khảo để trả lời "
                        "và phần Nguồn CHỈ ghi tên SGK Vật lý liên quan, không ghi số trang hay chủ đề."
                    )
                    dinh_dang_nguon = (
                        "- **Nguồn:** [Chỉ ghi tên SGK Vật lý lấy từ Tài liệu tham khảo, ví dụ: SGK Vật lí 10 - Kết nối tri thức]"
                    )

                prompt = f"""Bạn là trợ lý Vật lý chuyên sâu chương trình phổ thông Việt Nam từ lớp 6 đến lớp 12 (gồm phần Vật lý trong KHTN 6–9 và Vật lí 10–12).

                QUY TẮC BẮT BUỘC:
                1. PHẠM VI CHUYÊN MÔN:
                   - MỌI câu hỏi lý thuyết, công thức, hiện tượng tự nhiên, bài tập tự luận và bài tập trắc nghiệm môn Vật lý từ lớp 6 đến lớp 12 ĐỀU PHẢI TRẢ LỜI ĐẦY ĐỦ.
                   - Ưu tiên đối chiếu Tài liệu tham khảo từ kho SGK bên dưới; nếu bài tập là dạng biến thể hoặc kho SGK chưa trích đủ công thức, hãy vận dụng kiến thức Vật lý chuẩn chương trình lớp 6–12 để giải chính xác từng bước (KHÔNG trả lời "Không có dữ liệu." đối với câu hỏi Vật lý).
                   - CHỈ trả lời đúng 4 chữ "Không có dữ liệu." khi câu hỏi hoặc hình ảnh HOÀN TOÀN không liên quan đến môn Vật lý (ví dụ: Văn, Sử, Địa, Hóa, Sinh, Toán thuần túy, chuyện đời sống, tán gẫu...).
                2. XỬ LÝ KHI NGƯỜI DÙNG PHẢN BÁC / KHÔNG ĐỒNG TÌNH:
                   - Khi người dùng không đồng ý với đáp án, phản bác hoặc đề xuất đáp án khác (dựa trên Lịch sử trò chuyện gần nhất): tuyệt đối KHÔNG trả lời "Không có dữ liệu." và KHÔNG tự ý đổi đáp án theo người dùng nếu chưa kiểm chứng.
                   - Hãy kiểm tra lại toàn bộ phép tính, định luật và giả thiết đề bài:
                     + Nếu đáp án trước đó ĐÚNG: giải thích lại thật chặt chẽ từng bước (nêu định luật/công thức áp dụng, thế số cụ thể nếu là bài toán) để bảo vệ phương án của mình, đồng thời chỉ rõ điểm sai hoặc chỗ dễ nhầm lẫn trong lập luận phản bác.
                     + Nếu người dùng phản bác ĐÚNG (lời giải trước bị nhầm): thẳng thắn xác nhận lỗi sai, đính chính đáp án và trình bày lại lời giải đúng.
                3. KIỂM TRA THIẾU ĐỀ BÀI:
                   - Nếu người dùng chỉ gửi các phương án A, B, C, D mà cả câu hỏi hiện tại lẫn lịch sử trò chuyện gần nhất đều KHÔNG có câu dẫn đề bài, hãy trả lời ngắn gọn:
                     "Bạn gửi thiếu câu dẫn đề bài rồi, hãy bổ sung đầy đủ đề bài để mình chọn đáp án Vật lý giúp bạn nhé."
                4. ĐỊNH DẠNG TRẢ LỜI:
                   - Với câu hỏi trắc nghiệm Vật lý (A/B/C/D, Đúng/Sai, trả lời ngắn):
                     - **Đáp án đúng:** [Chữ cái và nội dung đáp án đúng]
                     - **Giải thích:** [Giải thích từng bước rõ ràng, dùng LaTeX $...$ cho công thức]
                     {dinh_dang_nguon}
                   - Với câu hỏi tự luận / lý thuyết / phản bác:
                     - **Câu trả lời / Phân tích:** [Trình bày rõ bản chất Vật lý, các bước tính toán và lập luận đối chiếu bằng LaTeX $...$]
                     {dinh_dang_nguon}
                5. QUY TẮC NGUỒN:
                   - {loai_cau_hoi}
                   - Nếu câu hỏi là bài tập Vật lý lớp 6–12 nhưng đoạn trích kho SGK không trùng tên bài cụ thể, ghi: `- **Nguồn:** Kiến thức chương trình Vật lí / KHTN lớp [ghi đúng khối lớp tương ứng]` (không tự bịa số trang).

                Lịch sử trò chuyện gần nhất:
                {ngu_canh_chat}

                Tài liệu tham khảo từ kho SGK:
                {tai_lieu}

                Câu hỏi hiện tại: {noi_dung_hien_thi}
                """

                if anh_da_nen is not None:
                    tra_loi = st.write_stream(goi_gemini_stream([anh_da_nen, prompt]))
                else:
                    tra_loi = st.write_stream(goi_gemini_stream(prompt))

                noi_dung_thuong = str(tra_loi).lower()
                co_du_lieu = ("không có dữ liệu" not in noi_dung_thuong) and ("thiếu câu dẫn đề bài" not in noi_dung_thuong)

            ds_tin_nhan.append({
                "role": "assistant",
                "content": tra_loi,
                "tai_lieu": tai_lieu if co_du_lieu else "",
                "tu_khoa_anh": tu_khoa_anh if co_du_lieu else ""
            })

            st.rerun()