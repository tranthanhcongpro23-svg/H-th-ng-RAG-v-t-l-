import os
import re
import json
import math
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
        font-size: 0.92rem;
        color: #E2E8F0 !important;
        margin-bottom: 4px;
        background: transparent;
    }
    .sidebar-menu-item:hover {
        background: rgba(56, 189, 248, 0.1);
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
        font-size: 0.78rem;
        color: #CBD5E1 !important;
        margin-top: 4px;
    }

    /* Nút Cuộc trò chuyện mới trong Sidebar */
    [data-testid="stSidebar"] .stButton > button {
        background-color: #0D2740 !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(56, 189, 248, 0.25) !important;
        border-radius: 10px;
        font-weight: 500;
        text-align: left;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background-color: #143A5E !important;
        border-color: #38BDF8 !important;
    }

    /* Màn hình chào ở giữa */
    .welcome-box {
        text-align: center;
        margin-top: 8vh;
        margin-bottom: 2.5rem;
    }
    .welcome-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: 3px;
        margin-top: 14px;
    }

    /* 4 Thẻ chức năng 2x2 ở khung chính */
    section[data-testid="stMain"] .stButton > button {
        background-color: #10324F !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(56, 189, 248, 0.3) !important;
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        text-align: left;
        white-space: pre-line;
        line-height: 1.5;
        font-size: 0.95rem;
        transition: all 0.2s ease;
        min-height: 92px;
    }
    section[data-testid="stMain"] .stButton > button:hover {
        background-color: #164266 !important;
        border-color: #38BDF8 !important;
        transform: translateY(-2px);
    }

    /* Khung tin nhắn chat trên nền Navy */
    [data-testid="stChatMessage"] {
        background-color: #0E2A44;
        border: 1px solid rgba(56, 189, 248, 0.18);
        border-radius: 14px;
        padding: 0.9rem 1.2rem;
        margin-bottom: 0.75rem;
        color: #F8FAFC;
    }
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] span {
        color: #F8FAFC;
    }

    /* Ô nhập chat dưới đáy: NỀN TRẮNG, CHỮ ĐEN RÕ RÀNG */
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
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #64748B !important;
    }
    [data-testid="stChatInput"] svg {
        color: #0C2D48 !important;
        fill: #0C2D48 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. NẠP API KEY VÀ KHO TRI THỨC
# ==========================================
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Chưa tìm thấy GEMINI_API_KEY trong file .env!")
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


def tim_kiem_bm25(truy_van, top_k=5):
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


# ==========================================
# 3. TRẠNG THÁI PHIÊN & THANH BÊN (SIDEBAR)
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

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

    if st.button("＋  Cuộc trò chuyện mới", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown(
        '<div class="sidebar-section-label">KHÔNG GIAN HỌC TẬP</div>'
        '<div class="sidebar-menu-item">💬 <span>Lịch sử trò chuyện</span></div>'
        '<div class="sidebar-menu-item">📖 <span>Kho học liệu SGK</span></div>'
        '<div class="sidebar-menu-item">🧮 <span>Công cụ Vật lý</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="knowledge-card">'
        f'<div class="knowledge-label">KHO TRI THỨC HIỆN CÓ</div>'
        f'<div class="knowledge-num">{len(kho_tri_thuc)}</div>'
        f'<div class="knowledge-sub">Đoạn SGK và Excel</div>'
        f'</div>',
        unsafe_allow_html=True
    )

# ==========================================
# 4. MÀN HÌNH CHÀO HOẶC LỊCH SỬ HỘI THOẠI
# ==========================================
if len(st.session_state.messages) == 0:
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
    for msg in st.session_state.messages:
        avatar = "🧑‍🎓" if msg["role"] == "user" else "⚛️"
        with st.chat_message(msg["role"], avatar=avatar):
            if msg.get("image") is not None:
                st.image(msg["image"], width=320)
            st.markdown(msg["content"])
            if msg.get("tai_lieu"):
                with st.expander("📚 Xem bằng chứng tìm được trong kho"):
                    if msg.get("tu_khoa_anh"):
                        st.caption(f"Từ khóa đọc từ ảnh: {msg['tu_khoa_anh']}")
                    st.markdown(msg["tai_lieu"])

# ==========================================
# 5. Ô CHAT TÍCH HỢP TẢI ẢNH NGAY BÊN TRONG
# ==========================================
du_lieu_nhap = st.chat_input(
    "Nhập câu hỏi hoặc bấm 📎 để tải ảnh bài tập...",
    accept_file=True,
    file_type=["png", "jpg", "jpeg", "webp"]
)

cau_hoi_thuc_te = None
anh_hien_tai = None

if st.session_state.pending_prompt:
    cau_hoi_thuc_te = st.session_state.pending_prompt
    st.session_state.pending_prompt = None
elif du_lieu_nhap is not None:
    cau_hoi_thuc_te = du_lieu_nhap.text.strip()
    if du_lieu_nhap.files:
        anh_hien_tai = Image.open(du_lieu_nhap.files[0])

if cau_hoi_thuc_te is not None:
    if cau_hoi_thuc_te == "" and anh_hien_tai is None:
        st.warning("Bạn hãy nhập câu hỏi hoặc đính kèm ảnh ngay trong ô chat nhé.")
    else:
        noi_dung_hien_thi = cau_hoi_thuc_te if cau_hoi_thuc_te != "" else "Giải thích nội dung Vật lý trong hình ảnh này."
        anh_da_nen = nen_anh(anh_hien_tai) if anh_hien_tai is not None else None

        st.session_state.messages.append({
            "role": "user",
            "content": noi_dung_hien_thi,
            "image": anh_da_nen
        })

        with st.chat_message("user", avatar="🧑‍🎓"):
            if anh_da_nen is not None:
                st.image(anh_da_nen, width=320)
            st.markdown(noi_dung_hien_thi)

        with st.chat_message("assistant", avatar="⚛️"):
            tu_khoa_anh = ""
            if anh_da_nen is not None:
                with st.spinner("Đang đọc nhanh nội dung ảnh để tra nguồn SGK..."):
                    tu_khoa_anh = trich_tu_khoa_tu_anh(anh_da_nen)

            truy_van = f"{noi_dung_hien_thi} {tu_khoa_anh}".strip()
            top_ket_qua = tim_kiem_bm25(truy_van, top_k=5)

            bang_chung_list = []
            for diem, chi_so in top_ket_qua:
                muc = kho_tri_thuc[chi_so]
                dong_nguon = f"**[{muc['nguon']} - {muc['trang']}]** *(Điểm khớp: {diem:.2f})*"
                bang_chung_list.append(f"{dong_nguon}\n\n{muc['noi_dung']}")

            tai_lieu = "\n\n---\n\n".join(bang_chung_list) if bang_chung_list else "Không tìm thấy tài liệu liên quan trong kho."

            prompt = f"""Bạn là trợ lý VQA môn Vật lý và Khoa học tự nhiên.
Hãy quan sát hình ảnh đính kèm (nếu có) và CHỈ dựa vào mục Tài liệu tham khảo bên dưới để trả lời và ghi nguồn.
- Bắt buộc ưu tiên trích dẫn đúng tên sách và số trang có trong Tài liệu tham khảo.
- Không tự đoán tên sách bên ngoài nếu không có trong Tài liệu tham khảo.

Tài liệu tham khảo:
{tai_lieu}

Câu hỏi: {noi_dung_hien_thi}

Trình bày ngắn gọn đúng 2 dòng sau:
- **Câu trả lời:** [Trả lời rõ ràng, đúng bản chất Vật lý, dùng LaTeX $...$ cho công thức nếu có]
- **Nguồn:** [Ghi chính xác tên sách và trang từ mục Tài liệu tham khảo]
"""

            if anh_da_nen is not None:
                tra_loi = st.write_stream(goi_gemini_stream([anh_da_nen, prompt]))
            else:
                tra_loi = st.write_stream(goi_gemini_stream(prompt))

            with st.expander("📚 Xem bằng chứng tìm được trong kho"):
                if tu_khoa_anh:
                    st.caption(f"Từ khóa đọc từ ảnh: {tu_khoa_anh}")
                st.markdown(tai_lieu)

        st.session_state.messages.append({
            "role": "assistant",
            "content": tra_loi,
            "tai_lieu": tai_lieu,
            "tu_khoa_anh": tu_khoa_anh
        })