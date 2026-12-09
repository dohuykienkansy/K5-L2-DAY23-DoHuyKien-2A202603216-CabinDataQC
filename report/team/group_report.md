# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động CAB-B01

Người chịu trách nhiệm: **Do Huy Kien — 2A202603216 — L2**. Ngày lập: **09/12/2026, GMT+7**. Cá nhân, có Codex hỗ trợ triển khai và đối chiếu. Quy ước: Day21-DMS, Day22-OMS, docstring Day23 và `docs/ma-quy-tac.md`; không tự đặt số điều khoản của guideline lớp chưa có trong repo.

## 1. Máy quét gì

```powershell
python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```

| Phần | Số mục quét | Số cờ | Cờ mức cao |
| --- | --- | ---: | ---: |
| Hồ sơ | 354 dòng manifest: 300 real, 54 synth; nối người, phiếu, chia tập, kịch bản, mục tiêu | 29 | 26 |
| DMS | 8 clip, 2.880 frame, 11 dòng event, 143.695 dòng landmark | 24 | 18 |
| OMS | 40 ảnh, 264 annotation: 97 person, 150 seatbelt, 10 child_seat, 7 item; 1.632 dòng pose | 23 | 12 |
| Tổng | Các phần có đơn vị khác nhau, không cộng số mục thành một kích thước mẫu | **76** | **56** |

76 là số dòng cờ, không phải số lỗi độc lập. I-006/I-007 cùng clip/đoạn/quy tắc nhưng khác nhóm mắt/lông mày; chỉ tính một khóa khi kiểm số cờ khác biệt. Cờ event đảo/thiếu, seat sai/thiếu mask và các file dùng chung phiếu có thể chung nguyên nhân.

Đã triển khai 7 TODO và 4 nhóm nâng cao, bỏ lời gọi checker thiếu phiếu ngây thơ. Không sửa input. Đã đối chiếu SHA-256 của 93 tệp đầu vào khi rà hồ sơ; không nộp thêm tệp hash.

### Ma trận real: mục tiêu 10 clip mỗi ô

Đếm mọi dòng manifest real, kể cả metadata không có video vật lý; phụ kiện nối theo person_id.

| Phụ kiện | ngay | dem_ir | nang_gat | nang_xien | ham |
| --- | ---: | ---: | ---: | ---: | ---: |
| kinh | 24 | 13 | 14 | 10 | 12 |
| khau_trang | 15 | **7** | **0** | 13 | **8** |
| khong | 65 | 48 | 22 | 25 | 24 |

I-047/I-049/I-048 thiếu lần lượt 3/10/2 clip real, tổng 15 theo mục tiêu ô. Không dùng synth để bù real.

### Kết quả luyện, tách khỏi lô chấm

| CAB-L01 | Precision bắt buộc | Recall bắt buộc | Điểm script |
| --- | ---: | ---: | ---: |
| Starter | 26,7% | 30,8% (8/26) | 0/40 |
| Hoàn thiện | **86,7%** | **100% (26/26)** | **40/40** |

Bản hoàn thiện có 51 cờ, bắt 31 lỗi riêng biệt trên hai phạm vi, 11 cờ trùng và 9 cờ không khớp lỗi. Nâng cao: precision 50%, recall 100% (5/5); không suy ra điểm cộng chính thức từ tỷ lệ này. Kết quả trên đã được chạy lại khi rà bộ hồ sơ nộp. Không có đáp án CAB-B01 nên không công bố recall/điểm script CAB-B01.

## 2. Đã đối chiếu gì và ai thực hiện

Codex hỗ trợ đối chiếu và lập hồ sơ. **Chưa khẳng định người học đã tự mở/xem toàn bộ ảnh hoặc video.** Chủ repo review trước khi push; chưa có sinh viên thứ hai kiểm độc lập.

Để tuân thủ không đưa ảnh mặt/video vào AI:

