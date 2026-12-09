# Bằng chứng và bàn giao Day23 cá nhân

Chủ bài: Do Huy Kien / 2A202603216 / L2. Ngày 09/12/2026. **Chỉ commit local; chủ repo tự push sau review.**

## Chạy lại

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
python src/kiem_ho_so.py
```

Checker chính chỉ đọc dữ liệu lô, không đọc đáp án. `kiem_ho_so.py` kiểm tối thiểu 20 cờ khác biệt đã kết luận, mọi OMS cao, cấu trúc/ảnh/đường dẫn, SHA-256 input và tái tạo đủ bảy cột có tính số dòng lặp. Không truy cập GitHub/LMS và không tự push.

## Các file kết quả

| File | Vai trò |
| --- | --- |
| `report_CAB-B01.csv` | 76 dòng cờ sinh từ code |
| `issue_list.csv` | Đối chiếu từng cờ: 67 dòng vấn đề, 6 hợp lệ, 3 cần xem thêm |
| `issue/` | 54 PNG: 26 OMS, 8 biểu đồ và 20 frame DMS |
| `diem_luyen.txt` | Grader CAB-L01: bắt buộc precision 86,7%, recall 100%, 40/40 |
| `kiem_thu.txt` | Log thực tế của bộ test; không coi test gốc là đủ cho toàn bộ TODO |
| `kiem_ho_so.py` | Lệnh kiểm hồ sơ và tái tạo report; chưa lưu log chạy riêng |
| `hash_du_lieu.json` | SHA-256 của 93 tệp đầu vào, kể cả dữ liệu luyện/đáp án luyện |
| `thong_ke.json` | Số cờ, mức, ma trận, mẫu ngoài cờ và số ảnh |
| `prompt_ai.md`, `thu_ai.csv` | Prompt 4 phần và 5 sai/5 đúng đã chạy |

73 dòng kết luận tương ứng **72 khóa cờ khác biệt**, vì I-006/I-007 cùng vị trí/quy tắc, khác nhóm landmark. Không đếm đôi để đạt 20. Toàn bộ 12 OMS cao đều có đối chiếu; ba ca mở là DMS.

## Phạm vi xác nhận và ca mở

Codex đối chiếu bảng/khóa/tọa độ, xem biểu đồ DMS và overlay **thân người OMS đã che vùng đầu**. Không đưa ảnh mặt/video DMS vào AI. Bản PNG đầy đủ chỉ xuất local/repo để người nộp mở. Chưa khẳng định người học đã xem toàn bộ media hoặc có người thứ hai kiểm độc lập.

| Issue cần người nộp xem | Mở local | Cần chốt |
| --- | --- | --- |
| I-009 | `python src/xem.py dms lo/CAB-B01 cab_1003 160` | Một mắt EAR thấp: điểm mí do kính hay mắt thực nhắm? |
| I-013 | `python src/xem.py dms lo/CAB-B01 cab_1004 100` | Cả hai mắt EAR thấp nhưng eye=open: sửa nhãn hay landmark? |
| I-024 | `python src/xem.py dms lo/CAB-B01 cab_1008 150` và video đoạn 124–175 | MAR cao: ngáp/nói/điểm sai; cần động tác theo thời gian |

Ba ca này không tính vào 20 xác nhận; để mở là có chủ đích vì hình học chưa đủ. Cả lô **Hold**, không dùng ca chưa rõ để hợp thức hóa Release.

## Ca đối chứng và điểm cộng

| Nhóm | Bằng chứng lỗi/ca thử | Đối chứng/giới hạn |
| --- | --- | --- |
| Danh tính | I-030 tọa độ không GPS, I-044 biển số, I-053 tên chữ thường | Test GPS tắt không cờ; tọa độ ngoài miền hợp lệ không cờ; regex không bao phủ mọi tên |
| MAR/kịch bản | I-008/I-020 số event lệch kịch bản; I-024 MAR là ứng viên chưa chốt video | Đoạn mouth=closed bình thường không cờ; MAR cao không tự là ngáp; thử biên trong test |
| OMS nâng cao | I-057/I-058 trẻ sai ghế, I-069 belt thiếu căn cứ, I-073 ghế theo hông, I-071 trẻ thiếu person | I-054/I-060/I-072/I-075 ghế trẻ trống; I-056 trẻ đã có nhãn sai seat, không thêm person |
| Vị trí Bài 3 | I-001 nhảy môi ngoài, I-023 điểm ngoài hộp | I-017 head=up gây thứ tự dọc bất thường hợp lệ; lọc chuyển động thứ cấp từ lỗi L/R/ID/outside |

Không tự nhận +10: Coach quyết định theo chất lượng quy tắc, bằng chứng và đối chứng; log nâng cao luyện precision 50%, recall 100%.

## Mẫu ngoài cờ và review

- Tám ảnh không có bất kỳ cờ OMS: 1, 4, 13, 14, 22, 24, 32, 40; seed 23, chọn từ tập sorted không cờ. Chưa thấy lỗi thêm trong phạm vi thân người/annotation được rà.
- Ba frame ngoài đoạn cờ để kiểm cấu trúc: cab_1001/20, cab_1002/300, cab_1008/280; không gọi đó là kiểm thị giác video.
- Xem thêm [Ô 4](../report/team/group_report.md), [báo cáo cá nhân](../report/team/2A202603216_DoHuyKien.md) và [TEAM](../TEAM.md).
- Ô 5 ở `local/tu_cham_2A202603216.csv`, bị Git ignore; tự tải lên mục riêng LMS. Chưa push, chưa gửi LMS.
