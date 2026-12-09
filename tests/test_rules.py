"""Ca biên độc lập với đáp án CAB-L01 và CAB-B01 cho các quy tắc QC."""

import copy
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc
from cabin_helpers import pixel_trong_mask, tao_mask, toa_do, visible
from quy_tac_phieu import COT_TICK, kiem_phieu


def phieu_cases():
    """Đúng 5 sai + 5 đúng dùng lại trong hồ sơ AI; mỗi fixture độc lập."""
    ticket = dict(person_id="P001", nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc", **dict.fromkeys(COT_TICK, "1"))
    row = dict(file="fixture.mp4", person_id="P001", consent_id="C001", source="real")
    cases = []
    for name, expected in (("S1", "thieu_phieu"), ("S2", "phieu_khong_ton_tai"),
                           ("S3", "phieu_sai_nguoi"), ("S4", "phieu_khong_hop_le"),
                           ("S5", "phieu_khong_hop_le"), ("D1", None), ("D2", None),
                           ("D3", None), ("D4", None), ("D5", None)):
        r, p = row.copy(), {"C001": ticket.copy()}
        if name == "S1": r["consent_id"] = ""
        if name == "S2": r["consent_id"] = "C999"
        if name == "S3": p["C001"]["person_id"] = "P002"
        if name == "S4": p["C001"]["trang_thai"] = "da_rut"
        if name == "S5": p["C001"]["du_lieu"] = "0"
        if name == "D2":
            r.update(person_id="P002", consent_id="C002")
            p = {"C002": dict(ticket, person_id="P002")}
        if name == "D3": r.update(source="synth", consent_id="")
        if name == "D4": p["C001"]["ghi_chu"] = "metadata bổ sung"
        if name == "D5": r.update(source="synth", consent_id="C999")
        cases.append((name, r, p, expected))
    return cases


def lot():
    return dict(manifest=[], nguoi={}, phieu={}, chia_tap={}, kich_ban={},
                muc_tieu=dict(hang=["kinh"], cot=["ham"], muc_tieu_moi_o=2),
                frames=defaultdict(list), events=defaultdict(list), diem=defaultdict(list),
                coco=dict(images=[dict(id=1, width=64, height=64)]), ten_lop={1: "person", 2: "child_seat", 3: "item", 4: "seatbelt"},
                anh=defaultdict(list), pose=defaultdict(dict), vung_ghe={"S1": [0, 0, 30, 63], "S2": [31, 0, 63, 63]})


def frames(count, **changes):
    return [dict(clip="test", frame=str(n), eye="open", mouth="closed", head="front", gaze="road",
                 face_x1="0", face_y1="0", face_x2="64", face_y2="64", **changes) for n in range(count)]


def event(kind, start, end, row=2):
    return dict(event=kind, start=str(start), end=str(end), row=str(row), clip="test")


def point(n=1, x=10, y=10, **changes):
    return dict(point=str(n), x=str(x), y=str(y), occluded="0", outside="0", scope="", **changes)


def person(pid=1, **attributes):
    at = dict(seat="S1", age="adult", belt="fastened")
    at.update(attributes)
    return dict(id=pid, image_id=1, category_id=1, bbox=[0, 0, 30, 60],
                attributes=at)


def belt(pid=2, seat="S1", part="diagonal", polygon=None):
    return dict(id=pid, image_id=1, category_id=4, bbox=[0, 0, 64, 64],
                attributes=dict(seat=seat, part=part), segmentation=[polygon or [10, 10, 20, 10, 20, 30, 10, 30]])


class RuleTests(unittest.TestCase):
    def setUp(self):
        qc.FLAGS.clear()
        self.L = lot()

    def rules(self):
        return [r["quy_tac"] for r in qc.FLAGS]

    def test_ai_five_bad_five_good(self):
        for name, row, tickets, expected in phieu_cases():
            with self.subTest(case=name): self.assertEqual(kiem_phieu(row, tickets), expected)

    def test_all_six_ticks_and_voluntary_choice(self):
        _, row, tickets, _ = phieu_cases()[5]
        for column in COT_TICK + ("nguoi_tick",):
            current = copy.deepcopy(tickets)
            current["C001"][column] = "0"
            self.assertEqual(kiem_phieu(row, current), "phieu_khong_hop_le")

    def test_identity_gps_disabled_is_valid(self):
        self.L["manifest"] = [dict(file="anon.mp4", ghi_chu="GPS tắt; không lưu tọa độ")]
        qc.hoso_danh_tinh_co_ban(self.L)
        qc.tuychon_danh_tinh_nang_cao(self.L)
        self.assertFalse(qc.FLAGS)

    def test_identity_actual_coordinates_and_plate(self):
        self.L["manifest"] = [dict(file="anon.mp4", ghi_chu="GPS 21.0245,105.8412; 30A-512.34")]
        qc.hoso_danh_tinh_co_ban(self.L)
        qc.tuychon_danh_tinh_nang_cao(self.L)
        self.assertEqual(set(self.rules()), {"danh_tinh_gps", "danh_tinh_bien_so"})

    def test_split_leakage_and_synthetic(self):
        self.L["manifest"] = [dict(file=f"f{i}", person_id="P1", source="real" if i < 2 else "synth", light="ham") for i in range(3)]
        self.L["nguoi"] = {"P1": dict(phu_kien="kinh")}
        self.L["chia_tap"] = {"f0": "train", "f1": "test", "f2": "test"}
        qc.todo2_hoso_chia_tap_ma_tran(self.L)
        self.assertEqual(set(self.rules()), {"ro_ri_nguoi", "synth_trong_test"})
        self.assertEqual(self.rules().count("ro_ri_nguoi"), 1)

    def test_matrix_zero_cell_and_synthetic_does_not_count(self):
        self.L["manifest"] = [dict(file="syn", person_id="P1", source="synth", light="ham")]
        self.L["nguoi"] = {"P1": dict(phu_kien="kinh")}
        qc.todo2_hoso_chia_tap_ma_tran(self.L)
        self.assertEqual(self.rules(), ["o_thieu"])
        self.assertEqual(qc.FLAGS[0]["vi_tri"], "kinh|ham")
        self.assertIn("0 clip real", qc.FLAGS[0]["chi_tiet"])

    def test_event_minimum_inclusive(self):
        self.L["events"]["test"] = [event("eyes_closed", 0, 14), event("eyes_closed", 20, 35), event("yawn", 40, 69)]
        qc.dms_bang_su_kien(self.L)
        self.assertEqual(self.rules(), ["su_kien_qua_ngan"])

    def test_event_yawn_exact_half_is_valid(self):
        self.L["frames"]["test"] = frames(30)
        for r in self.L["frames"]["test"][:15]: r["mouth"] = "yawn"
        self.L["events"]["test"] = [event("yawn", 0, 29)]
        qc.todo3_dms_su_kien_vs_frame(self.L)
        self.assertFalse(qc.FLAGS)
        self.L["frames"]["test"][14]["mouth"] = "closed"
        qc.todo3_dms_su_kien_vs_frame(self.L)
        self.assertIn("su_kien_vs_frame", self.rules())

    def test_missing_event_15_vs_16(self):
        for count in (15, 16):
            qc.FLAGS.clear()
            self.L["frames"]["test"] = frames(count)
            for r in self.L["frames"]["test"]: r["eye"] = "closed"
            qc.todo3_dms_su_kien_vs_frame(self.L)
            self.assertEqual("frame_thieu_su_kien" in self.rules(), count == 16)

    def test_missing_event_does_not_join_frame_gaps(self):
        rows = frames(16)
        for n, r in enumerate(rows): r.update(eye="closed", frame=str(n + (100 if n >= 8 else 0)))
        self.L["frames"]["test"] = rows
        qc.todo3_dms_su_kien_vs_frame(self.L)
        self.assertNotIn("frame_thieu_su_kien", self.rules())

    def test_event_coverage_exact_half(self):
        self.L["frames"]["test"] = frames(16)
        for r in self.L["frames"]["test"]: r["eye"] = "closed"
        self.L["events"]["test"] = [event("eyes_closed", 0, 7)]
        qc.todo3_dms_su_kien_vs_frame(self.L)
        self.assertNotIn("frame_thieu_su_kien", self.rules())

    def test_overlapping_nested_events_and_different_types(self):
        self.L["frames"]["test"] = frames(60)
        self.L["events"]["test"] = [event("phone", 0, 59, 2), event("phone", 10, 20, 3), event("phone", 30, 40, 4), event("yawn", 10, 20, 5)]
        qc.todo3_dms_su_kien_vs_frame(self.L)
        self.assertEqual(self.rules().count("chong_lan"), 2)

    def test_invalid_frame_value_is_grouped(self):
        self.L["frames"]["test"] = frames(3)
        for r in self.L["frames"]["test"][1:]: r["gaze"] = "invalid"
        qc.todo3_dms_su_kien_vs_frame(self.L)
        self.assertEqual(self.rules(), ["gia_tri_khong_hop_le"])
        self.assertEqual(qc.FLAGS[0]["vi_tri"], "1-2")

    def test_ear_four_five_and_per_clip_baseline(self):
        for count in (4, 5):
            qc.FLAGS.clear()
            self.L["frames"] = {"a": frames(30), "b": frames(30)}
            def measurement(L, clip, frame): return {"value": .02 if clip == "a" and frame < count else (.30 if clip == "a" else .10)}
            with patch.object(qc, "diem_dung_duoc", side_effect=measurement), patch.object(qc, "ear_mat", side_effect=lambda p, eye: p["value"]):
                qc.todo4_dms_ear(self.L)
            self.assertEqual(len(qc.FLAGS), 1 if count == 5 else 0)
            if count == 5: self.assertEqual(qc.FLAGS[0]["doi_tuong"], "a")

    def test_ear_missing_baseline_does_not_crash(self):
        self.L["frames"]["test"] = frames(20)
        qc.todo4_dms_ear(self.L)
        self.assertFalse(qc.FLAGS)

    def test_landmark_duplicate_and_conflicting_visibility(self):
        self.L["frames"]["test"] = frames(1)
        p = dict(group="F1", skeleton="mattrai", point_id="14", x="10", y="10", occluded="1", outside="1")
        self.L["diem"]["test", 0] = [p, p.copy()]
        qc.todo5_bai3_cau_truc(self.L)
        self.assertIn("trung_point_id", self.rules())
        self.assertIn("occ_va_out", self.rules())
        self.assertIn("thieu_skeleton", self.rules())

    def test_landmark_same_id_in_distinct_groups_is_not_duplicate(self):
        self.L["frames"]["test"] = frames(1)
        self.L["diem"]["test", 0] = [dict(group=g, skeleton="mattrai", point_id="14", x="10", y="10", occluded="0", outside="0") for g in ("F1", "F2")]
        qc.todo5_bai3_cau_truc(self.L)
        self.assertNotIn("trung_point_id", self.rules())

    def test_landmark_frame_with_no_points(self):
        self.L["frames"]["test"] = frames(1)
        qc.todo5_bai3_cau_truc(self.L)
        self.assertEqual(self.rules(), ["thieu_skeleton"])

    def test_visible_and_zero_string(self):
        self.assertTrue(visible(point()))
        self.assertFalse(visible(dict(point(), occluded="1")))
        self.assertIsNone(toa_do(dict(point(), outside="1")))
        self.assertIsNone(toa_do(dict(point(), y="")))

    def test_mask_missing_diagonal_and_other_seat(self):
        self.L["anh"][1] = [person(), belt(part="lap"), belt(pid=3, seat="S2")]
        qc.todo6_bai2_mat_na(self.L)
        self.assertIn("thieu_mat_na", self.rules())

    def test_mask_wrists_in_polygon_not_bbox_and_occluded(self):
        self.L["anh"][1] = [person(), belt()]
        self.L["pose"][1] = {10: point(10, 15, 20), 11: point(11, 40, 40)}
        qc.todo6_bai2_mat_na(self.L)
        self.assertEqual(self.rules(), ["mat_na_phu_tay"])
        qc.FLAGS.clear()
        self.L["pose"][1][10]["occluded"] = "1"
        qc.todo6_bai2_mat_na(self.L)
        self.assertFalse(qc.FLAGS)

    def test_mask_multi_polygon_union(self):
        a = belt()
        a["segmentation"].append([40, 40, 45, 40, 45, 45, 40, 45])
        mask = tao_mask(a, (64, 64))
        self.assertTrue(pixel_trong_mask((42, 42), mask))
        self.assertFalse(pixel_trong_mask((-1, 42), mask))

    def test_mask_overlap_uses_smaller_area(self):
        self.L["anh"][1] = [belt(), belt(pid=3, polygon=[12, 12, 14, 12, 14, 14, 12, 14])]
        qc.todo6_bai2_mat_na(self.L)
        self.assertEqual(self.rules(), ["mat_na_trung"])

    def test_mask_exact_30_percent_not_flagged(self):
        import numpy as np
        self.L["anh"][1] = [belt(), belt(pid=3)]
        a = np.array([[1]*10 + [0]*7], dtype=bool)
        b = np.array([[1]*3 + [0]*7 + [1]*7], dtype=bool)
        with patch.object(qc, "tao_mask", side_effect=[a, b]): qc.todo6_bai2_mat_na(self.L)
        self.assertNotIn("mat_na_trung", self.rules())

    def test_pose_missing_person_not_in_pose_table(self):
        self.L["anh"][1] = [person()]
        qc.todo7_bai4_pose(self.L)
        self.assertEqual(self.rules(), ["thieu_pose"])

    def test_pose_scope_five_six_and_correct(self):
        self.L["anh"][1] = [person()]
        for count, scope, expected in ((5, "", True), (6, "", False), (5, "UNCERTAIN_SCOPE", False)):
            qc.FLAGS.clear()
            self.L["pose"][1] = {n: dict(point(n), scope=scope) for n in range(1, count+1)}
            qc.todo7_bai4_pose(self.L)
            self.assertEqual("pose_thieu_scope" in self.rules(), expected)

    def test_pose_scope_without_head_not_flagged(self):
        self.L["anh"][1] = [person()]
        self.L["pose"][1] = {10: point(10)}
        qc.todo7_bai4_pose(self.L)
        self.assertNotIn("pose_thieu_scope", self.rules())

    def test_pose_crossed_wrists_are_valid(self):
        self.L["anh"][1] = [person()]
        self.L["pose"][1] = {6: point(6, 20), 7: point(7, 10), 12: point(12, 20), 13: point(13, 10),
                              10: point(10, 5), 11: point(11, 30)}
        qc.todo7_bai4_pose(self.L)
        self.assertNotIn("pose_dao_lr", self.rules())

    def test_pose_inverted_hips_and_visibility_conflict(self):
        self.L["anh"][1] = [person()]
        self.L["pose"][1] = {12: point(12, 10), 13: point(13, 20), 14: dict(point(14), occluded="1", outside="1")}
        qc.todo7_bai4_pose(self.L)
        self.assertEqual(set(self.rules()), {"pose_occ_out", "pose_dao_lr"})

    def test_unknown_person_age_and_child_review_not_automatic_errors(self):
        p = person()
        p["attributes"].update(age="child", seat="S3", can_review=True)
        self.L["anh"][1] = [p]
        qc.oms_bai1_co_ban(self.L)
        self.assertFalse(qc.FLAGS)

    def test_bonus_belt_does_not_infer_occlusion_from_absent_pose(self):
        self.L["anh"][1] = [person()]
        qc.tuychon_oms_nang_cao(self.L)
        self.assertNotIn("belt_khong_can_cu", self.rules())

    def test_bonus_empty_child_seat_is_question_low_severity(self):
        self.L["anh"][1] = [dict(id=2, image_id=1, category_id=2, bbox=[0, 0, 30, 30], attributes=dict(seat="S1"))]
        qc.tuychon_oms_nang_cao(self.L)
        self.assertEqual(self.rules(), ["ghe_tre_khong_tre"])
        self.assertEqual(qc.FLAGS[0]["muc"], "thap")

    def test_bonus_identity_lowercase_and_coordinate_ranges(self):
        self.L["manifest"] = [dict(file="tran.thi.binh_test.mp4", ghi_chu="21.024500,105.841200")]
        qc.tuychon_danh_tinh_nang_cao(self.L)
        self.assertEqual(set(self.rules()), {"danh_tinh_ten_nang_cao", "danh_tinh_gps_nang_cao"})
        qc.FLAGS.clear()
        self.L["manifest"] = [dict(file="anon.mp4", ghi_chu="91.024500,205.841200")]
        qc.tuychon_danh_tinh_nang_cao(self.L)
        self.assertFalse(qc.FLAGS)


if __name__ == "__main__":
    unittest.main()
