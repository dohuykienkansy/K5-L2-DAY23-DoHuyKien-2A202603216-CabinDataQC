"""Quy tắc thuần dữ liệu từ TODO-1; không đọc ảnh/video hoặc đáp án."""

COT_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")


def kiem_phieu(r, phieu):
    if r.get("source") != "real":
        return None
    ma = r.get("consent_id", "").strip()
    if not ma:
        return "thieu_phieu"
    if ma not in phieu:
        return "phieu_khong_ton_tai"
    p = phieu[ma]
    if p.get("person_id") != r.get("person_id"):
        return "phieu_sai_nguoi"
    if any(p.get(c) != "1" for c in COT_TICK) or p.get("nguoi_tick") != "nguoi_tham_gia" or p.get("trang_thai") == "da_rut":
        return "phieu_khong_hop_le"
    return None