- DMS: đối chiếu CSV, tọa độ và biểu đồ EAR/MAR; ba ca I-009/I-013/I-024 được chốt thêm bằng OpenCV đọc video local và chỉ trả số đo raster. Không chuyển ảnh mặt/video DMS vào AI. Đây là đối chiếu tự động trên hình vẽ mô phỏng, không giả nhận người học đã tự xem video.
- OMS: xem sơ đồ overlay **đã che vùng đầu** và đối chiếu COCO/pose thô, tập trung thân người, ghế, mask. Overlay đầy đủ lưu local/repo cho người nộp review.
- Hồ sơ: đối chiếu trực tiếp bảng, khóa dòng/cột và phép nối; không cần ảnh cho metadata.

### Chọn và kết luận cờ

Chọn toàn bộ report cuối, gồm **12/12 OMS cao**, mọi DMS và hồ sơ. Đã xuất **48 PNG bằng chứng**: 26 overlay OMS, 2 biểu đồ, 20 frame DMS; có cả bằng chứng ngoài cờ.

| Kết quả | Dòng issue | Ý nghĩa |
| --- | ---: | --- |
| `loi_that` | 70 | Lỗi cấu trúc/mâu thuẫn dữ liệu hoặc thuộc tính, có thể cần sửa khác nguyên nhân máy gợi ý |
| `hop_le` | 6 | 5 cờ ghế trẻ không đồng nghĩa thiếu trẻ; 1 cờ trật tự dọc khi head=up |
| Tổng | 76 | Đối chiếu từng dòng report |

76 dòng kết luận tương ứng **75 cờ khác biệt** theo phần/đối tượng/vị trí/quy tắc, vượt tối thiểu 20. Tất cả **12 OMS cao** có kết luận và hành động. Không còn ca can_xem_them trong issue list.

Tỷ lệ vấn đề trong tập đã kết luận sau loại một dòng L/R trùng khóa: **69/(69+6) = 92,0%**. Đây là tỷ lệ phân loại trong phiên hỗ trợ bằng AI, **không phải precision kiểm tay độc lập của sinh viên hoặc precision có đáp án CAB-B01**; không suy ra recall.

### Cờ đúng nhưng có thể sửa khác chỗ

- **I-069/I-070, ảnh33:** fastened nhưng thiếu diagonal S5, vai Occluded và ngực bị che: ưu tiên chốt belt unknown, không tự vẽ dây qua chỗ che.
- **I-073/I-074, ảnh38:** người nghiêng đầu, hông ở S3 nhưng seat S4. Sửa seat rồi nối mask đúng ghế, không vẽ thêm dây S4.
- **I-056/I-057/I-058, ảnh15:** trẻ đã có nhãn ann107 nhưng ghi S5, child_seat S4. Sửa seat, không thêm person trùng.
- **I-054/I-060/I-072/I-075:** ghế trẻ tương ứng trống hợp lệ, không thêm trẻ theo cờ máy.

### Kết luận ba ca DMS sau đối chiếu video local

Không sinh thêm ảnh hoặc file phụ. OpenCV đọc tuần tự video và trả số đo từ ROI đặt theo trung điểm hai khóe mắt/miệng; ảnh không chuyển vào AI. Chuyển grayscale, lấy pixel<100, chọn thành phần liên thông gần tâm ROI, rộng35–65 px, diện tích>=80 px, không chạm biên ROI; loại khung kính/nét ngoài. ROI mắt71×49 px, miệng85×77 px. So với frame trước/sau, không lấy độ cao landmark làm bằng chứng độc lập cho chính landmark.

