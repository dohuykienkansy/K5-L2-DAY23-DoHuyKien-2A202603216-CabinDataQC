"""Kiểm hồ sơ nộp local; không commit, push hoặc truy cập LMS/GitHub."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from cham_report import COT_DOI_CHIEU, doc_bang, doi_chieu_report

ISSUE_COLUMNS = {"ma_issue", "phan", "doi_tuong", "vi_tri", "anh_cat_hoac_toa_do",
                 "bai_phien_ban_dieu_khoan", "quyet_dinh", "viec_can_lam",
                 "nguoi_xu_ly", "quy_tac_script", "ghi_chu"}


def can(condition, message):
    if not condition:
        raise ValueError(message)


def khoa(row, rule):
    return tuple(row[column].strip() for column in ("phan", "doi_tuong", "vi_tri", rule))


def kiem_tra(root, tai_tao=True):
    root = Path(root)
    report = doc_bang(root / "ket-qua/report_CAB-B01.csv", COT_DOI_CHIEU)
    with (root / "ket-qua/issue_list.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        can(ISSUE_COLUMNS <= set(reader.fieldnames or []), "Issue list thiếu cột mẫu")
        issues = list(reader)
    can(all(None not in r and all(v is not None for v in r.values()) for r in issues), "Issue CSV sai số cột")
    can(len({r["ma_issue"] for r in issues}) == len(issues), "Trùng mã issue")
    can(all(r["quyet_dinh"] in {"loi_that", "hop_le", "can_xem_them"} for r in issues), "Quyết định không hợp lệ")
    keys = {khoa(r, "quy_tac") for r in report}
    can(all(khoa(r, "quy_tac_script") in keys for r in issues), "Có issue không nằm trong report cuối")
    confirmed = [r for r in issues if r["quyet_dinh"] in {"loi_that", "hop_le"}]
    confirmed_keys = {khoa(r, "quy_tac_script") for r in confirmed}
    can(len(confirmed_keys) >= 20, "Chưa đủ 20 cờ khác biệt đã xác nhận")
    high = {khoa(r, "quy_tac") for r in report if r["phan"] == "oms" and r["muc"] == "cao"}
    can(high <= confirmed_keys, f"Thiếu xác nhận OMS cao: {high - confirmed_keys}")
    for r in issues:
        for column in ISSUE_COLUMNS - {"ghi_chu", "vi_tri"}:
            can(bool(r[column].strip()), f"{r['ma_issue']}: thiếu {column}")
        can(bool(r["vi_tri"]) or r["phan"] == "dms", f"{r['ma_issue']}: vị trí trống")
        evidence = r["anh_cat_hoac_toa_do"].strip()
        if evidence.startswith("ket-qua/issue/"):
            path = (root / evidence).resolve()
            can(path.is_relative_to(root.resolve()) and path.is_file(), f"{r['ma_issue']}: thiếu ảnh hoặc đường dẫn ngoài repo")
    for file in ("TEAM.md", "ket-qua/prompt_ai.md", "report/team/group_report.md",
                 "report/team/2A202603216_DoHuyKien.md", "ket-qua/thu_ai.csv"):
        can((root / file).is_file(), f"Thiếu {file}")
    fingerprints = json.loads((root / "ket-qua/hash_du_lieu.json").read_text(encoding="utf-8"))
    for name, expected in fingerprints.items():
        can(hashlib.sha256((root / name).read_bytes()).hexdigest() == expected, f"Input thay đổi: {name}")
    if tai_tao:
        with tempfile.TemporaryDirectory(prefix="cabin_reproduce_") as directory:
            generated = Path(directory) / "report.csv"
            subprocess.run([sys.executable, "-B", str(root / "src/kiem_cabin.py"), str(root / "lo/CAB-B01"),
                            "--out", str(generated)], check=True, capture_output=True)
            fresh = doc_bang(generated, COT_DOI_CHIEU)
            can(doi_chieu_report(fresh, report) == (0, 0), "Report nộp khác report tái tạo")
    return {"co": len(report), "issue": len(issues), "xac_nhan": len(confirmed_keys),
            "oms_cao": len(high), "quyet_dinh": dict(Counter(r["quyet_dinh"] for r in issues)),
            "input_giu_nguyen": len(fingerprints), "tai_tao_khop": tai_tao}


if __name__ == "__main__":
    try:
        result = kiem_tra(Path(__file__).resolve().parents[1])
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as error:
        sys.exit(f"Hồ sơ chưa đạt: {error}")
