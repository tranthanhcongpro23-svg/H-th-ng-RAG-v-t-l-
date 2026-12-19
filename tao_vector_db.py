import re
import json
import chromadb
from fastembed import TextEmbedding
import chromadb
from fastembed import TextEmbedding
FILE_KHO_JSON = "kho_tri_thuc.json"
THU_MUC_VECTOR_DB = "chroma_db"
TEN_COLLECTION = "sgk_vat_ly"
MODEL_EMBEDDING = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def lay_so_lop(van_ban):
    khop = re.search(r"(?<!\d)(1[0-2]|[6-9])(?!\d)", str(van_ban))
    return int(khop.group(1)) if khop else 0


def tach_metadata(muc):
    nguon = str(muc.get("nguon", "")).strip()
    trang = str(muc.get("trang", "")).strip()
    noi_dung = str(muc.get("noi_dung", "")).strip()

    lop = lay_so_lop(nguon)
    mon = "KHTN" if (6 <= lop <= 9) else "Vật lí"

    s_low = nguon.lower()
    if any(k in s_low for k in ["cánh diều", "canh dieu", "_cd", " cd", "-cd"]):
        bo_sach = "Cánh diều"
    elif any(k in s_low for k in ["kết nối", "ket noi", "kntt"]):
        bo_sach = "Kết nối tri thức"
    elif any(k in s_low for k in ["chân trời", "chan troi", "ctst"]):
        bo_sach = "Chân trời sáng tạo"
    else:
        bo_sach = "Khác"

    khop_chuong = re.search(r"(?:chương|chủ đề)\s+[\dIVX]+[^\n\.;]{0,60}", noi_dung, flags=re.IGNORECASE)
    khop_bai = re.search(r"bài\s+\d+[^\n\.;]{0,60}", noi_dung, flags=re.IGNORECASE)

    chuong = khop_chuong.group(0).strip() if khop_chuong else "Chung"
    bai = khop_bai.group(0).strip() if khop_bai else "Chung"

    return {
        "mon": mon,
        "bo_sach": bo_sach,
        "lop": lop,
        "chuong": chuong,
        "bai": bai,
        "trang": trang,
        "nguon": nguon
    }


def main():
    print("1. Đang đọc kho_tri_thuc.json...")
    with open(FILE_KHO_JSON, "r", encoding="utf-8") as f:
        kho = json.load(f)
    print(f"   -> Tổng số đoạn (chunk): {len(kho)}")

    print(f"2. Đang nạp mô hình embedding tiếng Việt ONNX ({MODEL_EMBEDDING})...")
    embed_model = TextEmbedding(model_name=MODEL_EMBEDDING)

    client_db = chromadb.PersistentClient(path=THU_MUC_VECTOR_DB)
    try:
        client_db.delete_collection(name=TEN_COLLECTION)
    except Exception:
        pass

    collection = client_db.create_collection(
        name=TEN_COLLECTION,
        metadata={"hnsw:space": "cosine"}
    )

    print("3. Đang tạo vector và lưu vào ChromaDB (theo từng lô 100 đoạn)...")
    batch_size = 100
    for i in range(0, len(kho), batch_size):
        lo = kho[i:i + batch_size]
        ids = [f"chunk_{i + j}" for j in range(len(lo))]
        docs = [str(m.get("noi_dung", "")).strip() or " " for m in lo]
        metas = [tach_metadata(m) for m in lo]

        vectors = [v.tolist() for v in embed_model.embed(docs)]
        collection.add(ids=ids, documents=docs, metadatas=metas, embeddings=vectors)
        print(f"   -> Đã nạp {min(i + batch_size, len(kho))}/{len(kho)} đoạn")

    print(f"\n✅ HOÀN TẤT! Vector DB đã lưu tại thư mục: ./{THU_MUC_VECTOR_DB}")

    # Test nhanh truy vấn có lọc theo Lớp 11
    print("\n--- Test truy vấn mẫu (Lọc Lớp 11) ---")
    vec_test = list(embed_model.embed(["Biên độ dao động điều hòa là gì?"]))[0].tolist()
    kq = collection.query(
        query_embeddings=[vec_test],
        n_results=3,
        where={"lop": 11}
    )
    for idx, (doc, meta, dist) in enumerate(zip(kq["documents"][0], kq["metadatas"][0], kq["distances"][0]), 1):
        print(f"[{idx}] Độ tương đồng: {1 - dist:.3f} | {meta['nguon']} - {meta['trang']} | Lớp {meta['lop']}")
        print(f"    Trích đoạn: {doc[:120]}...\n")


if __name__ == "__main__":
    main()