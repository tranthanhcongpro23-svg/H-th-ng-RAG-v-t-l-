import os
import re
import json
import math
import uuid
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
    .sidebar-empty-history {
        font-size: 0.8rem;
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
        font-size: 0.86rem;
        padding: 0.42rem 0.65rem;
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

    /* Nút bấm & Nút tải PDF trong vùng chính */
    [data-testid="stMainBlockContainer"] .stButton button {
        background-color: #10324F !important;
        border: 1px solid rgba(56, 189, 248, 0.45) !important;
        border-radius: 8px !important;
    }
    [data-testid="stMainBlockContainer"] .stButton button p {
        color: #F8FAFC !important;
        font-weight: 600 !important;
    }
    [data-testid="stMainBlockContainer"] .stButton button:hover {
        background-color: #164873 !important;
        border-color: #38BDF8 !important;
    }

    /* Nút Tải PDF: Ô vuông nhỏ gọn, màu Cyan sáng nổi bật, chữ đen đậm cực rõ */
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
        font-size: 0.92rem !important;
        margin: 0 !important;
    }
    [data-testid="stDownloadButton"] button:hover {
        background-color: #7DD3FC !important;
        border-color: #E0F2FE !important;
        transform: translateY(-1px);
    }

    /* Ô tìm kiếm SGK nền trắng chữ đen rõ nét */
    section[data-testid="stMain"] [data-testid="stTextInput"] input {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        border: 1.5px solid #38BDF8 !important;
        border-radius: 10px !important;
    }

    /* Hàng danh sách PDF dạng thẻ nằm ngang */
    section[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #0E2A44 !important;
        border: 1px solid rgba(56, 189, 248, 0.22) !important;
        border-radius: 12px !important;
        padding: 4px 10px !important;
        margin-bottom: 10px !important;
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

    /* Giao diện Kho học liệu SGK */
    .sgk-header {
        margin-bottom: 1.1rem;
        padding-bottom: 0.8rem;
        border-bottom: 1px solid rgba(56, 189, 248, 0.2);
    }
    .sgk-header h2 {
        color: #FFFFFF;
        margin: 0 0 6px 0;
        font-size: 1.65rem;
    }
    .sgk-header p {
        color: #94A3B8;
        margin: 0;
        font-size: 0.96rem;
    }
    .sgk-row-title {
        font-size: 1.06rem;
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
        font-size: 0.78rem;
        font-weight: 700;
        padding: 2px 9px;
        border-radius: 999px;
    }
    .sgk-row-meta {
        font-size: 0.84rem;
        color: #94A3B8;
    }

    /* Khung tin nhắn chat trên nền Navy: CHỮ TO, DỄ ĐỌC */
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
        font-size: 1.15rem !important;
        line-height: 1.65 !important;
    }
    [data-testid="stChatMessage"] .katex {
        font-size: 1.18rem !important;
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
        font-size: 1.1rem !important;
        line-height: 1.5 !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #64748B !important;
        font-size: 1.1rem !important;
    }
    [data-testid="stChatInput"] svg {
        color: #0C2D48 !important;
        fill: #0C2D48 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. QUÉT THƯ MỤC PDF & SẮP XẾP TĂNG DẦN TỪ LỚP 6 -> 12
# ==========================================
THU_MUC_PDF = "tai_lieu_pdf"


def lay_so_lop(ten_file):
    """Tự động nhận diện số lớp 6..12 trong tên file để xếp đúng thứ tự tăng dần."""
    khop = re.search(r"(?<!\d)(1[0-2]|[6-9])(?!\d)", ten_file)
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
    # Xếp tăng dần theo lớp: 6 -> 7 -> 8 -> 9 -> 10 -> 11 -> 12 (file không ghi lớp xếp cuối)
    ds.sort(key=lambda x: (x["lop"], x["ten_file"].lower()))
    return ds


# ==========================================
# 3. NẠP API KEY VÀ KHO TRI THỨC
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
    st.session_state.active_view = "chat"  # "chat" hoặc "sgk"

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
        f'<div class="knowledge-sub">Đoạn SGK và Excel</div>'
        f'</div>',
        unsafe_allow_html=True
    )

# ==========================================
# 5. HIỂN THỊ KHO HỌC LIỆU SGK (XẾP DỌC LỚP 6 -> 12, CHỈ TẢI PDF)
# ==========================================
if st.session_state.active_view == "sgk":
    ds_pdf = lay_danh_sach_pdf()

    col_back, _ = st.columns([1.6, 5])
    with col_back:
        if st.button("← Quay lại trò chuyện", width="stretch"):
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
# 6. KHUNG CHAT VẬT LÝ CHÍNH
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
                    for cum in ["câu này", "hình trên", "ảnh trên", "trên", "đáp án"]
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

                prompt = f"""Bạn là trợ lý RAG chuyên biệt CHỈ trả lời kiến thức, bài tập và câu hỏi trắc nghiệm môn Vật lý (bao gồm phần Vật lý trong KHTN).

QUY TẮC BẮT BUỘC:
1. PHẠM VI CHUYÊN MÔN:
   - Nếu câu hỏi hoặc hình ảnh KHÔNG liên quan đến môn Vật lý (ví dụ: Văn, Sử, Địa, Hóa, Sinh, Toán thuần túy, chuyện đời sống, tán gẫu...) HOẶC kho tài liệu không có kiến thức Vật lý liên quan, TUYỆT ĐỐI KHÔNG giải thích gì thêm, chỉ trả lời đúng 4 chữ:
     Không có dữ liệu.
2. KIỂM TRA THIẾU ĐỀ BÀI:
   - Nếu người dùng chỉ gửi các phương án A, B, C, D mà cả câu hỏi hiện tại lẫn lịch sử trò chuyện gần nhất đều KHÔNG có câu dẫn đề bài, hãy trả lời ngắn gọn:
     "Bạn gửi thiếu câu dẫn đề bài rồi, hãy bổ sung đầy đủ đề bài để mình chọn đáp án Vật lý giúp bạn nhé."
3. CÂU HỎI TRẮC NGHIỆM VẬT LÝ (nhiều lựa chọn A/B/C/D, Đúng/Sai, trả lời ngắn):
   - Được phép vận dụng kiến thức trong Tài liệu tham khảo để suy luận, tính toán và chọn đáp án chính xác nhất (không cần câu hỏi phải xuất hiện nguyên văn trong SGK).
   - Trình bày rõ theo 3 dòng:
     - **Đáp án đúng:** [Ghi chữ cái và nội dung đáp án đúng]
     - **Giải thích:** [Giải thích ngắn gọn, đúng bản chất Vật lý, dùng LaTeX $...$ nếu có công thức]
     {dinh_dang_nguon}
4. CÂU HỎI LÝ THUYẾT / HÌNH ẢNH KHÔNG PHẢI TRẮC NGHIỆM:
   - Trình bày ngắn gọn theo 2 dòng:
     - **Câu trả lời:** [Trả lời rõ ràng, đúng bản chất Vật lý, dùng LaTeX $...$ nếu có công thức]
     {dinh_dang_nguon}
5. QUY TẮC NGUỒN:
   - {loai_cau_hoi}
   - Tuyệt đối không tự bịa tên sách hay số trang không có trong Tài liệu tham khảo.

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