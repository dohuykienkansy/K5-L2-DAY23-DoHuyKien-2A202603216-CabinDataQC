"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from cabin_helpers import (doc_json, toa_do, visible, giao_doan, ann_ids, trong_hop,
                           hop_coco, tao_mask, pixel_trong_mask, trung_binh)
from quy_tac_phieu import COT_TICK, kiem_phieu

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = doc_json(os.path.join(hd, "muc_tieu.json"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = doc_json(os.path.join(od, "so_do_ghe.json"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): xy for p in L["diem"].get((clip, frame), [])
            if (xy := toa_do(p)) is not None}


def phat_doan(clip, nhom, muc, bai):
    """nhom[(quy_tac, chi_tiet)] -> số frame thực, không nối qua khoảng trống."""
    for (rule, detail), frames in sorted(nhom.items()):
        for start, end in gop_frame(frames):
            flag("dms", clip, f"{start}-{end}", rule, muc, bai, detail)


def phan_loai_anh(L, image_id):
    annotations = L["anh"].get(image_id, [])
    persons = [a for a in annotations if L["ten_lop"][a["category_id"]] == "person"]
    belts = [a for a in annotations if L["ten_lop"][a["category_id"]] == "seatbelt"]
    return persons, belts

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+(?:_[A-Z][a-z]+)+")
    gps = re.compile(r"\bGPS\b[^\d+-]*[+-]?\d{1,3}\.\d+\s*[,; ]\s*[+-]?\d{1,3}\.\d+", re.I)
    for r in L["manifest"]:
        for column in ("file", "ghi_chu"):
            value = r.get(column, "")
            if bt.search(value):
                flag("hoso", r["file"], column, "danh_tinh_ten", "cao", "Ô 2", "Tên có dạng họ_tên trong metadata")
            if gps.search(value):
                flag("hoso", r["file"], column, "danh_tinh_gps", "cao", "Ô 2", "GPS có cặp tọa độ; cần gỡ metadata vị trí")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    for r in L["manifest"]:
        rule = kiem_phieu(r, L["phieu"])
        if not rule:
            continue
        p = L["phieu"].get(r.get("consent_id"), {})
        reasons = [f"{c}={p.get(c, 'thiếu')}" for c in COT_TICK if p.get(c) != "1"]
        detail = (f"person={r['person_id']}; consent={r.get('consent_id') or '(trống)'}; "
                  f"phiếu.person={p.get('person_id', '(không có)')}; "
                  f"trạng thái={p.get('trang_thai', '')}; người tick={p.get('nguoi_tick', '')}")
        suffix = "; " + ", ".join(reasons) if reasons else ""
        flag("hoso", r["file"], "consent_id", rule, "cao", "Ô 2", detail + suffix)

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    splits = defaultdict(set)
    files = defaultdict(list)
    coverage = Counter()
    for r in L["manifest"]:
        split = L["chia_tap"].get(r["file"])
        if r["source"] in ("synth", "synthetic") and split == "test":
            flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3", "Synthetic chỉ dùng train; đang ở test")
        if r.get("person_id") and split:
            splits[r["person_id"]].add(split)
            files[r["person_id"]].append(f"{r['file']}:{split}")
        if r["source"] == "real":
            person = L["nguoi"].get(r["person_id"], {})
            coverage[(person.get("phu_kien"), r["light"])] += 1
    for person, values in sorted(splits.items()):
        if {"train", "test"} <= values:
            flag("hoso", person, "split", "ro_ri_nguoi", "cao", "Ô 3", "; ".join(files[person]))
    target = L["muc_tieu"]["muc_tieu_moi_o"]
    for accessory in L["muc_tieu"]["hang"]:
        for light in L["muc_tieu"]["cot"]:
            count = coverage[accessory, light]
            if count < target:
                flag("hoso", "ma_tran", f"{accessory}|{light}", "o_thieu", "tb", "Ô 1", f"{count} clip real / mục tiêu {target}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    conditions = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, rows in L["frames"].items():
        bad = defaultdict(list)
        for r in rows:
            for column, allowed in GIA_TRI.items():
                if r.get(column) not in allowed:
                    bad[("gia_tri_khong_hop_le", f"{column}={r.get(column)!r}")].append(int(r["frame"]))
        phat_doan(clip, bad, "cao", "DMS")
        events = [e for e in L["events"].get(clip, []) if int(e["end"]) >= int(e["start"])]
        for e in events:
            name, start, end = e["event"], int(e["start"]), int(e["end"])
            if name not in conditions:
                continue
            part = [r for r in rows if start <= int(r["frame"]) <= end]
            column, value = conditions[name]
            count = sum(r[column] == value for r in part)
            conflict = (any(r["eye"] == "open" for r in part) if name == "eyes_closed"
                        else count * 2 < end - start + 1)
            if conflict:
                flag("dms", clip, f"{start}-{end}", "su_kien_vs_frame", "cao", "DMS",
                     f"event dòng {e['row']} {name}: {count}/{end-start+1} frame {column}={value}")
        for name, (column, value) in conditions.items():
            positive = [int(r["frame"]) for r in rows if r[column] == value]
            for start, end in gop_frame(positive):
                length = end - start + 1
                if length < SO_FRAME_TOI_THIEU[name]:
                    continue
                covered = any(e["event"] == name and giao_doan(start, end, int(e["start"]), int(e["end"])) * 2 >= length
                              for e in events)
                if not covered:
                    flag("dms", clip, f"{start}-{end}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{column}={value} liên tục {length} frame; không có event {name} phủ >=50%")
        for left, right in combinations(events, 2):
            if left["event"] != right["event"]:
                continue
            start = max(int(left["start"]), int(right["start"]))
            end = min(int(left["end"]), int(right["end"]))
            if start <= end:
                flag("dms", clip, f"{start}-{end}", "chong_lan", "cao", "DMS",
                     f"{left['event']} dòng {left['row']} và {right['row']} giao {end-start+1} frame")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        intervals = defaultdict(list)
        for eye in EAR_DIEM:
            values = {int(r["frame"]): ear_mat(diem_dung_duoc(L, clip, int(r["frame"])), eye) for r in rows}
            baseline = [values[int(r["frame"])] for r in rows
                        if r["eye"] == "open" and values[int(r["frame"])] is not None]
            if not baseline or statistics.median(baseline) <= 0:
                continue
            median = statistics.median(baseline)
            threshold = .45 * median
            suspicious = [int(r["frame"]) for r in rows if r["eye"] == "open"
                          and values[int(r["frame"])] is not None and values[int(r["frame"])] < threshold]
            for start, end in gop_frame(suspicious):
                if end - start + 1 >= 5:
                    intervals[start, end].append(f"{eye}: median={median:.4f}, ngưỡng={threshold:.4f}")
        for (start, end), reasons in sorted(intervals.items()):
            flag("dms", clip, f"{start}-{end}", "ear_vs_nhan", "cao", "DMS × Bài 3", "; ".join(reasons))

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    for clip, frames in L["frames"].items():
        bad = defaultdict(list)
        for r in frames:
            frame = int(r["frame"])
            groups = defaultdict(list)
            for p in L["diem"].get((clip, frame), []):
                groups[p["group"]].append(p)
            if not groups:
                bad[("thieu_skeleton", "Thiếu toàn bộ landmark của frame")].append(frame)
            for group, points in groups.items():
                counts = Counter(int(p["point_id"]) for p in points)
                duplicate = sorted(p for p, count in counts.items() if count > 1)
                if duplicate:
                    bad[("trung_point_id", f"group={group}; point_id trùng={duplicate}")].append(frame)
                for name in SKELETON:
                    if not any(p["skeleton"] == name for p in points):
                        bad[("thieu_skeleton", f"group={group}; thiếu {name}")].append(frame)
                conflict = sorted({int(p["point_id"]) for p in points if p["occluded"] == "1" and p["outside"] == "1"})
                if conflict:
                    bad[("occ_va_out", f"group={group}; point={conflict} vừa Occluded vừa Outside")].append(frame)
                for left, right in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                    means = [trung_binh(toa_do(p) for p in points if p["skeleton"] == name and toa_do(p) is not None)
                             for name in (left, right)]
                    if all(v is not None for v in means) and means[0][0] >= means[1][0]:
                        bad[("dao_trai_phai", f"group={group}; x({left}) >= x({right}) theo ảnh")].append(frame)
        phat_doan(clip, bad, "cao", "Bài 3")

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    for image in L["coco"]["images"]:
        persons, belts = phan_loai_anh(L, image["id"])
        masks = {b["id"]: tao_mask(b, (image["width"], image["height"])) for b in belts}
        for person in persons:
            at = person.get("attributes", {})
            diagonal = [b for b in belts if b.get("attributes", {}).get("seat") == at.get("seat")
                        and b.get("attributes", {}).get("part") == "diagonal"]
            if at.get("belt") == "fastened" and not diagonal:
                flag("oms", image["id"], ann_ids(person), "thieu_mat_na", "cao", "Bài 2",
                     f"person #{person['id']} seat={at.get('seat')} fastened nhưng không có diagonal cùng ghế")
            pose = L["pose"].get(person["id"], {})
            for belt in diagonal:
                wrists = [n for n in (10, 11) if visible(pose.get(n)) and pixel_trong_mask(toa_do(pose[n]), masks[belt["id"]])]
                if wrists:
                    flag("oms", image["id"], ann_ids(belt, person), "mat_na_phu_tay", "cao", "Bài 2",
                         f"mask #{belt['id']} chứa cổ tay Visible {wrists} của person #{person['id']}; seat={at.get('seat')}")
        for left, right in combinations(belts, 2):
            a, b = masks[left["id"]], masks[right["id"]]
            small = min(int(a.sum()), int(b.sum()))
            intersection = int((a & b).sum())
            if small and intersection / small > .30:
                flag("oms", image["id"], ann_ids(left, right), "mat_na_trung", "cao", "Bài 2",
                     f"giao={intersection}px / mask nhỏ={small}px = {intersection/small:.2%} >30%")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    for image_id in L["anh"]:
        persons, _ = phan_loai_anh(L, image_id)
        for person in persons:
            pose = L["pose"].get(person["id"], {})
            if not pose:
                flag("oms", image_id, ann_ids(person), "thieu_pose", "cao", "Bài 4", "Person không có skeleton pose")
                continue
            conflict = [n for n, p in sorted(pose.items()) if p["occluded"] == "1" and p["outside"] == "1"]
            if conflict:
                flag("oms", image_id, ann_ids(person), "pose_occ_out", "cao", "Bài 4", f"Điểm {conflict} vừa Occluded vừa Outside")
            count = sum(visible(p) for p in pose.values())
            head = any(toa_do(pose.get(n)) is not None for n in MOC_DAU)
            scopes = {p.get("scope", "").strip() for p in pose.values()}
            if count < NGUONG_POSE_VISIBLE and head and scopes != {"UNCERTAIN_SCOPE"}:
                flag("oms", image_id, ann_ids(person), "pose_thieu_scope", "cao", "Bài 4",
                     f"{count}/17 Visible, còn mốc đầu; scope={sorted(scopes)}; cần UNCERTAIN_SCOPE nhất quán")
            inverted = []
            for right, left in ((6, 7), (12, 13)):
                a, b = toa_do(pose.get(right)), toa_do(pose.get(left))
                if a is not None and b is not None and b[0] >= a[0]:
                    inverted.append(f"x({left}) >= x({right})")
            if inverted:
                flag("oms", image_id, ann_ids(person), "pose_dao_lr", "cao", "Bài 4", "; ".join(inverted) + "; trái/phải theo ảnh")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    name = re.compile(r"\b(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._][a-z]+(?:[._][a-z]+)+")
    coordinates = re.compile(r"(?<!\d)([+-]?\d{1,2}\.\d{3,})\s*[,;]\s*([+-]?\d{1,3}\.\d{3,})(?!\d)")
    plate = re.compile(r"\b\d{2}[A-Z]-\d{3}\.\d{2}\b", re.I)
    for r in L["manifest"]:
        for column in ("file", "ghi_chu"):
            text = r.get(column, "")
            for rule, pattern in (("danh_tinh_ten_nang_cao", name), ("danh_tinh_bien_so", plate)):
                if pattern.search(text):
                    flag("hoso", r["file"], column, rule, "cao", "Ô 2 (+)", f"Dấu hiệu danh tính: {pattern.search(text).group()}")
            match = coordinates.search(text)
            if match and not re.search(r"\bGPS\b", text, re.I) and abs(float(match[1])) <= 90 and abs(float(match[2])) <= 180:
                flag("hoso", r["file"], column, "danh_tinh_gps_nang_cao", "cao", "Ô 2 (+)", "Cặp tọa độ địa lý không có tiền tố GPS")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    manifest = {r["file"]: r for r in L["manifest"]}
    for clip, rows in L["frames"].items():
        values = {int(r["frame"]): mar(diem_dung_duoc(L, clip, int(r["frame"]))) for r in rows}
        baseline = [values[int(r["frame"])] for r in rows if r["mouth"] == "closed" and values[int(r["frame"])] is not None]
        # Heuristic nâng cao: tối thiểu 0.5 và gấp 4 median môi khép; không phải ngưỡng guideline bắt buộc.
        threshold = max(.5, 4 * statistics.median(baseline)) if baseline else .5
        suspicious = [int(r["frame"]) for r in rows if r["mouth"] not in ("yawn", "occluded")
                      and values[int(r["frame"])] is not None and values[int(r["frame"])] > threshold]
        for start, end in gop_frame(suspicious):
            if end - start + 1 >= 10:
                flag("dms", clip, f"{start}-{end}", "mar_vs_nhan", "tb", "DMS × Bài 3 (+)", f"MAR > {threshold:.4f} >=10 frame nhưng mouth không yawn; cần xem chuyển động")
        r = manifest.get(clip + ".mp4", {})
        scenario = L["kich_ban"].get(r.get("scenario"), {})
        expected = scenario.get("su_kien_ky_vong", "")
        actual = Counter(e["event"] for e in L["events"].get(clip, []))
        for event, count in re.findall(r"(yawn|eyes_closed|phone)\s*=\s*(\d+)", expected):
            if actual[event] != int(count):
                flag("dms", clip, "", "lech_kich_ban", "tb", "Kịch bản (+)", f"scenario={r.get('scenario')}: kỳ vọng {event}={count}, nhãn có {actual[event]}; đối chiếu video trước kết luận")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    for image_id, annotations in L["anh"].items():
        persons, _ = phan_loai_anh(L, image_id)
        seats = [a for a in annotations if L["ten_lop"][a["category_id"]] == "child_seat"]
        for person in persons:
            at = person.get("attributes", {})
            pose = L["pose"].get(person["id"], {})
            hips = [toa_do(pose.get(n)) for n in (12, 13)]
            if all(p is not None for p in hips):
                center = trung_binh(hips)
                locations = [seat for seat, box in L["vung_ghe"].items() if trong_hop(center, box)]
                if len(locations) == 1 and at.get("seat") in GHE and locations[0] != at["seat"]:
                    flag("oms", image_id, ann_ids(person), "seat_theo_hong", "tb", "Bài 1 × 4 (+)",
                         f"trung điểm hông={center}; vùng={locations[0]}, thuộc tính seat={at['seat']}")
            if at.get("belt") == "fastened" and all(n in pose for n in (6, 7)) and not any(visible(pose[n]) for n in (6, 7)):
                flag("oms", image_id, ann_ids(person), "belt_khong_can_cu", "tb", "Bài 1 (+)", "Cả hai vai không Visible nhưng belt=fastened; cần xem có dây nhìn thấy độc lập hay không")
            if at.get("age") == "child":
                for seat in seats:
                    x1, y1, x2, y2 = hop_coco(person)
                    if trong_hop(((x1+x2)/2, (y1+y2)/2), hop_coco(seat)) and at.get("seat") != seat.get("attributes", {}).get("seat"):
                        flag("oms", image_id, ann_ids(person, seat), "ghe_tre_lech", "tb", "Bài 1 (+)", "Tâm box trẻ trong child_seat nhưng seat khác nhau")
        for seat in seats:
            number = seat.get("attributes", {}).get("seat")
            if not any(p.get("attributes", {}).get("age") == "child" and p.get("attributes", {}).get("seat") == number for p in persons):
                flag("oms", image_id, ann_ids(seat), "ghe_tre_khong_tre", "thap", "Bài 1 (+)", f"child_seat {number} chưa có person child cùng ghế: ghế trống hợp lệ hay thiếu nhãn trẻ?")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, rows in L["frames"].items():
        bad = defaultdict(list)
        previous = {}
        previous_safe = {}
        previous_orientation = True
        previous_frame = None
        for r in rows:
            frame = int(r["frame"])
            box = tuple(float(r[c]) for c in ("face_x1", "face_y1", "face_x2", "face_y2"))
            points = L["diem"].get((clip, frame), [])
            outside = sorted({int(p["point_id"]) for p in points if toa_do(p) is not None and not trong_hop(toa_do(p), box)})
            if outside:
                bad[("diem_ngoai_hop", f"point={outside} ngoài face bbox")].append(frame)
            current, coordinates, safe = {}, {}, {}
            for name in SKELETON:
                usable = [p for p in points if p["skeleton"] == name and toa_do(p) is not None]
                mapping = {int(p["point_id"]): toa_do(p) for p in usable}
                coordinates[name] = mapping
                safe[name] = len(mapping) == len(usable) and all(trong_hop(xy, box) for xy in mapping.values())
                center = trung_binh(mapping.values())
                if center is not None:
                    current[name] = center
            orientation = all(current[left][0] < current[right][0]
                              for left, right in (("mattrai", "matphai"), ("longmaytrai", "longmayphai"))
                              if left in current and right in current)
            for name, mapping in coordinates.items():
                old = previous.get(name, {})
                # Không suy ra nhảy chuyển động từ điểm Outside, ID trùng, đổi nhóm L/R hoặc điểm ngoài hộp.
                if (previous_frame == frame - 1 and orientation and previous_orientation and safe[name]
                        and previous_safe.get(name) and len(mapping) >= 2 and mapping.keys() == old.keys()):
                    distance = statistics.median(math.dist(xy, old[n]) for n, xy in mapping.items())
                    if distance > .1 * (box[2] - box[0]):
                        bad[("nhay_diem", f"trung vị dịch chuyển skeleton={name} >10% rộng mặt giữa hai frame")].append(frame)
            if all(name in current for name in ("mattrai", "matphai", "songmui", "moingoai")):
                eye_y = (current["mattrai"][1] + current["matphai"][1]) / 2
                if not eye_y < current["songmui"][1] < current["moingoai"][1]:
                    bad[("thu_tu_doc", "Thứ tự dọc mắt–mũi–miệng bất thường; mặt ngửa/camera có thể hợp lệ")].append(frame)
            previous, previous_safe = coordinates, safe
            previous_orientation, previous_frame = orientation, frame
        phat_doan(clip, bad, "thap", "Bài 3 (+)")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    FLAGS.clear()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    FLAGS.sort(key=lambda r: (r["phan"], r["doi_tuong"], r["vi_tri"], r["quy_tac"], r["chi_tiet"]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
