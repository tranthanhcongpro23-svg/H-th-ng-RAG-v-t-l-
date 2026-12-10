import os
import re
import json
import unicodedata
import pandas as pd
from pypdf import PdfReader


def lam_sach_chu(van_ban):
    van_ban = unicodedata.normalize("NFC", van_ban)
    van_ban = re.sub(r"\s+", " ", van_ban)
    return van_ban.strip()


kho_tri_thuc = []

# 1. Nạp dữ liệu từ file Excel
excel_file = None
for fname in os.listdir("."):
    if fname.endswith(".xlsx") and not fname.startswith("~$"):
        excel_file = fname
        break

if excel_file is not None:
    print("Đang đọc file Excel:", excel_file)
    df = pd.read_excel(excel_file)
    if "Unnamed: 0" in df.columns:
        df = df.rename(columns={"Unnamed: 0": "STT"})
    df = df.dropna(subset=["Tri thức gợi ý"])
    df["Môn"] = df["Môn"].replace({"Vật Lí": "Vật lí"})

    so_manh_excel = 0
    for idx, row in df.iterrows():
        tri_thuc = str(row["Tri thức gợi ý"]).strip()
        if tri_thuc == "":
            continue

        stt = str(row["STT"]).replace(".0", "").strip() if ("STT" in df.columns and not pd.isna(row["STT"])) else ""
        mon = "" if pd.isna(row["Môn"]) else str(row["Môn"]).strip()
        lop = "" if pd.isna(row["Lớp"]) else str(row["Lớp"]).replace(".0", "").strip()
        chu_de = "" if pd.isna(row["Chủ đề"]) else str(row["Chủ đề"]).strip()
        nguon = "Không rõ nguồn" if pd.isna(row["Tên nguồn"]) else str(row["Tên nguồn"]).strip()
        trang = "" if pd.isna(row["Trang hoặc URL nguồn"]) else str(row["Trang hoặc URL nguồn"]).strip()
        vung = "" if pd.isna(row["Vùng hoặc đối tượng liên quan"]) else str(row["Vùng hoặc đối tượng liên quan"]).strip()

        noi_dung = f"Môn: {mon} lớp {lop}. Chủ đề: {chu_de}. Đối tượng liên quan: {vung}. Kiến thức: {tri_thuc}"
        kho_tri_thuc.append({
            "stt": stt,
            "nguon": nguon,
            "trang": trang,
            "noi_dung": lam_sach_chu(noi_dung)
        })
        so_manh_excel = so_manh_excel + 1

    print("-> Đã nạp", so_manh_excel, "mảnh tri thức từ Excel.")

# 2. Nạp dữ liệu từ thư mục PDF sách giáo khoa
thu_muc_pdf = "tai_lieu_pdf"
so_manh_pdf = 0

if os.path.exists(thu_muc_pdf):
    for fname in sorted(os.listdir(thu_muc_pdf)):
        if not fname.lower().endswith(".pdf"):
            continue

        duong_dan_pdf = os.path.join(thu_muc_pdf, fname)
        print("Đang đọc file PDF:", fname)
        reader = PdfReader(duong_dan_pdf)

        for so_trang in range(len(reader.pages)):
            chu_tho = reader.pages[so_trang].extract_text()
            if chu_tho is None:
                continue

            chu_trang = lam_sach_chu(chu_tho)
            if len(chu_trang) < 40:
                continue

            bat_dau = 0
            while bat_dau < len(chu_trang):
                ket_thuc = bat_dau + 500
                doan = chu_trang[bat_dau:ket_thuc].strip()
                if len(doan) > 40:
                    kho_tri_thuc.append({
                        "stt": "",
                        "nguon": fname.replace(".pdf", ""),
                        "trang": f"Trang {so_trang + 1}",
                        "noi_dung": doan
                    })
                    so_manh_pdf = so_manh_pdf + 1
                if ket_thuc >= len(chu_trang):
                    break
                bat_dau = ket_thuc - 100

    print("-> Đã nạp", so_manh_pdf, "đoạn kiến thức từ thư mục PDF.")

# 3. Lưu toàn bộ kho ra file JSON
with open("kho_tri_thuc.json", "w", encoding="utf-8") as f:
    json.dump(kho_tri_thuc, f, ensure_ascii=False, indent=2)

print("Hoàn tất! Tổng cộng đã lưu", len(kho_tri_thuc), "mảnh tri thức vào kho_tri_thuc.json")