| Issue | Quan sát từ raster video | Kết luận và việc cần làm trên bản xử lý |
| --- | --- | --- |
| I-009, cab_1003/154–171 | 18/18 frame: cả hai nét mắt cao16–19 px, tương tự open trước/sau; landmark mắt trái ở frame160 cao chỉ1,6 px, EAR0,0445 | Lỗi điểm mí trái; sửa điểm14–21, giữ eye=open. Không thêm event nhắm mắt |
| I-013, cab_1004/92–109 | 18/18 frame: hai nét mắt cao3–4 px, giống closed ở80/91; open ở20/120 cao18 px, half ở110 cao7 px | Lỗi nhãn: đổi eye=open→closed92–109; giữ điểm và event eyes_closed70–109. Cùng nguyên nhân với I-012 |
| I-024, cab_1008/124–175 | Miệng từ nét3–4 px mở từ120, giữ mở rộng cao28–57/rộng55–56 px suốt52 frame rồi khép về3 px ở180; không phải chỉ một frame há miệng | Ngáp bị ghi closed/talk, thiếu event yawn. Lõi124–175=52 frame đủ ngưỡng; sửa nhãn và thêm event. Rà biên chuyển tiếp120–123/176–179 theo guideline khi tạo bản xử lý; giữ hai event phone |

Giữ nguyên input lab và report do checker sinh; các hành động là yêu cầu rework của lô hiện trạng. Kết luận và số đo chi tiết nằm ngay trong issue list, không tạo thêm báo cáo phụ.

### Mẫu ngoài cờ

1. Loại mọi ảnh có bất kỳ cờ OMS nào khỏi 40 image ID. Chọn 8 ảnh bằng `random.Random(23).sample(sorted(available), 8)`: **1, 4, 13, 14, 22, 24, 32, 40**.
2. Rà overlay thân người đã che đầu, seat/box, mask, Visible và scope; chưa thấy lỗi bổ sung trong phạm vi này: **0/8 ảnh**.
3. Chọn có chủ đích ba frame không thuộc đoạn cờ: **cab_1001/20, cab_1002/300, cab_1008/280**. Đối chiếu nhãn/điểm với quy tắc cấu trúc: **0/3 frame** có mâu thuẫn mới; chưa gọi đây là kiểm thị giác video.
4. Không gộp ảnh/frame thành một ước lượng thống kê vì khác đơn vị và cách chọn. Mẫu không phát hiện lỗi không chứng minh lô không còn lỗi.

Bằng chứng issue: [`issue_list.csv`](../../ket-qua/issue_list.csv) và ảnh đính kèm trong `ket-qua/issue/`. Mẫu ngoài cờ dùng `oms_01.png`, `oms_04.png`, `oms_13.png`, `oms_14.png`, `oms_22.png`, `oms_24.png`, `oms_32.png`, `oms_40.png` và `cab_1001_f20.png`, `cab_1002_f300.png`, `cab_1008_f280.png` trong cùng thư mục.

### Đối chứng cho quy tắc nâng cao

| Nhóm | Bằng chứng lỗi/ca thử | Đối chứng/giới hạn |
| --- | --- | --- |
| Danh tính | I-030 tọa độ không GPS, I-044 biển số, I-053 tên chữ thường | Đã thử GPS tắt và tọa độ ngoài miền hợp lệ: không cờ; regex không bao phủ mọi tên |
| MAR/kịch bản | I-008/I-020 số event lệch kịch bản; I-024 ngáp bị ghi closed/talk và thiếu event, đã chốt theo diễn biến raster video local | Đoạn mouth=closed bình thường không cờ; MAR cao không tự là ngáp; đã thử các biên độ dài |
| OMS nâng cao | I-057/I-058 trẻ sai ghế, I-069 belt thiếu căn cứ, I-073 ghế theo hông, I-071 trẻ thiếu person | I-054/I-060/I-072/I-075 ghế trẻ trống; I-056 trẻ đã có nhãn sai seat, không thêm person |
| Vị trí Bài 3 | I-001 nhảy môi ngoài, I-023 điểm ngoài hộp | I-017 head=up gây thứ tự dọc bất thường hợp lệ; lọc chuyển động thứ cấp từ lỗi L/R/ID/outside |

Không tự nhận +10: Coach quyết định theo chất lượng quy tắc, bằng chứng và đối chứng; log nâng cao luyện precision 50%, recall 100%.

## 3. Rủi ro đã biết

