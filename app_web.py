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
import openpyxl
import chromadb
from fastembed import TextEmbedding
import csv
from datetime import datetime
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
/* Ô nhập câu trả lời ngắn: phóng to khung và cỡ chữ */
    [data-testid="stMainBlockContainer"] [data-testid="stTextInput"] div[data-baseweb="input"],
    [data-testid="stMainBlockContainer"] [data-testid="stTextInput"] div[data-baseweb="base-input"] {
        background-color: #F8FAFC !important;
        border: 2px solid #38BDF8 !important;
        border-radius: 12px !important;
        height: 64px !important;
        min-height: 64px !important;
        box-shadow: none !important;
    }
    [data-testid="stMainBlockContainer"] [data-testid="stTextInput"] input {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        border: none !important;
        height: 100% !important;
        font-size: 1.45rem !important;
        font-weight: 600 !important;
        line-height: 1.4 !important;
        padding: 12px 18px !important;
    }
    [data-testid="stMainBlockContainer"] [data-testid="stTextInput"] input::placeholder {
        font-size: 1.2rem !important;
        color: #64748B !important;
    }

    /* Giữ lại cỡ gọn cho ô nhập trong khung chat Messenger nổi */
    .st-key-quiz_mess_popup [data-testid="stTextInput"] div[data-baseweb="input"],
    .st-key-quiz_mess_popup [data-testid="stTextInput"] div[data-baseweb="base-input"] {
        height: 44px !important;
        min-height: 44px !important;
    }
    .st-key-quiz_mess_popup [data-testid="stTextInput"] input {
        font-size: 1rem !important;
        padding: 8px 12px !important;
    }

    section[data-testid="stMain"] [data-testid="stTextInput"] input {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        border: none !important;
        font-size: 1.25rem !important;
        font-weight: 500 !important;
        padding: 12px 16px !important;
    }
    section[data-testid="stMain"] label p {
        color: #E2E8F0 !important;
        font-weight: 600 !important;
        font-size: 1.02rem !important;
    }

    /* Thẻ khung viền (SGK, 3 ô chọn dạng bài & Câu hỏi Quiz) */
    section[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #0E2A44 !important;
        border: 1px solid rgba(56, 189, 248, 0.24) !important;
        border-radius: 14px !important;
        padding: 16px 20px !important;
        margin-bottom: 16px !important;
    }

    /* Thẻ 3 ô chọn dạng bài */
    .quiz-type-card-title {
        font-size: 1.35rem;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 8px;
    }
    .quiz-type-card-desc {
        font-size: 1rem;
        color: #CBD5E1;
        line-height: 1.55;
        min-height: 52px;
        margin-bottom: 12px;
    }
    .quiz-type-card-count {
        display: inline-block;
        background-color: rgba(56, 189, 248, 0.16);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.45);
        font-size: 0.95rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 14px;
    }

    /* Ô TRI THỨC GỢI Ý (EXPANDER) */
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

    /* Fix nền tối cho các st.expander khác */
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

    /* Đáp án A, B, C, D & Đúng/Sai */
    /* Căn phải cụm Đúng / Sai để dính sát icon ✓ ✕ trên mọi màn hình */
    [data-testid="stRadio"] div[role="radiogroup"][aria-orientation="horizontal"] {
        margin-top: 0 !important;
        gap: 14px !important;
        align-items: center !important;
        justify-content: flex-end !important;
        padding-right: 4px !important;
    }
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
        font-size: 1.2rem !important;
        font-weight: 500 !important;
        line-height: 1.55 !important;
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

    /* Tiêu đề trang SGK & Quiz */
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

    /* Hộp câu hỏi & kết quả Quiz */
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
        margin-right: 8px;
    }
    .quiz-level-tag {
        display: inline-block;
        background-color: rgba(251, 191, 36, 0.16);
        color: #FDE68A;
        border: 1px solid rgba(251, 191, 36, 0.42);
        font-size: 0.86rem;
        font-weight: 600;
        padding: 3px 11px;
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
    .quiz-ds-row {
        font-size: 1.12rem;
        color: #F8FAFC;
        line-height: 1.55;
        padding: 6px 0;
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
        font-size: 1.12rem;
        line-height: 1.65;
    }

    /* ======================================================
       KHUNG CHATBOT NỔI DẠNG MESSENGER (THU NHỎ ICON <-> PHÓNG TO BOX)
       ====================================================== */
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
    [data-testid="stMainBlockContainer"] .st-key-quiz_mess_fab .stButton button > *,
    .st-key-quiz_mess_fab button > * {
        display: none !important;
    }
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

    /* Cửa sổ popup Messenger khi phóng to */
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

    /* Khung tin nhắn chat chính trên nền Navy */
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

    /* Ô nhập chat dưới đáy */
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
    /* Ghim cứng cụm gợi ý hỏi tiếp sát ngay trên ô nhập chat */
    [data-testid="stMainBlockContainer"] .st-key-followup_dock,
    .st-key-followup_dock {
        position: fixed !important;
        bottom: 78px !important;
        left: 2.5rem !important;
        right: 2.5rem !important;
        width: auto !important;
        max-width: none !important;
        z-index: 9999 !important;
        background-color: #081C2E !important;
        padding: 8px 0 6px 0 !important;
        border-top: 1px solid rgba(56, 189, 248, 0.18) !important;
        box-sizing: border-box !important;
    }
    section[data-testid="stSidebar"][aria-expanded="true"] ~ section[data-testid="stMain"] .st-key-followup_dock {
        left: calc(21rem + 2.5rem) !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. QUÉT THƯ MỤC PDF & TỰ ĐỘNG NẠP FILE EXCEL NGÂN HÀNG CÂU HỎI (3 DẠNG)
# ==========================================
THU_MUC_PDF = "tai_lieu_pdf"
TEN_EXCEL_UU_TIEN = [
    "quiz_vat_ly.xlsx",
    "Lý-Data chính _5.xlsx",
    "Lý-Data chính .xlsx",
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
    """Ưu tiên tìm quiz_vat_ly.xlsx; nếu đổi tên khác vẫn tự tìm file .xlsx lớn nhất."""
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
    khop = re.match(r"^([A-Ea-e])(?:[\.\)\s:]|$)", s)
    if khop:
        return khop.group(1).upper()

    noi_dung_sach = re.sub(r"^[\.\-\:\s]+", "", s).lower()
    for opt in ds_lua_chon:
        opt_noi_dung = re.sub(r"^[A-E][\.\)]\s*", "", opt).strip().lower()
        if noi_dung_sach and (noi_dung_sach == opt_noi_dung or noi_dung_sach in opt_noi_dung):
            return opt.strip()[0].upper()
    return ""


def tach_dap_an_dung_sai(dap_an_raw):
    """Trích danh sách ['Đúng', 'Sai', ...] từ đáp án chuẩn của câu Đúng/Sai."""
    ds = re.findall(r"(Đúng|Sai)", str(dap_an_raw), flags=re.IGNORECASE)
    if ds:
        return ["Đúng" if x.lower().startswith("đ") else "Sai" for x in ds]
    ky_tu = re.findall(r"(?:[a-d1-4]\s*[-:\.\)]\s*)?([ĐDSđds])(?:\b|[,;\s]|$)", str(dap_an_raw))
    return ["Đúng" if c.upper() in ("Đ", "D") else "Sai" for c in ky_tu]


def chuan_hoa_tra_loi_ngan(van_ban):
    """Chuẩn hóa câu trả lời ngắn để chấm điểm linh hoạt."""
    s = str(van_ban).strip().lower().replace(",", ".")
    return re.sub(r"\s+", " ", s)


TU_DONG_NGHIA_VAT_LY = [
    {"khối lượng", "cân nặng", "trọng lượng", "nặng nhẹ"},
    {"chiều dài", "độ dài", "khoảng cách", "kích thước", "đo dài"},
    {"thể tích", "dung tích", "lượng chất lỏng"},
    {"nhiệt độ", "độ nóng", "độ lạnh", "nóng lạnh"},
    {"thời gian", "khoảng thời gian"},
    {"tốc độ", "vận tốc"},
    {"cường độ dòng điện", "dòng điện"},
    {"hiệu điện thế", "điện áp"},
    {"điện trở", "trở kháng"},
    {"lực", "độ lớn của lực", "cường độ lực"},
    {"áp suất", "áp lực trên diện tích"},
    {"công suất", "tốc độ sinh công"},
]

TU_DUNG_BO_QUA = {
    "các", "dụng", "cụ", "trên", "ảnh", "hình", "dùng", "để", "làm", "gì", "là",
    "đo", "của", "vật", "một", "những", "này", "đó", "được", "sử", "có", "tác",
    "chức", "năng", "giúp", "xác", "định", "tính", "giá", "trị", "kết", "quả"
}


def cham_tra_loi_ngan(user_ans, dap_an_chuan, q_id=None, cau_hoi=""):
    """Chấm Trả lời ngắn linh hoạt: khớp số, từ khóa cốt lõi, từ đồng nghĩa, cuối cùng mới nhờ AI."""
    u = chuan_hoa_tra_loi_ngan(user_ans)
    d = chuan_hoa_tra_loi_ngan(dap_an_chuan)
    if not u:
        return False
    if u == d or (len(u) >= 3 and (u in d or d in u)):
        return True

    # 1. Nếu đáp án chuẩn là giá trị số (vd: "12,5 m/s", "20") -> so khớp con số đầu tiên
    so_d = re.findall(r"-?\d+(?:\.\d+)?", d)
    so_u = re.findall(r"-?\d+(?:\.\d+)?", u)
    if so_d and len(re.sub(r"[^a-zA-ZÀ-ỹ]", "", d)) <= 8:
        if so_u and abs(float(so_u[0]) - float(so_d[0])) <= 1e-2:
            return True
        return False

    # 2. Kiểm tra nhóm từ đồng nghĩa Vật lý
    for nhom in TU_DONG_NGHIA_VAT_LY:
        if any(k in d for k in nhom) and any(k in u for k in nhom):
            return True

    # 3. Trích từ khóa cốt lõi từ đáp án chuẩn
    tu_d = [w for w in re.findall(r"\w+", d) if w not in TU_DUNG_BO_QUA and len(w) > 1]
    tu_u = set(re.findall(r"\w+", u))
    if tu_d:
        so_khop = sum(1 for w in tu_d if w in tu_u)
        if so_khop >= max(1, math.ceil(len(tu_d) * 0.5)):
            return True

    # 4. Fallback AI chấm nhanh ngữ nghĩa (có cache)
    cache = st.session_state.setdefault("tln_grade_cache", {})
    key_c = f"{q_id}_{u}_{d}"
    if key_c in cache:
        return cache[key_c]

    prompt_cham = (
        f"Chấm nhanh câu trả lời ngắn môn Vật lý. Chỉ trả lời duy nhất 1 chữ: DUNG hoặc SAI.\n"
        f"- Câu hỏi: {cau_hoi}\n"
        f"- Đáp án chuẩn: {dap_an_chuan}\n"
        f"- Học sinh trả lời: {user_ans}\n"
        f"Quy tắc: Học sinh chỉ cần nêu đúng từ khóa chính hoặc ý đồng nghĩa sát nghĩa (vd: 'cân nặng' = 'khối lượng', 'chiều dài' = 'độ dài') thì chấm DUNG."
    )
    ket_qua = False
    for ten_model in ["gemini-2.5-flash-lite", "gemini-3.5-flash-lite"]:
        try:
            res = client.models.generate_content(
                model=ten_model,
                contents=prompt_cham,
                config={"max_output_tokens": 10, "temperature": 0.0}
            )
            if res.text:
                ket_qua = "DUNG" in res.text.strip().upper()
                break
        except Exception:
            continue

    cache[key_c] = ket_qua
    return ket_qua


def chuan_hoa_latex(van_ban):
    """Chuyển mọi công thức dạng \(...\) hoặc \[...\] về $...$ / $$...$$ để Streamlit vẽ KaTeX."""
    s = str(van_ban)
    s = re.sub(r"\\\[(.*?)\\\]", r"$$\1$$", s, flags=re.DOTALL)
    s = re.sub(r"\\\((.*?)\\\)", r"$\1$", s, flags=re.DOTALL)
    return s


def chuan_hoa_nguon_hien_thi(nguon_raw, trang_raw="", lop_mac_dinh=None):
    """Quy mọi kiểu ghi nguồn (Excel hoặc tên file PDF trong kho JSON) về 1 định dạng duy nhất."""
    s = f"{nguon_raw or ''} {trang_raw or ''}".strip()
    if not s:
        mon = "KHTN" if (lop_mac_dinh and int(lop_mac_dinh) <= 9) else "Vật lí"
        return f"SGK {mon} lớp {lop_mac_dinh}" if lop_mac_dinh else "SGK Vật lí"

    lop = lay_so_lop(s)
    if lop == 99 and lop_mac_dinh:
        lop = int(lop_mac_dinh)

    mon = "KHTN" if (lop != 99 and lop <= 9) else "Vật lí"

    s_low = s.lower()
    if any(k in s_low for k in ["cánh diều", "canh dieu", "_cd", " cd", "-cd"]):
        bo_sach = " Cánh diều"
    elif any(k in s_low for k in ["kết nối", "ket noi", "kntt"]):
        bo_sach = " Kết nối tri thức"
    elif any(k in s_low for k in ["chân trời", "chan troi", "ctst"]):
        bo_sach = " Chân trời sáng tạo"
    else:
        bo_sach = ""

    khop_trang = re.search(r"\b(?:trang|tr\.?|p\.)\s*(\d+)", s_low)
    if not khop_trang:
        khop_trang = re.search(r"-\s*(\d+)(?:\.0+)?\s*$", s_low)
    phan_trang = f" - Trang {khop_trang.group(1)}" if khop_trang else ""

    if lop != 99:
        return f"SGK {mon} lớp {lop}{bo_sach}{phan_trang}"
    return s


def chuyen_link_anh_drive(url_raw):
    """Chuyển link Google Drive, URL ảnh trực tiếp hoặc đường dẫn ảnh cục bộ thành đường dẫn hiển thị."""
    if pd.isna(url_raw):
        return None, None, None
    s = str(url_raw).strip()
    if not s:
        return None, None, None

    # 1. Link web (Google Drive hoặc link ảnh trực tiếp)
    if s.startswith("http"):
        if "drive.google.com" in s or "docs.google.com" in s:
            khop = re.search(r"(?:/d/|id=)([a-zA-Z0-9_-]+)", s)
            if khop:
                file_id = khop.group(1)
                return f"https://drive.google.com/thumbnail?id={file_id}&sz=w800", s, None
            return None, s, None
        # Nếu là link ảnh trực tiếp (không phải Drive)
        return s, s, None

    # 2. Nếu hyperlink trỏ tới file cục bộ dạng file:///...
    if s.lower().startswith("file:///"):
        duong_dan_sach = s[8:].replace("%20", " ")
        if os.path.exists(duong_dan_sach):
            return None, None, duong_dan_sach

    # 3. Tên file ảnh cục bộ
    if s.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        for duong_dan_thu in [s, os.path.join("images", s), os.path.join("anh", s), os.path.join("05_Data", "images", s)]:
            if os.path.exists(duong_dan_thu):
                return None, None, duong_dan_thu

    return None, None, None

def doc_hyperlink_cot_anh(duong_dan_excel, ten_cot="Thư mục ảnh trên Drive"):
    """Đọc link Google Drive ẩn từ Sheet đầu tiên (khớp 100% với pd.read_excel)."""
    map_link = {}
    try:
        wb = openpyxl.load_workbook(duong_dan_excel, data_only=False)
        ws = wb.worksheets[0]  # Luôn lấy Sheet đầu tiên giống pd.read_excel
        headers = [str(ws.cell(row=1, column=c).value or "").strip().lower() for c in range(1, ws.max_column + 1)]
        target_col = ten_cot.strip().lower()
        if target_col not in headers:
            print(f"[DEBUG] Không thấy cột '{ten_cot}'. Các cột hiện có: {headers}")
            return map_link
        col_idx = headers.index(target_col) + 1

        for r in range(2, ws.max_row + 1):
            cell = ws.cell(row=r, column=col_idx)
            url = None
            if cell.hyperlink and cell.hyperlink.target:
                url = cell.hyperlink.target
            elif isinstance(cell.value, str) and "HYPERLINK(" in cell.value.upper():
                m = re.search(r'HYPERLINK\(\s*"([^"]+)"', cell.value, flags=re.IGNORECASE)
                if m:
                    url = m.group(1)
            if url:
                map_link[r - 2] = url.strip()

        print(f"[DEBUG] Đã đọc được {len(map_link)} hyperlink ảnh. Ví dụ 3 link đầu:", list(map_link.items())[:3])
    except Exception as e:
        print(f"[DEBUG] Lỗi đọc hyperlink Excel: {e}")
    return map_link
@st.cache_resource
def doc_ngan_hang_quiz_cached(duong_dan_excel):
    """Đọc file Excel và chuyển toàn bộ thành ngân hàng câu hỏi đủ 3 dạng."""
    try:
        df = pd.read_excel(duong_dan_excel)
        map_hyperlink_anh = doc_hyperlink_cot_anh(duong_dan_excel, "Thư mục ảnh trên Drive")
    except Exception as e:
        return [], f"Không đọc được file `{duong_dan_excel}`: {e}"

    cot_bat_buoc = ["Lớp", "Câu hỏi", "Đáp án đúng"]
    thieu_cot = [c for c in cot_bat_buoc if c not in df.columns]
    if thieu_cot:
        return [], f"File `{duong_dan_excel}` thiếu cột: {', '.join(thieu_cot)}"

    df_hop_le = df[
        df["Lớp"].notna() & df["Câu hỏi"].notna() & df["Đáp án đúng"].notna()
    ].copy()

    cot_loai = "Loại mẫu" if "Loại mẫu" in df.columns else ("Dạng câu hỏi" if "Dạng câu hỏi" in df.columns else None)
    cot_chu_de = "Chương" if "Chương" in df.columns else ("Chủ đề" if "Chủ đề" in df.columns else None)

    ds_cau_hoi = []
    for stt, (df_idx, row) in enumerate(df_hop_le.iterrows(), start=1):
        so_lop = lay_so_lop(row["Lớp"])
        if so_lop == 99:
            continue
        gia_tri_anh = map_hyperlink_anh.get(df_idx) or (
            row["Thư mục ảnh trên Drive"] if "Thư mục ảnh trên Drive" in df.columns else None
        )
        url_anh_nhung, url_drive_goc, duong_dan_anh_local = chuyen_link_anh_drive(gia_tri_anh)
        loai_raw = str(row[cot_loai]).strip().lower() if cot_loai and pd.notna(row[cot_loai]) else ""
        if "đúng" in loai_raw or "dung" in loai_raw or "sai" in loai_raw:
            dang_chuan = "dung_sai"
        elif "ngắn" in loai_raw or "ngan" in loai_raw or "tự luận" in loai_raw:
            dang_chuan = "tra_loi_ngan"
        elif "trắc" in loai_raw or "trac" in loai_raw:
            dang_chuan = "trac_nghiem"
        else:
            if "Các phương án" not in df.columns or pd.isna(row["Các phương án"]) or str(row["Các phương án"]).strip() == "":
                dang_chuan = "tra_loi_ngan"
            else:
                dang_chuan = "trac_nghiem"

        cau_hoi_text = str(row["Câu hỏi"]).strip()
        dap_an_raw = str(row["Đáp án đúng"]).strip()
        lua_chon = []
        dap_an_dung = dap_an_raw

        if dang_chuan == "trac_nghiem":
            if "Các phương án" not in df.columns or pd.isna(row["Các phương án"]):
                continue
            lua_chon = tach_cac_phuong_an(row["Các phương án"])
            if len(lua_chon) < 2:
                continue
            chu_cai_dung = xac_dinh_chu_cai_dung(dap_an_raw, lua_chon)
            if not chu_cai_dung:
                continue
            dap_an_dung = chu_cai_dung

        elif dang_chuan == "dung_sai":
            pa_raw = "" if ("Các phương án" not in df.columns or pd.isna(row["Các phương án"])) else str(row["Các phương án"]).strip()
            lines = [p.strip() for p in re.split(r"\r?\n+", pa_raw) if p.strip()]
            if len(lines) >= 2:
                lua_chon = lines
            else:
                parts = re.split(r"(?:^|;\s*|\s+)(?=[1-4]\.\s)", cau_hoi_text)
                parts = [re.sub(r"^[1-4]\.\s*", "", p.strip().rstrip(";").strip()) for p in parts if p.strip()]
                if len(parts) == 4:
                    cau_hoi_text = "Quan sát hình ảnh và xác định tính đúng, sai của các nhận định sau:"
                    lua_chon = [f"{chr(97 + i)}) {parts[i]}" for i in range(4)]
                else:
                    continue
            ds_da = tach_dap_an_dung_sai(dap_an_raw)
            if len(ds_da) < len(lua_chon):
                continue
            dap_an_dung = ds_da[:len(lua_chon)]

        else:
            dap_an_dung = dap_an_raw

        chu_de = str(row[cot_chu_de]).strip() if cot_chu_de and pd.notna(row[cot_chu_de]) else "Chung"
        muc_do = str(row["Mức độ"]).strip() if "Mức độ" in df.columns and pd.notna(row["Mức độ"]) else "Nhận biết"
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
                tri_thuc_goi_y = f"Ôn lại kiến thức trọng tâm trong chương **{chu_de}** (Lớp {so_lop})."

        ten_nguon = str(row["Tên nguồn"]).strip() if "Tên nguồn" in df.columns and pd.notna(row["Tên nguồn"]) else ""
        trang_nguon = (
            str(row["Trang hoặc URL nguồn"]).strip()
            if "Trang hoặc URL nguồn" in df.columns and pd.notna(row["Trang hoặc URL nguồn"])
            else ""
        )
        nguon_day_du = " - ".join([x for x in [ten_nguon, trang_nguon] if x])




        ds_cau_hoi.append({
            "id": stt,
            "lop": so_lop,
            "dang": dang_chuan,
            "muc_do": muc_do,
            "chu_de": chu_de,
            "cau_hoi": cau_hoi_text,
            "lua_chon": lua_chon,
            "dap_an_dung": dap_an_dung,
            "dap_an_day_du": dap_an_raw,
            "giai_thich": giai_thich,
            "goi_y": tri_thuc_goi_y,
            "nguon": nguon_day_du,
            "anh_url": url_anh_nhung,
            "drive_url": url_drive_goc,
            "anh_local": duong_dan_anh_local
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


@st.cache_resource
def lay_chi_muc_theo_lop():
    """Phân sẵn danh sách chỉ số đoạn SGK theo từng khối lớp 6..12 để tìm cực nhanh."""
    chi_muc = {}
    for i, muc in enumerate(kho_tri_thuc):
        lop_i = lay_so_lop(muc.get("nguon", ""))
        chi_muc.setdefault(lop_i, []).append(i)
    return chi_muc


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
@st.cache_resource
def tai_vector_db():
    """Nạp ChromaDB và mô hình embedding ONNX đã tạo sẵn."""
    if not os.path.isdir("chroma_db"):
        return None, None
    try:
        embed_model = TextEmbedding(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        client_db = chromadb.PersistentClient(path="chroma_db")
        collection = client_db.get_collection(name="sgk_vat_ly")
        return collection, embed_model
    except Exception:
        return None, None


vector_collection, vector_embed_model = tai_vector_db()
@st.cache_data(ttl=3600)
def lay_bo_loc_chuong_bai(lop_loc=None):
    """Lấy danh sách Chương và Bài hiện có trong ChromaDB theo Lớp đã chọn."""
    if vector_collection is None:
        return [], []
    try:
        where_f = {"lop": int(lop_loc)} if (lop_loc and int(lop_loc) in range(6, 13)) else None
        du_lieu = vector_collection.get(where=where_f, include=["metadatas"])
        metas = du_lieu.get("metadatas") or []

        mau_chuong_hop_le = re.compile(r"^(Chương|CHƯƠNG|Chủ đề|CHỦ ĐỀ)\s+([0-9]+|[IVX]+)\b")
        mau_bai_hop_le = re.compile(r"^(Bài|BÀI)\s+[0-9]+\b")

        ds_chuong = sorted({
            m.get("chuong", "").strip()
            for m in metas
            if m.get("chuong") and mau_chuong_hop_le.match(str(m.get("chuong")).strip())
        })
        ds_bai = sorted({
            m.get("bai", "").strip()
            for m in metas
            if m.get("bai") and mau_bai_hop_le.match(str(m.get("bai")).strip())
        })
        return ds_chuong, ds_bai
    except Exception:
        return [], []


def tim_kiem_vector(truy_van, top_k=6, lop_loc=None, chuong_loc=None, bai_loc=None):
    """Hybrid Search: ưu tiên 3 đoạn BM25 (khớp từ khóa chính xác) + 3 đoạn ChromaDB (ngữ nghĩa)."""
    ket_qua = []
    da_co = set()

    # 1. Lấy trước Top-3 từ BM25 để chắc chắn có đoạn chứa đúng từ khóa (vd: "quãng đường")
    so_bm25 = min(3, top_k)
    for diem_bm, idx in tim_kiem_bm25(truy_van, top_k=10):
        muc = kho_tri_thuc[idx]
        if lop_loc and lay_so_lop(muc.get("nguon", "")) != int(lop_loc):
            continue
        khoa = (muc.get("nguon", ""), muc.get("trang", ""), muc["noi_dung"][:60])
        if khoa not in da_co:
            da_co.add(khoa)
            ket_qua.append((min(0.99, diem_bm / 20.0), muc["noi_dung"], muc["nguon"], muc["trang"]))
        if len(ket_qua) >= so_bm25:
            break

    # 2. Lấy thêm phần còn lại từ ChromaDB (ngữ nghĩa + lọc Lớp / Chương / Bài)
    if vector_collection is not None and vector_embed_model is not None and len(ket_qua) < top_k:
        truy_van_tim = truy_van.strip()
        if len(truy_van_tim.split()) <= 4:
            truy_van_tim = f"{truy_van_tim} khái niệm công thức vật lí"

        vec = list(vector_embed_model.embed([truy_van_tim]))[0].tolist()

        cac_muc_loc = []
        dieu_kien = []
        if lop_loc and int(lop_loc) in range(6, 13):
            dieu_kien.append({"lop": int(lop_loc)})
        if chuong_loc and chuong_loc != "Tất cả chương":
            dieu_kien.append({"chuong": chuong_loc})
        if bai_loc and bai_loc != "Tất cả bài":
            dieu_kien.append({"bai": bai_loc})

        if len(dieu_kien) == 1:
            cac_muc_loc.append(dieu_kien[0])
        elif len(dieu_kien) > 1:
            cac_muc_loc.append({"$and": dieu_kien})

        if lop_loc and int(lop_loc) in range(6, 13):
            cac_muc_loc.append({"lop": int(lop_loc)})
        cac_muc_loc.append(None)

        for wf in cac_muc_loc:
            kq = vector_collection.query(
                query_embeddings=[vec],
                n_results=top_k,
                where=wf
            )
            if kq and kq.get("documents") and kq["documents"][0]:
                for doc, meta, dist in zip(kq["documents"][0], kq["metadatas"][0], kq["distances"][0]):
                    khoa = (meta.get("nguon", ""), meta.get("trang", ""), doc[:60])
                    if khoa not in da_co:
                        da_co.add(khoa)
                        diem_td = max(0.0, 1.0 - float(dist))
                        ket_qua.append((diem_td, doc, meta.get("nguon", ""), meta.get("trang", "")))
                    if len(ket_qua) >= top_k:
                        break
                break

    return ket_qua[:top_k]

# === HẾT ĐOẠN MỚI ===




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


def lay_giai_thich_y_dung_sai(q, i_y, noi_dung_y, dap_an_chuan_y, lop_hien_tai):
    chu_cai = chr(97 + i_y)
    so_thu_tu = str(i_y + 1)
    gt_excel = str(q.get("giai_thich", "")).strip()
    nguon_excel = chuan_hoa_nguon_hien_thi(q.get("nguon", ""), lop_mac_dinh=lop_hien_tai)

    # 1. Excel đã có giải thích tách riêng từng ý -> dùng luôn Excel
    cac_nhan = re.findall(r"(?:^|[\n;\s])([a-d1-4])(?:\)\s*|\.\s+)", gt_excel, flags=re.IGNORECASE)
    if len(cac_nhan) >= 2:
        mau_tach = rf"(?:^|[\n;\s])(?:{chu_cai}|{so_thu_tu})(?:\)\s*|\.\s+)(.+?)(?=(?:[\n;\s][a-d1-4](?:\)\s*|\.\s+)|$))"
        khop = re.search(mau_tach, gt_excel, flags=re.IGNORECASE | re.DOTALL)
        if khop:
            return khop.group(1).strip().rstrip(";"), nguon_excel

    # 2. Excel chỉ có 1 ý giải thích và đáp án chuẩn là Sai -> dùng luôn Excel
    if gt_excel and str(dap_an_chuan_y).strip().lower() == "sai":
        return gt_excel, nguon_excel

    # 3. Cache theo đúng lớp + câu + ý
    cache = st.session_state.setdefault("ds_ai_explain_cache", {})
    cache_key = f"DS_V6_L{lop_hien_tai}_{q['id']}_{i_y}_{dap_an_chuan_y}"
    if cache_key in cache and cache[cache_key][0]:
        return cache[cache_key]

    # 4. Ưu tiên tìm đúng trang SGK đã ghi trong Excel (nếu có) để tránh nhảy sang bài khác
    ds_idx_lop = lay_chi_muc_theo_lop().get(int(lop_hien_tai), [])
    khop_trang_excel = re.search(r"\b(?:trang|tr\.?|p\.)\s*(\d+)", str(q.get("nguon", "")).lower())
    best_idx = None

    if khop_trang_excel:
        so_trang_muc_tieu = khop_trang_excel.group(1)
        for i in ds_idx_lop:
            trang_i = str(kho_tri_thuc[i].get("trang", ""))
            if re.search(rf"\b{so_trang_muc_tieu}\b", trang_i):
                best_idx = i
                break

    # Nếu Excel không ghi trang hoặc không khớp trang -> mới tìm BM25 trong đúng lớp
    if best_idx is None:
        truy_van = f"{q.get('chu_de', '')} {noi_dung_y}"
        cac_tu_tv = tach_tu(truy_van)
        k1, b = 1.5, 0.75
        best_score = 0.0
        for i in ds_idx_lop:
            bang_dem = danh_sach_dem[i]
            do_dai_doc = danh_sach_do_dai[i]
            diem = 0.0
            for tu in cac_tu_tv:
                if tu not in bang_dem:
                    continue
                tf = bang_dem[tu]
                df = so_tai_lieu_chua_tu[tu]
                idf = math.log((N - df + 0.5) / (df + 0.5) + 1.0)
                diem += idf * (tf * (k1 + 1.0)) / (tf + k1 * (1.0 - b + b * (do_dai_doc / do_dai_trung_binh)))
            if diem > best_score:
                best_score, best_idx = diem, i

    if best_idx is not None:
        nguon_tra_ve = nguon_excel
        noi_dung_sgk = kho_tri_thuc[best_idx]["noi_dung"].strip()[:700] if best_idx is not None else ""

    prompt_gt = (
        f"Bạn là giáo viên Vật lí lớp {lop_hien_tai}. Hãy viết đúng 1 câu ngắn gọn (tối đa 28 từ) "
        f"giải thích trực tiếp vì sao nhận định sau là {dap_an_chuan_y}.\n"
        f"- Chỉ bám đúng khái niệm/hiện tượng được nhắc trong nhận định, KHÔNG thêm chi tiết thừa không liên quan "
        f"(như lực đàn hồi, công thức hay ví dụ khác nếu nhận định không hỏi tới).\n"
        f"- Đi thẳng vào lý do, KHÔNG mở đầu bằng 'Nhận định đúng/sai vì...'.\n"
        f"Nhận định: {noi_dung_y}\n"
        f"Đoạn SGK tham khảo ({nguon_tra_ve}): {noi_dung_sgk}"
    )

    giai_thich_ai = ""
    for ten_model in ["gemini-2.5-flash-lite", "gemini-3.5-flash-lite", "gemini-2.5-flash"]:
        try:
            res = client.models.generate_content(
                model=ten_model,
                contents=prompt_gt,
                config={"max_output_tokens": 100, "temperature": 0.1}
            )
            if res.text and res.text.strip():
                giai_thich_ai = res.text.strip()
                break
        except Exception:
            continue

    if not giai_thich_ai:
        if best_idx is not None:
            trich = kho_tri_thuc[best_idx]["noi_dung"].strip()
            giai_thich_ai = (trich[:220].rsplit(" ", 1)[0] + "...") if len(trich) > 220 else trich
        else:
            giai_thich_ai = f"Xem lại kiến thức chương {q.get('chu_de', '')} trong {nguon_tra_ve}."

    ket_qua = (giai_thich_ai, nguon_tra_ve)
    cache[cache_key] = ket_qua
    return ket_qua


def tao_prompt_mess_quiz(cau_hoi_user, lop_hien_tai, ds_hien_thi, lich_su_mess):
    """Tạo prompt cho khung chat nhanh: bắt đa dạng cách gọi số câu (đủ cả 3 dạng), nhớ ngữ cảnh khi phản bác."""
    mau_so_cau = r"(?:câu(?:\s+hỏi)?(?:\s+số|\s+thứ)?|bài(?:\s+tập)?(?:\s+số)?|#)\s*(\d+)"
    cac_so_cau = re.findall(mau_so_cau, cau_hoi_user.lower())

    if not cac_so_cau and lich_su_mess:
        for m in reversed(lich_su_mess[-4:]):
            tim_lai = re.findall(mau_so_cau, m["content"].lower())
            if tim_lai:
                cac_so_cau = tim_lai
                break

    ten_dang_map = {
        "trac_nghiem": "Trắc nghiệm nhiều lựa chọn",
        "dung_sai": "Đúng / Sai (4 ý a, b, c, d)",
        "tra_loi_ngan": "Trả lời ngắn"
    }
    ngu_canh_cau_quiz = []
    tu_khoa_them = ""

    for so_str in dict.fromkeys(cac_so_cau[:2]):
        so_int = int(so_str)
        if 1 <= so_int <= len(ds_hien_thi):
            q = ds_hien_thi[so_int - 1]
            opts = "\n".join(q["lua_chon"]) if q["lua_chon"] else "(Không có phương án - dạng Trả lời ngắn)"
            ngu_canh_cau_quiz.append(
                f"--- Câu {so_int} (Lớp {lop_hien_tai} - {ten_dang_map.get(q['dang'], '')} - Chương: {q['chu_de']} - Mức độ: {q['muc_do']}) ---\n"
                f"Đề bài: {q['cau_hoi']}\n"
                f"Các phương án / các ý:\n{opts}\n"
                f"Đáp án chuẩn trong ngân hàng: {q['dap_an_day_du']}\n"
                f"Tri thức gợi ý: {q['goi_y']}\n"
                f"Giải thích ngắn: {q['giai_thich']}\n"
                f"Nguồn: {q['nguon']}"
            )
            tu_khoa_them += f" {q['cau_hoi']} {q['chu_de']} {q['dap_an_day_du']} {q['giai_thich']}"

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

    return f"""Bạn là trợ lý học tập môn Vật lí (KHTN lớp 6–9 phần Vật lí và Vật lí lớp 10–12) đang hỗ trợ trực tiếp trong khung chat nhanh của trang Ôn tập Lớp {lop_hien_tai}.

    QUY TẮC BẮT BUỘC:
    1. PHẠM VI MÔN HỌC (CHẶN CÂU HỎI NGOÀI LỀ):
       - Mọi câu hỏi KHÔNG thuộc môn Vật lí (ví dụ: môn Sinh, Hóa, Toán, Văn, Sử, Địa, hỏi hôm nay thứ mấy, thời tiết, chuyện đời sống, tán gẫu...) -> CHỈ trả lời đúng một câu duy nhất:
         "Đây là hệ thống hỏi đáp chỉ phụ trách trả lời môn Vật Lí."
       - Không giải thích thêm, không gợi ý sang chủ đề khác.
    2. NGUỒN DỮ LIỆU ĐỘC QUYỀN TỪ HỆ THỐNG & SGK:
   - CHỈ được sử dụng thông tin có trong "Thông tin câu hỏi học sinh đang hỏi tới" và "Tài liệu SGK tham khảo" bên dưới.
   - Tuyệt đối KHÔNG tự tổng hợp hoặc bịa thêm kiến thức từ bên ngoài SGK.
   - Khi "Thông tin câu hỏi học sinh đang hỏi tới" ĐÃ CÓ dữ liệu của câu (đề bài, đáp án chuẩn, gợi ý, giải thích, nguồn): TUYỆT ĐỐI KHÔNG được trả lời "Hiện tại không tìm thấy nội dung này trong kho dữ liệu SGK của hệ thống." Hãy dùng trực tiếp dữ liệu câu hỏi đó kết hợp với đoạn SGK tham khảo để giải thích rõ ràng cho học sinh.
   - CHỈ trả lời "Hiện tại không tìm thấy nội dung này trong kho dữ liệu SGK của hệ thống." khi học sinh hỏi một kiến thức Vật lí tự do (không hỏi về câu ôn tập) mà "Tài liệu SGK tham khảo" hoàn toàn không có thông tin.
    3. XỬ LÝ KHI HỌC SINH PHẢN BÁC / THẮC MẮC CÂU ÔN TẬP (vd: "Tôi không đồng ý với câu 1", "Tại sao câu 1 lại trả lời như vậy"):
   - Dựa trực tiếp vào đáp án chuẩn, gợi ý, giải thích và nguồn SGK của câu đó để phân tích rõ vì sao đáp án đúng là như vậy (trích kèm ý trong Tài liệu SGK tham khảo nếu có).
    4. TRÌNH BÀY:
       - Ngắn gọn, rõ ràng, dùng LaTeX `$...$` cho công thức và đại lượng Vật lí.

    Lịch sử chat gần nhất:  
    {lich_su_gan}

    Thông tin câu hỏi học sinh đang hỏi tới:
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

def kiem_tra_trang_thai_cau(q, lop_hien_tai, ver):
    """Trả về (da_tra_loi: bool, la_dung: bool) cho cả 3 dạng câu hỏi."""
    if q["dang"] == "trac_nghiem":
        val = st.session_state.get(f"q_{lop_hien_tai}_{ver}_{q['id']}")
        if val is None:
            return False, False
        return True, (val.strip()[0].upper() == q["dap_an_dung"])

    elif q["dang"] == "dung_sai":
        cac_chon = [
            st.session_state.get(f"q_ds_{lop_hien_tai}_{ver}_{q['id']}_{i_y}")
            for i_y in range(len(q["lua_chon"]))
        ]
        if not cac_chon or any(v is None for v in cac_chon):
            return False, False
        ds_chuan = q["dap_an_dung"]
        dung_het = all(cac_chon[i].lower() == ds_chuan[i].lower() for i in range(len(cac_chon)))
        return True, dung_het

    else:
        val = st.session_state.get(f"q_tln_{lop_hien_tai}_{ver}_{q['id']}", "")
        if str(val).strip() == "":
            return False, False
        return True, cham_tra_loi_ngan(val, q["dap_an_dung"], q_id=q["id"], cau_hoi=q["cau_hoi"])

def luu_feedback_csv(cau_hoi, tra_loi, danh_gia):
    """Lưu đánh giá 👍 / 👎 của người dùng ra file feedback_log.csv."""
    file_log = "feedback_log.csv"
    da_ton_tai = os.path.exists(file_log)
    with open(file_log, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if not da_ton_tai:
            writer.writerow(["Thoi_gian", "Danh_gia", "Cau_hoi", "Tra_loi_tom_tat"])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            danh_gia,
            cau_hoi,
            str(tra_loi)[:250].replace("\n", " ")
        ])
# ==========================================
# 4. QUẢN LÝ PHIÊN, CHẾ ĐỘ XEM & SIDEBAR
# ==========================================

if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

if "active_view" not in st.session_state:
    st.session_state.active_view = "chat"

if "quiz_menu_open" not in st.session_state:
    st.session_state.quiz_menu_open = True

if "selected_quiz_grade" not in st.session_state:
    st.session_state.selected_quiz_grade = None

if "selected_quiz_type" not in st.session_state:
    st.session_state.selected_quiz_type = None

if "quiz_reset_version" not in st.session_state:
    st.session_state.quiz_reset_version = {}

if "mess_chat_open" not in st.session_state:
    st.session_state.mess_chat_open = False

if "quiz_mess_chats" not in st.session_state:
    st.session_state.quiz_mess_chats = {}

if "quiz_mess_pending" not in st.session_state:
    st.session_state.quiz_mess_pending = {}
if "pending_quick_prompt" not in st.session_state:
    st.session_state.pending_quick_prompt = None

if "feedback_map" not in st.session_state:
    st.session_state.feedback_map = {}

ATOM_SVG_SMALL = (
    '<svg width="28" height="28" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<circle cx="32" cy="32" r="5" fill="#38BDF8"/>'
    '<ellipse cx="32" cy="32" rx="25" ry="10" stroke="#38BDF8" stroke-width="3"/>'
    '<ellipse cx="32" cy="32" rx="25" ry="10" transform="rotate(60 32 32)" stroke="#38BDF8" stroke-width="3"/>'
    '<ellipse cx="32" cy="32" rx="25" ry="10" transform="rotate(120 32 32)" stroke="#38BDF8" stroke-width="3"/>'
    '</svg>'
)

ICON_DUNG_SVG = (
    '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M4.5 12.75L9.5 17.75L19.5 6.75" stroke="#22C55E" stroke-width="3.6" stroke-linecap="square" stroke-linejoin="miter"/>'
    '</svg>'
)

ICON_SAI_SVG = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M6 6L18 18M18 6L6 18" stroke="#EF4444" stroke-width="3.6" stroke-linecap="square"/>'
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
                    st.session_state.selected_quiz_type = None
                    st.session_state.active_view = "quiz"
                    st.rerun()

    if st.button(
        "📖  Kho học liệu SGK",
        key="btn_open_sgk",
        width="stretch",
        type="primary" if st.session_state.active_view == "sgk" else "secondary"
    ):
        st.session_state.active_view = "sgk"
        st.rerun()



# ==========================================
# 5. CHẾ ĐỘ ÔN TẬP THEO KHỐI LỚP (3 Ô CHỌN DẠNG BÀI) + CHATBOT MESSENGER NỔI
# ==========================================
if st.session_state.active_view == "quiz":
    lop_hien_tai = st.session_state.selected_quiz_grade

    if loi_nap_excel:
        if st.button("← Quay lại trò chuyện", key="back_from_quiz_err"):
            st.session_state.active_view = "chat"
            st.rerun()
        st.error(loi_nap_excel)

    elif lop_hien_tai is None:
        if st.button("← Quay lại trò chuyện", key="back_from_quiz_none"):
            st.session_state.active_view = "chat"
            st.rerun()
        st.info("👈 Hãy chọn một khối lớp (**Lớp 6 → Lớp 12**) ở mục **🎯 Luyện tập Trắc nghiệm** bên thanh trái để bắt đầu.")

    else:
        cau_cua_lop = [q for q in ngan_hang_quiz if q["lop"] == lop_hien_tai]
        mon_hoc = "Khoa học tự nhiên (Phần Vật lý)" if lop_hien_tai <= 9 else "Vật lí"

        # ------------------------------------------------------
        # MÀN HÌNH 1: CHỌN 1 TRONG 3 DẠNG BÀI
        # ------------------------------------------------------
        if st.session_state.selected_quiz_type is None:
            col_back, _ = st.columns([1.6, 5])
            with col_back:
                if st.button("← Quay lại trò chuyện", width="stretch", key="back_from_quiz_cards"):
                    st.session_state.active_view = "chat"
                    st.rerun()

            so_tn = sum(1 for q in cau_cua_lop if q["dang"] == "trac_nghiem")
            so_ds = sum(1 for q in cau_cua_lop if q["dang"] == "dung_sai")
            so_tln = sum(1 for q in cau_cua_lop if q["dang"] == "tra_loi_ngan")

            st.markdown(
                f'<div class="sgk-header">'
                f'<h2>🎯 Chọn dạng bài ôn tập — Lớp {lop_hien_tai} ({mon_hoc})</h2>'
                f'<p>Chọn 1 trong 3 dạng bài chuẩn chương trình GDPT 2018 bên dưới (tổng cộng <b>{len(cau_cua_lop)} câu hỏi</b>).</p>'
                f'</div>',
                unsafe_allow_html=True
            )

            col1, col2, col3 = st.columns(3, gap="medium")
            with col1:
                with st.container(border=True):
                    st.markdown(
                        f'<div class="quiz-type-card-title">📝 Trắc nghiệm</div>'
                        f'<div class="quiz-type-card-desc">Chọn 1 phương án đúng nhất trong 4 lựa chọn A, B, C, D.</div>'
                        f'<div class="quiz-type-card-count">{so_tn} câu hỏi</div>',
                        unsafe_allow_html=True
                    )
                    if st.button("Làm Trắc nghiệm →", key=f"choose_tn_{lop_hien_tai}", width="stretch", type="primary"):
                        st.session_state.selected_quiz_type = "trac_nghiem"
                        st.rerun()

            with col2:
                with st.container(border=True):
                    st.markdown(
                        f'<div class="quiz-type-card-title">✅ Đúng / Sai</div>'
                        f'<div class="quiz-type-card-desc">Đánh giá tính Đúng hoặc Sai cho từng nhận định a), b), c), d).</div>'
                        f'<div class="quiz-type-card-count">{so_ds} câu hỏi</div>',
                        unsafe_allow_html=True
                    )
                    if st.button("Làm Đúng / Sai →", key=f"choose_ds_{lop_hien_tai}", width="stretch", type="primary"):
                        st.session_state.selected_quiz_type = "dung_sai"
                        st.rerun()

            with col3:
                with st.container(border=True):
                    st.markdown(
                        f'<div class="quiz-type-card-title">✍️ Trả lời ngắn</div>'
                        f'<div class="quiz-type-card-desc">Tính toán hoặc suy luận và nhập trực tiếp đáp án vào ô trống.</div>'
                        f'<div class="quiz-type-card-count">{so_tln} câu hỏi</div>',
                        unsafe_allow_html=True
                    )
                    if st.button("Làm Trả lời ngắn →", key=f"choose_tln_{lop_hien_tai}", width="stretch", type="primary"):
                        st.session_state.selected_quiz_type = "tra_loi_ngan"
                        st.rerun()

        # ------------------------------------------------------
        # MÀN HÌNH 2: LÀM BÀI THEO DẠNG ĐÃ CHỌN + BỘ LỌC + CHATBOT MESSENGER NỔI
        # ------------------------------------------------------
        else:
            dang_hien_tai = st.session_state.selected_quiz_type
            ten_dang_map = {
                "trac_nghiem": "Trắc nghiệm nhiều lựa chọn",
                "dung_sai": "Đúng / Sai (4 ý a, b, c, d)",
                "tra_loi_ngan": "Trả lời ngắn"
            }

            col_b1, col_b2, _ = st.columns([1.8, 2.0, 3.2], gap="small")
            with col_b1:
                if st.button("← Quay lại trò chuyện", width="stretch", key="back_from_quiz"):
                    st.session_state.active_view = "chat"
                    st.rerun()
            with col_b2:
                if st.button(f"← Đổi dạng bài (Lớp {lop_hien_tai})", width="stretch", key="btn_back_3_types"):
                    st.session_state.selected_quiz_type = None
                    st.rerun()

            cau_theo_dang = [q for q in cau_cua_lop if q["dang"] == dang_hien_tai]

            st.markdown(
                f'<div class="sgk-header">'
                f'<h2>🎯 Lớp {lop_hien_tai} — {ten_dang_map[dang_hien_tai]}</h2>'
                f'<p>Tổng cộng <b>{len(cau_theo_dang)} câu hỏi</b>. Làm trực tiếp từng câu để chấm điểm ngay; nếu làm sai sẽ hiện đáp án, giải thích và nguồn ngay dưới câu đó.</p>'
                f'</div>',
                unsafe_allow_html=True
            )

            if not cau_theo_dang:
                st.warning(f"Chưa có câu hỏi dạng **{ten_dang_map[dang_hien_tai]}** cho **Lớp {lop_hien_tai}**.")
            else:
                ver_key = f"{lop_hien_tai}_{dang_hien_tai}"
                ver = st.session_state.quiz_reset_version.get(ver_key, 0)

                ds_chu_de = ["Tất cả chương"] + sorted(list({q["chu_de"] for q in cau_theo_dang if q["chu_de"]}))
                ds_muc_do = ["Tất cả mức độ", "Nhận biết", "Thông hiểu", "Vận dụng"]
                ds_so_cau = ["Tất cả", "10 câu", "20 câu", "30 câu"]

                c_cd, c_md, c_sc, c_reset = st.columns([2.5, 1.5, 1.2, 1.3], vertical_alignment="bottom")
                with c_cd:
                    chu_de_loc = st.selectbox(
                        "Lọc theo chương / chủ đề",
                        options=ds_chu_de,
                        key=f"filter_topic_{ver_key}"
                    )
                with c_md:
                    muc_do_loc = st.selectbox(
                        "Lọc theo mức độ",
                        options=ds_muc_do,
                        key=f"filter_level_{ver_key}"
                    )
                with c_sc:
                    so_cau_loc = st.selectbox(
                        "Số câu hiển thị",
                        options=ds_so_cau,
                        key=f"filter_limit_{ver_key}"
                    )
                with c_reset:
                    if st.button("🔄 Làm lại", width="stretch", key=f"reset_{ver_key}"):
                        st.session_state.quiz_reset_version[ver_key] = ver + 1
                        st.session_state.pop("ds_ai_explain_cache", None)
                        st.rerun()

                ds_loc = cau_theo_dang
                if chu_de_loc != "Tất cả chương":
                    ds_loc = [q for q in ds_loc if q["chu_de"] == chu_de_loc]
                if muc_do_loc != "Tất cả mức độ":
                    ds_loc = [q for q in ds_loc if q["muc_do"] == muc_do_loc]
                if so_cau_loc != "Tất cả":
                    gioi_han = int(so_cau_loc.split()[0])
                    ds_loc = ds_loc[:gioi_han]

                da_lam = 0
                so_dung = 0
                ds_cau_sai = []
                for q in ds_loc:
                    tl, dung = kiem_tra_trang_thai_cau(q, lop_hien_tai, ver)
                    if tl:
                        da_lam += 1
                        if dung:
                            so_dung += 1
                        else:
                            ds_cau_sai.append(q)

                chi_xem_cau_sai = st.checkbox(
                    f"📝 Chỉ hiển thị các câu làm sai để ôn lại ({len(ds_cau_sai)} câu)",
                    key=f"only_wrong_{ver_key}"
                )

                ds_hien_thi = ds_cau_sai if chi_xem_cau_sai else ds_loc

                ti_le = f"{(so_dung / da_lam * 100):.0f}%" if da_lam > 0 else "0%"
                st.markdown(
                    f'<div class="quiz-stats-bar">'
                    f'<span>📋 Hiển thị: <b>{len(ds_hien_thi)} câu</b></span>'
                    f'<span>✍️ Đã trả lời: <b>{da_lam}/{len(ds_loc)}</b></span>'
                    f'<span>✅ Đúng: <b>{so_dung}/{da_lam}</b> ({ti_le})</span>'
                    f'<span>❌ Sai cần ôn lại: <b>{len(ds_cau_sai)}</b></span>'
                    f'</div>',
                    unsafe_allow_html=True
                )

                if not ds_hien_thi:
                    if chi_xem_cau_sai:
                        st.success("🎉 Hiện chưa có câu nào làm sai trong danh sách này!")
                    else:
                        st.info("Không có câu hỏi nào khớp với bộ lọc bạn đã chọn.")

                # Hiển thị từng câu hỏi
                for idx, q in enumerate(ds_hien_thi, start=1):
                    with st.container(border=True):
                        st.markdown(
                            f'<span class="quiz-topic-tag">Lớp {lop_hien_tai} • {html.escape(q["chu_de"])}</span>'
                            f'<span class="quiz-level-tag">{html.escape(q["muc_do"])}</span>'
                            f'<div class="quiz-q-title">Câu {idx}: {html.escape(q["cau_hoi"])}</div>',
                            unsafe_allow_html=True
                        )

                        # Hiển thị hình ảnh
                        if q.get("anh_url"):
                            st.markdown(
                                f'<div style="margin: 6px 0 8px 0;">'
                                f'<img src="{q["anh_url"]}" loading="lazy" '
                                f'style="max-width: 460px; max-height: 340px; width: auto; border-radius: 10px; '
                                f'border: 1px solid rgba(56,189,248,0.35); background: #FFFFFF;" />'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                        elif q.get("anh_local"):
                            st.image(q["anh_local"], width=420)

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

                        nguon_chuan = chuan_hoa_nguon_hien_thi(q.get("nguon", ""), lop_mac_dinh=lop_hien_tai)
                        gt_latex = chuan_hoa_latex(q.get("giai_thich", ""))

                        # --- DẠNG 1: TRẮC NGHIỆM NHIỀU LỰA CHỌN ---
                        if q["dang"] == "trac_nghiem":
                            lua_chon_user = st.radio(
                                label=f"Chọn đáp án câu {idx}",
                                options=q["lua_chon"],
                                index=None,
                                key=f"q_{lop_hien_tai}_{ver}_{q['id']}",
                                label_visibility="collapsed"
                            )
                            if lua_chon_user is not None:
                                chu_cai_user = lua_chon_user.strip()[0].upper()
                                la_dung = cham_tra_loi_ngan(tra_loi_ngan, q["dap_an_dung"], q_id=q["id"], cau_hoi=q["cau_hoi"])
                                if la_dung:
                                    st.markdown(
                                        '<div class="quiz-result-ok"><b>✅ Chính xác!</b></div>',
                                        unsafe_allow_html=True
                                    )
                                else:
                                    noi_dung_loi = (
                                        f"**Chưa đúng** (Bạn chọn: **{chu_cai_user}**) — "
                                        f"Đáp án đúng: **{q['dap_an_day_du']}**"
                                    )
                                    if gt_latex:
                                        noi_dung_loi += f"\n\n💡 **Giải thích:** {gt_latex}"
                                    noi_dung_loi += f"\n\n📖 **Nguồn:** {nguon_chuan}"
                                    st.error(noi_dung_loi)

                        # --- DẠNG 2: ĐÚNG / SAI (4 Ý a, b, c, d) ---
                        elif q["dang"] == "dung_sai":
                            ds_da_chuan = q["dap_an_dung"]

                            for i_y, noi_dung_y in enumerate(q["lua_chon"]):
                                c_text, c_rad, c_icon = st.columns([5.3, 0.95, 0.25], gap="small",
                                                                   vertical_alignment="center")
                                with c_text:
                                    st.markdown(
                                        f'<div class="quiz-ds-row">{html.escape(noi_dung_y)}</div>',
                                        unsafe_allow_html=True
                                    )
                                with c_rad:
                                    val_y = st.radio(
                                        label=f"Ý {i_y + 1} câu {idx}",
                                        options=["Đúng", "Sai"],
                                        index=None,
                                        horizontal=True,
                                        key=f"q_ds_{lop_hien_tai}_{ver}_{q['id']}_{i_y}",
                                        label_visibility="collapsed"
                                    )
                                with c_icon:
                                    if val_y is not None:
                                        la_y_dung = (val_y.lower() == ds_da_chuan[i_y].lower())
                                        icon_hien = ICON_DUNG_SVG if la_y_dung else ICON_SAI_SVG
                                        st.markdown(
                                            f'<div style="display:flex; align-items:center; justify-content:flex-start; '
                                            f'position:relative; top:-6px; left:-4px; line-height:1;">{icon_hien}</div>',
                                            unsafe_allow_html=True
                                        )
                                # Nếu chọn sai -> hiện giải thích + nguồn ngay dưới ý đó (full chiều ngang, hỗ trợ LaTeX)
                                if val_y is not None and str(val_y).strip().lower() != str(ds_da_chuan[i_y]).strip().lower():
                                    gt_y, nguon_y = lay_giai_thich_y_dung_sai(
                                        q, i_y, noi_dung_y, ds_da_chuan[i_y], lop_hien_tai
                                    )
                                    gt_y_latex = chuan_hoa_latex(gt_y)
                                    st.error(
                                        f"**Chưa đúng** — Đáp án đúng của ý này là: **{ds_da_chuan[i_y]}**\n\n"
                                        f"💡 **Giải thích:** {gt_y_latex}\n\n"
                                        f"📖 **Nguồn:** {nguon_y}"
                                    )

                        # --- DẠNG 3: TRẢ LỜI NGẮN ---
                        else:
                            col_inp, col_chk = st.columns([4.2, 1.3], vertical_alignment="bottom")
                            with col_inp:
                                tra_loi_ngan = st.text_input(
                                    f"Nhập đáp án câu {idx}",
                                    placeholder="Nhập kết quả của bạn rồi nhấn Enter hoặc bấm Kiểm tra...",
                                    key=f"q_tln_{lop_hien_tai}_{ver}_{q['id']}",
                                    label_visibility="collapsed"
                                )
                            with col_chk:
                                da_bam_ktra = st.button(
                                    "Kiểm tra",
                                    key=f"btn_tln_{lop_hien_tai}_{ver}_{q['id']}",
                                    width="stretch"
                                )

                            if (da_bam_ktra or tra_loi_ngan.strip() != "") and tra_loi_ngan.strip() != "":
                                la_dung = cham_tra_loi_ngan(tra_loi_ngan, q["dap_an_dung"], q_id=q["id"], cau_hoi=q["cau_hoi"])
                                if la_dung:
                                    st.markdown(
                                        '<div class="quiz-result-ok"><b>✅ Chính xác!</b></div>',
                                        unsafe_allow_html=True
                                    )
                                else:
                                    noi_dung_loi = (
                                        f"**Chưa đúng** (Bạn nhập: **{tra_loi_ngan}**) — "
                                        f"Đáp án đúng: **{q['dap_an_day_du']}**"
                                    )
                                    if gt_latex:
                                        noi_dung_loi += f"\n\n💡 **Giải thích:** {gt_latex}"
                                    noi_dung_loi += f"\n\n📖 **Nguồn:** {nguon_chuan}"
                                    st.error(noi_dung_loi)

                # Chừa khoảng trống cuối trang để icon Messenger nổi không che câu cuối
                st.markdown("<div style='height: 95px;'></div>", unsafe_allow_html=True)

                # ------------------------------------------------------
                # KHUNG CHATBOT NỔI DẠNG MESSENGER
                # ------------------------------------------------------
                if lop_hien_tai not in st.session_state.quiz_mess_chats:
                    st.session_state.quiz_mess_chats[lop_hien_tai] = []
                ds_mess = st.session_state.quiz_mess_chats[lop_hien_tai]
                cau_dang_cho = st.session_state.quiz_mess_pending.get(lop_hien_tai)

                if not st.session_state.mess_chat_open:
                    with st.container(key="quiz_mess_fab"):
                        if st.button("💬", key="btn_open_mess_fab", help=f"Mở khung chat nhanh AI (Lớp {lop_hien_tai})"):
                            st.session_state.mess_chat_open = True
                            st.rerun()
                else:
                    with st.container(key="quiz_mess_popup"):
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

                            if cau_dang_cho:
                                with st.chat_message("assistant", avatar="⚛️"):
                                    cho_ai_tra_loi = st.empty()
                                    cho_ai_tra_loi.markdown("⏳ *Đang suy nghĩ câu trả lời...*")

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

                        if nut_gui_mess and cau_hoi_mess.strip():
                            noi_dung_hoi = cau_hoi_mess.strip()
                            ds_mess.append({"role": "user", "content": noi_dung_hoi})
                            st.session_state.quiz_mess_pending[lop_hien_tai] = noi_dung_hoi
                            st.rerun()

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
    with st.expander("🔍 Bộ lọc phạm vi SGK (theo Lớp)", expanded=False):
        lop_chat_chon = st.selectbox(
            "Lọc theo Lớp",
            options=["Tất cả lớp (6–12)", "Lớp 6", "Lớp 7", "Lớp 8", "Lớp 9", "Lớp 10", "Lớp 11", "Lớp 12"],
            key="chat_filter_grade"
        )
    lop_loc_so = None if lop_chat_chon.startswith("Tất cả") else int(lop_chat_chon.split()[-1])

    cid_hien_tai = st.session_state.current_chat_id
    tin_nhan_hien_tai = (
        st.session_state.conversations[cid_hien_tai]["messages"]
        if cid_hien_tai and cid_hien_tai in st.session_state.conversations
        else []
    )

    if len(tin_nhan_hien_tai) == 0:
        st.markdown(
            '<div class="welcome-box" style="margin-top: 10vh; margin-bottom: 1.5rem;">'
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

        # --- NÚT GỢI Ý CÂU HỎI MẪU (QUICK PROMPTS) ---
        st.markdown(
            "<div style='text-align:center; color:#94A3B8; margin-bottom:12px; font-size:0.95rem;'>"
            "💡 Chọn nhanh một câu hỏi gợi ý bên dưới hoặc nhập câu hỏi của bạn:</div>",
            unsafe_allow_html=True
        )
        cau_goi_y = [
            "Quãng đường đi được và độ dịch chuyển khác nhau thế nào?",
            "Định luật II Newton phát biểu như thế nào?",
            "Biên độ và chu kì của dao động điều hòa là gì?",
            "Công thức tính định luật Ôm cho đoạn mạch là gì?"
        ]
        c_g1, c_g2 = st.columns(2, gap="small")
        for idx_g, text_g in enumerate(cau_goi_y):
            with (c_g1 if idx_g % 2 == 0 else c_g2):
                if st.button(f"✨ {text_g}", key=f"quick_prompt_{idx_g}", use_container_width=True):
                    st.session_state.pending_quick_prompt = text_g
                    st.rerun()
    else:
        for idx_msg, msg in enumerate(tin_nhan_hien_tai):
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

                # --- NÚT ĐÁNH GIÁ PHẢN HỒI 👍 / 👎 ---
                if msg["role"] == "assistant":
                    fb_key = f"fb_{cid_hien_tai}_{idx_msg}"
                    da_danh_gia = st.session_state.feedback_map.get(fb_key)
                    cau_hoi_truoc_do = tin_nhan_hien_tai[idx_msg - 1]["content"] if idx_msg > 0 else ""

                    if da_danh_gia:
                        st.markdown(
                            f"<div style='color:#34D399; font-size:0.9rem; margin-top:4px;'>"
                            f"✅ Đã ghi nhận phản hồi của bạn: <b>{da_danh_gia}</b></div>",
                            unsafe_allow_html=True
                        )
                    else:
                        c_up, c_down, _ = st.columns([0.9, 1.1, 6], gap="small")
                        with c_up:
                            if st.button("👍 Hữu ích", key=f"up_{fb_key}", use_container_width=True):
                                st.session_state.feedback_map[fb_key] = "Hữu ích (👍)"
                                luu_feedback_csv(cau_hoi_truoc_do, msg["content"], "Huu_ich")
                                st.rerun()
                        with c_down:
                            if st.button("👎 Chưa tốt", key=f"down_{fb_key}", use_container_width=True):
                                st.session_state.feedback_map[fb_key] = "Chưa tốt (👎)"
                                luu_feedback_csv(cau_hoi_truoc_do, msg["content"], "Chua_tot")
                                st.rerun()
        # --- GỢI Ý CÂU HỎI TIẾP THEO (HIỆN NGAY TRÊN Ô NHẬP CHAT) ---
        if len(tin_nhan_hien_tai) > 0 and tin_nhan_hien_tai[-1]["role"] == "assistant":
            st.markdown(
                "<div style='color:#94A3B8; font-size:0.88rem; margin: 10px 0 6px 2px;'>"
                "💡 Gợi ý hỏi tiếp:</div>",
                unsafe_allow_html=True
            )
            goi_y_tiep = [
                "Cho ví dụ minh họa thực tế theo SGK về nội dung trên?",
                "Các công thức và đơn vị liên quan là gì?",
                "Ra 1 câu hỏi trắc nghiệm ngắn về nội dung vừa giải thích."
            ]
            cols_gy = st.columns(3, gap="small")
            for idx_gt, text_gt in enumerate(goi_y_tiep):
                with cols_gy[idx_gt]:
                    if st.button(
                            f"✨ {text_gt}",
                            key=f"followup_{cid_hien_tai}_{len(tin_nhan_hien_tai)}_{idx_gt}",
                            use_container_width=True
                    ):
                        st.session_state.pending_quick_prompt = text_gt
                        st.rerun()
    du_lieu_nhap = st.chat_input(
                "Nhập câu hỏi hoặc bấm 📎 để tải ảnh bài tập...",
                accept_file=True,
                file_type=["png", "jpg", "jpeg", "webp"]
            )

    goi_y_dang_cho = st.session_state.get("pending_quick_prompt")
    if goi_y_dang_cho:
        st.session_state.pending_quick_prompt = None

    if du_lieu_nhap is not None or goi_y_dang_cho:
        if goi_y_dang_cho:
            cau_hoi_thuc_te = goi_y_dang_cho
            anh_hien_tai = None
        else:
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

            cum_noi_tiep = [
                "câu này", "hình trên", "ảnh trên", "trên", "đáp án",
                "không đồng ý", "phản bác", "sai rồi", "nhầm", "vì sao",
                "tại sao", "chắc không", "giải thích lại", "phương án",
                "liên quan", "vừa giải thích", "vừa nêu", "ví dụ",
                "công thức", "đơn vị", "trắc nghiệm", "tương tự"
            ]
            la_cau_noi_tiep = any(cum in noi_dung_hien_thi.lower() for cum in cum_noi_tiep)

            truy_van = f"{noi_dung_hien_thi} {tu_khoa_anh}".strip()
            if la_cau_noi_tiep and len(ds_tin_nhan) > 1:
                # Tìm lại câu hỏi gốc gần nhất (không phải câu hỏi nối tiếp) trong lịch sử
                cau_goc = cau_hoi_truoc
                for m in reversed(ds_tin_nhan[:-1]):
                    if m["role"] == "user" and not any(c in m["content"].lower() for c in cum_noi_tiep):
                        cau_goc = m["content"]
                        break
                truy_van = f"{cau_goc} {noi_dung_hien_thi} {tu_khoa_lich_su}".strip()

            top_ket_qua = top_ket_qua = tim_kiem_vector(truy_van, top_k=6, lop_loc=lop_loc_so)

            bang_chung_list = []
            for diem, noi_dung_doan, nguon_doan, trang_doan in top_ket_qua:
                dong_nguon = f"**[{nguon_doan} - {trang_doan}]** *(Độ tương đồng: {diem:.2f})*"
                bang_chung_list.append(f"{dong_nguon}\n\n{noi_dung_doan}")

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

            prompt = f"""Bạn là trợ lý hỏi đáp môn Vật lí chương trình phổ thông Việt Nam từ lớp 6 đến lớp 12 (gồm phần Vật lí trong KHTN 6–9 và Vật lí 10–12).
    
            QUY TẮC BẮT BUỘC:
            1. PHẠM VI MÔN HỌC (CHẶN CÂU HỎI NGOÀI LỀ):
               - Nếu người dùng gửi hình ảnh dụng cụ/thí nghiệm và hỏi tác dụng, cách dùng hoặc giải thích hiện tượng mà đoạn trích SGK chỉ nêu câu hỏi thảo luận/giới thiệu chung, HÃY dựa trên kiến thức Vật lí phổ thông chuẩn xác để nêu rõ công dụng cụ thể của từng đối tượng trong hình (vẫn giữ nguồn SGK tương ứng).
               - Mọi câu hỏi hoặc hình ảnh KHÔNG liên quan đến môn Vật lí (ví dụ: môn Sinh, Hóa, Văn, Sử, Địa, hỏi hôm nay thứ mấy, tin tức, chuyện đời sống, tán gẫu...) -> CHỈ trả lời đúng một câu duy nhất:
                 "Đây là hệ thống hỏi đáp chỉ phụ trách trả lời môn Vật Lí."
               - Không nói thêm bất kỳ câu nào khác và không ghi phần Nguồn.
            2. NGUỒN DỮ LIỆU ĐỘC QUYỀN TỪ SGK (KHÔNG TỔNG HỢP BÊN NGOÀI):
               - Nếu trong "Tài liệu tham khảo từ kho SGK" có bất kỳ thông tin, công thức, mối liên hệ hoặc ví dụ nào liên quan đến khái niệm người dùng hỏi (ví dụ hỏi "quãng đường là gì"), HÃY giải thích rõ ràng dựa trên các đoạn SGK đó.
    - CHỈ trả lời "Hiện tại không tìm thấy nội dung này trong kho dữ liệu SGK của hệ thống." khi toàn bộ 6 đoạn SGK hoàn toàn không liên quan gì đến câu hỏi.
            3. XỬ LÝ KHI NGƯỜI DÙNG PHẢN BÁC / KHÔNG ĐỒNG TÌNH:
               - Dựa trên Lịch sử trò chuyện và đối chiếu lại trực tiếp với "Tài liệu tham khảo từ kho SGK" để giải thích lại chặt chẽ từng bước (không trả lời lệch phạm vi).
            4. KIỂM TRA THIẾU ĐỀ BÀI:
               - Nếu người dùng chỉ gửi các phương án A, B, C, D mà cả câu hỏi hiện tại lẫn lịch sử trò chuyện gần nhất đều KHÔNG có câu dẫn đề bài, hãy trả lời ngắn gọn:
                 "Bạn gửi thiếu câu dẫn đề bài rồi, hãy bổ sung đầy đủ đề bài để mình chọn đáp án Vật lí giúp bạn nhé."
            5. ĐỊNH DẠNG TRẢ LỜI (chỉ áp dụng khi có dữ liệu trong kho SGK):
               - Với câu hỏi trắc nghiệm Vật lí (A/B/C/D, Đúng/Sai, trả lời ngắn):
                 - **Đáp án đúng:** [Chữ cái và nội dung đáp án đúng]
                 - **Giải thích (theo SGK):** [Trích dẫn và giải thích dựa trên đoạn SGK bên dưới, dùng LaTeX $...$ cho công thức]
                 {dinh_dang_nguon}
               - Với câu hỏi tự luận / lý thuyết / phản bác:
                 - **Câu trả lời (theo SGK):** [Trích dẫn và trình bày rõ dựa trên đoạn SGK bên dưới, dùng LaTeX $...$ cho công thức]
                 {dinh_dang_nguon}
            6. QUY TẮC NGUỒN:
               - {loai_cau_hoi}
               - Nguồn bắt buộc phải lấy đúng từ thẻ `[...]` trong "Tài liệu tham khảo từ kho SGK", tuyệt đối không tự bịa tên sách hay số trang.
    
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
            co_du_lieu = (
                    "chỉ phụ trách trả lời môn vật lí" not in noi_dung_thuong
                    and "không tìm thấy nội dung này trong kho dữ liệu sgk" not in noi_dung_thuong
                    and "thiếu câu dẫn đề bài" not in noi_dung_thuong
            )

        ds_tin_nhan.append({
            "role": "assistant",
            "content": tra_loi,
            "tai_lieu": tai_lieu if co_du_lieu else "",
            "tu_khoa_anh": tu_khoa_anh if co_du_lieu else ""
        })

        st.rerun()