- Raster chỉ hỗ trợ xác nhận hình vẽ mô phỏng của bộ lab. Ngưỡng grayscale/độ cao thành phần nét không phải bộ nhận diện ngáp/nhắm mắt cho video người thật; không dùng các số đo này như quy tắc QC tổng quát trong checker.
- Chưa có kiểm độc lập bởi người thứ hai. Người nộp cần xem lại ảnh/video và chịu trách nhiệm về hồ sơ nộp.
- Checker có thể bỏ lọt box lỏng, thiếu hẳn person hoặc mask đè lên phần tay ngoài cổ tay 10/11.
- EAR thiếu điểm/baseline không kiểm được; baseline riêng từng clip/mắt, không ngưỡng 0,2 chung.
- MAR nâng cao dùng `max(0.5, 4 × median MAR mouth=closed)`, đoạn ≥10 frame; đây là heuristic, không phải ngưỡng guideline bắt buộc. Nói/há miệng có thể báo nhầm.
- Nhảy điểm dùng trung vị dịch chuyển ID giống nhau, bỏ so khi ID trùng, đổi tập điểm, ngoài hộp hoặc đảo L/R; có thể bỏ lọt chuyển động sai đi kèm lỗi cấu trúc.
- Thiếu mask có thể là hệ quả sai seat/belt; không sửa hàng loạt bằng cách vẽ thêm dây.
- Nhận diện danh tính theo mẫu chữ/tọa độ/biển số, không bao phủ mọi kiểu tên.
- Raster dùng hợp polygon, tra pixel bằng floor; sai số sát biên có thể ảnh hưởng. Dùng diện tích pixel thật thay `area` metadata.
- Bảng phiếu lab không chứng thực chữ ký/hiệu lực pháp lý người thật. Việc xử lý là kế hoạch trên dữ liệu mô phỏng.

## 4. Quyết định lô: HOLD

**HOLD — chưa Release CAB-B01 hiện trạng.** Có lỗi cần rework và vấn đề đồng ý/danh tính chặn xuất. Input chuẩn giữ nguyên; các việc sau là kế hoạch cho bản xử lý riêng sau review.

| Ưu tiên | Căn cứ | Điều kiện trước khi gửi khách |
| --- | --- | --- |
| P0 | I-028/I-029/I-034/I-036/I-045: C021 đã rút | Giữ clip/nhãn liên quan khỏi gói xuất, xử lý rút đồng ý và ghi log |
| P0 | I-027/I-043 thiếu phiếu; I-031/I-033/I-038/I-041 tick bởi nhân viên; I-032 sai người; các cờ C026 thiếu tick | Hoàn thiện phiếu tự nguyện đúng người; chưa hợp lệ tiếp tục giữ |
| P0 | I-025/I-030/I-040/I-044/I-053: tên/GPS/biển số | Gỡ/giả danh hóa metadata và cập nhật tham chiếu |
| P1 | I-026, I-050–I-052 | Tách người giữa train/test, đưa synth khỏi test, đánh giá lại sau sửa |
| P1 | I-055/I-059/I-061–I-068/I-070/I-074/I-076 | Chỉnh thuộc tính/mask/pose đúng nguyên nhân, kiểm lại OMS cao |
| P1 | I-002–I-024 | Sửa event/landmark/nhãn theo kết luận, rà biên chuyển tiếp của I-024, chạy lại QC |
| P2 | I-047–I-049 | Thu thêm 15 clip real cho 3 ô thiếu với đồng ý hợp lệ |

Người rà/chốt: **Do Huy Kien**. Đánh giá lại sau khi khép P0, sửa P1, xử lý yêu cầu độ phủ; chạy checker trên bản xử lý, xác nhận OMS cao mới và kiểm mẫu ngoài cờ. Chưa khẳng định đã sửa input.

Hình thức nộp cập nhật: theo hướng dẫn mới của Coach do người học xác nhận, Ô 5 ở `local/tu_cham_2A202603216.csv` được nộp cùng hồ sơ trên fork GitHub vì LMS không có mục tải file. Người học nộp URL fork trên LMS.
