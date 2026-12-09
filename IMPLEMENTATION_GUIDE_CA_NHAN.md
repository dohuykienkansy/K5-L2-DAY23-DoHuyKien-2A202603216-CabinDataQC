# Implementation Guide cá nhân — Cabin Data QC · CAB-B01

> **Đã xác nhận:** đây là **Lab Day23**. Bài sử dụng kiến thức và guideline DMS của Day21, OMS của Day22. Guide này hướng dẫn hoàn thành bài Cabin Data QC trong repo hiện tại.
>
> **Giới hạn phiên triển khai:** chỉ commit local; **không push**. Chủ repo review rồi tự push và tự nộp LMS. Các bước push/LMS bên dưới là phần bàn giao cho chủ repo.
>
> **Hình thức thực hiện:** làm **cá nhân**, theo xác nhận của bạn rằng trên lớp đã cho phép. Bạn tự thực hiện toàn bộ vai trò: lập trình, kiểm tay, lập hồ sơ, quyết định lô và nộp bài. Vẫn giữ đường dẫn nộp có chữ `team` và tên `group_report.md` để đúng cấu trúc yêu cầu; không cần tạo thêm thành viên hoặc giả lập kiểm chéo bởi người khác.
>
> Đây là **hướng dẫn triển khai**. Các ô số liệu, quyết định và kết quả thử phải điền sau khi bạn thực sự chạy code và xác nhận dữ liệu. Việc có guide không đồng nghĩa TODO, issue list và báo cáo đã hoàn thành.

## Mục lục

1. [Mục tiêu, rubric và sản phẩm phải nộp](#1-mục-tiêu-rubric-và-sản-phẩm-phải-nộp)
2. [Tài liệu đã đọc và thứ tự sử dụng](#2-tài-liệu-đã-đọc-và-thứ-tự-sử-dụng)
3. [Tổ chức công việc khi làm cá nhân](#3-tổ-chức-công-việc-khi-làm-cá-nhân)
4. [Setup trên Windows PowerShell](#4-setup-trên-windows-powershell)
5. [Hiểu dữ liệu và kiến trúc checker](#5-hiểu-dữ-liệu-và-kiến-trúc-checker)
6. [Quy ước report và cách grader ghép lỗi](#6-quy-ước-report-và-cách-grader-ghép-lỗi)
7. [Triển khai TODO-1: phiếu đồng ý](#7-triển-khai-todo-1-phiếu-đồng-ý)
8. [Triển khai TODO-2: chia tập và ma trận phủ](#8-triển-khai-todo-2-chia-tập-và-ma-trận-phủ)
9. [Triển khai TODO-3: sự kiện và nhãn frame](#9-triển-khai-todo-3-sự-kiện-và-nhãn-frame)
10. [Triển khai TODO-4: EAR theo từng clip](#10-triển-khai-todo-4-ear-theo-từng-clip)
11. [Triển khai TODO-5: cấu trúc Facial Landmark 50](#11-triển-khai-todo-5-cấu-trúc-facial-landmark-50)
12. [Triển khai TODO-6: mặt nạ dây an toàn](#12-triển-khai-todo-6-mặt-nạ-dây-an-toàn)
13. [Triển khai TODO-7: Human Pose 17 điểm](#13-triển-khai-todo-7-human-pose-17-điểm)
14. [Lặp kiểm thử trên lô luyện](#14-lặp-kiểm-thử-trên-lô-luyện)
15. [Chạy CAB-B01 và xác nhận issue](#15-chạy-cab-b01-và-xác-nhận-issue)
16. [Lập Ô 4 và quyết định lô](#16-lập-ô-4-và-quyết-định-lô)
17. [Quy tắc nhờ AI: prompt và 10 ca thử](#17-quy-tắc-nhờ-ai-prompt-và-10-ca-thử)
18. [Báo cáo cá nhân và Ô 5](#18-báo-cáo-cá-nhân-và-ô-5)
19. [Phần nâng cao lấy điểm cộng](#19-phần-nâng-cao-lấy-điểm-cộng)
20. [Tái tạo, kiểm tra và nộp bài](#20-tái-tạo-kiểm-tra-và-nộp-bài)
21. [Lỗi thường gặp và cách xử lý](#21-lỗi-thường-gặp-và-cách-xử-lý)
22. [Checklist hoàn tất cá nhân](#22-checklist-hoàn-tất-cá-nhân)

## 1. Mục tiêu, rubric và sản phẩm phải nộp

### 1.1. Bài này yêu cầu làm gì?

Quy trình cần chứng minh là:

1. Máy quét toàn bộ dữ liệu có cấu trúc của lô.
2. Máy phát hiện các trường hợp nghi vấn bằng quy tắc đúng guideline.
3. Bạn mở ảnh/video hoặc đối chiếu bảng hồ sơ để xác nhận cờ.
4. Bạn ghi lỗi thật, trường hợp hợp lệ, bằng chứng và việc phải xử lý.
5. Bạn lập Ô 4 và quyết định **Release / Hold / Rework** có căn cứ.
6. Bạn nộp code, report tái tạo được, issue list và hồ sơ cá nhân.

**Cờ không tự động là lỗi.** Ví dụ, EAR thấp có thể do mắt nhắm thật hoặc do landmark sai; hai person cùng ghế có thể là người lớn bế trẻ. Bạn phải phân biệt sau khi xem bằng chứng.

Không sửa dữ liệu đầu vào để làm đẹp điểm. Coach chạy code của bạn trên **CAB-B01 chuẩn**, vì vậy kết quả phải đến từ quy tắc tổng quát trong script.

### 1.2. Phân bổ điểm và thứ tự ưu tiên

| Hạng mục | Điểm | Cần chứng minh |
| --- | ---: | --- |
| Script bắt buộc | 40 | Hoàn thành TODO-1 đến TODO-7; report đúng loại lỗi, đối tượng và vị trí |
| Issue list | 25 | Ít nhất 20 cờ đã xác nhận; gồm **tất cả cờ OMS mức `cao`** của phiên bản script cuối |
| Ô 4 và quyết định lô | 20 | Số liệu đúng report, có cách chọn mẫu, kiểm ngoài cờ, giới hạn và quyết định dẫn issue |
| Quy tắc nhờ AI | 10 | Prompt đủ 4 phần, 5 ca sai + 5 ca đúng, có kết quả chạy thực tế |
| Ô 5 tự chấm | 5 | Nộp riêng qua LMS; có bằng chứng và việc cụ thể trước Day24 |
| Nâng cao | +10 | Tối đa 2,5 điểm cho mỗi nhóm quy tắc nâng cao |

Ngưỡng điểm script bắt buộc:

| Chỉ số | Ngưỡng | Điểm |
| --- | --- | ---: |
| Recall | ≥85% | 25 |
| Recall | ≥70% và <85% | 18 |
| Recall | ≥50% và <70% | 10 |
| Precision | ≥75% | 15 |
| Precision | ≥60% và <75% | 10 |
| Precision | ≥40% và <60% | 5 |

Dưới mức thấp nhất được 0 cho chỉ số tương ứng. Grader dùng giá trị **trước làm tròn**.

Mục tiêu luyện trong README là **recall ≥80%, precision ≥70% ở phần bắt buộc**. Để hướng tới 40/40, cố gắng đạt recall ≥85%, precision ≥75% trên lô luyện; kết quả luyện không đảm bảo cùng điểm ở CAB-B01.

Ưu tiên hoàn tất 100 điểm chính trước khi làm phần cộng. Các hạng mục hồ sơ chiếm tổng cộng 60 điểm, cần dành thời gian thực hiện song song với code.

### 1.3. Bộ sản phẩm cuối cùng cho một người

| Đường dẫn | Nội dung cần có khi nộp |
| --- | --- |
| `TEAM.md` | Thông tin một người; ghi làm cá nhân; bạn phụ trách toàn bộ vai trò |
| `src/kiem_cabin.py` | Checker hoàn chỉnh, thay các `pass` ở TODO bắt buộc bằng logic thực tế |
| `src/cabin_chuan.py` | Module quy ước đi kèm; không tùy tiện đổi chuẩn của bài |
| `src/<module_bo_sung>.py` | Nếu tách helper, phải đưa module cần thiết vào repo |
| `requirements.txt` | Bao gồm dependency nếu bạn thêm thư viện mới |
| `ket-qua/report_CAB-B01.csv` | Sinh từ đúng phiên bản code cuối cùng |
| `ket-qua/issue_list.csv` | ≥20 cờ xác nhận, đủ mọi cờ OMS mức cao |
| `ket-qua/issue/` | Bằng chứng ảnh nếu sử dụng; không cần tạo ảnh cho cờ hồ sơ chỉ có metadata |
| `ket-qua/prompt_ai.md` | Prompt đã dùng, ca thử, kết quả và phần tự kiểm/sửa |
| `report/team/group_report.md` | Ô 4 do bạn lập, kể cả làm cá nhân |
| `report/team/2A202603216_DoHuyKien.md` | Báo cáo cá nhân; tên file minh họa theo tên repo, kiểm lại MSSV trước khi dùng |
| `local/tu_cham_2A202603216.csv` | Ô 5, chỉ lưu local và tải riêng lên LMS; **không commit** |

`TEAM.md` và báo cáo cá nhân không thay thế cho Ô 4; báo cáo cá nhân cũng không thay thế Ô 5 nộp riêng.

## 2. Tài liệu đã đọc và thứ tự sử dụng

Guide được đối chiếu với **toàn bộ 10 file Markdown có sẵn** trong thư mục tại thời điểm lập:

| File | Vai trò khi thực hiện |
| --- | --- |
| [README.md](README.md) | Bối cảnh, setup, khác biệt Day22/Day23, yêu cầu TODO và các bẫy chính |
| [RULES.md](RULES.md) | Quy định dữ liệu, AI, xác nhận cờ và nộp bài |
| [SUBMISSION.md](SUBMISSION.md) | Tên fork, cấu trúc hồ sơ, cách nộp và hạn |
| [RUBRIC.md](RUBRIC.md) | Điểm, precision/recall, cách tính cờ trùng và phần nâng cao |
| [CHECKPOINTS.md](CHECKPOINTS.md) | Các mốc thực hành và kiểm trước nộp |
| [TEAM.md](TEAM.md) | Mẫu ghi người thực hiện và trách nhiệm |
| [docs/ma-quy-tac.md](docs/ma-quy-tac.md) | Mã `quy_tac`, cách ghi `phan`, `doi_tuong`, `vi_tri` |
| [mau/prompt_ai.md](mau/prompt_ai.md) | Prompt 4 phần, 5 ca sai và 5 ca đúng |
| [mau/bao_cao_ca_nhan.md](mau/bao_cao_ca_nhan.md) | Mẫu báo cáo cá nhân |
| [report/team/group_report.md](report/team/group_report.md) | Mẫu Ô 4 |

Ngoài Markdown, cần dùng trực tiếp:

- `src/cabin_chuan.py`: hằng số, tên nhãn, EAR/MAR và hàm `runs`.
- `src/kiem_cabin.py`: schema nội bộ `L`, checker sẵn có, docstring của 7 TODO.
- `src/cham_report.py`: cách khớp report, loại lỗi và tính điểm.
- `src/xem.py`: cách xuất ảnh xác nhận và biểu đồ.
- `mau/issue_list.csv`, `mau/tu_cham.csv`: **giữ nguyên header** mẫu.
- `requirements.txt`, `.gitignore`, `tests/test_qc.py`: dependency, dữ liệu không đưa lên Git và kiểm tra hồi quy có sẵn.

Các guideline Day21/Day22 đầy đủ không nằm thành file riêng trong repo này. Khi ghi số điều khoản hoặc phiên bản, dùng tài liệu lớp bạn có; nếu chỉ có thông tin trong repo, trích đúng tên bài và quy tắc từ repo, không tự đặt số điều khoản. Nếu Coach cập nhật đề hoặc hạn trên LMS thì áp dụng cập nhật đó.

## 3. Tổ chức công việc khi làm cá nhân

### 3.1. Điền `TEAM.md`

Giữ cấu trúc mẫu, thay các ô trống bằng thông tin thật:

- Tên: `DoHuyKien — cá nhân` hoặc tên cá nhân phù hợp.
- Level/lớp: kiểm lại với lớp; tên repo hiện tại có `L2`.
- URL fork public: dùng URL thực tế của repo đang nộp.
- Ghi: `Thực hiện cá nhân theo xác nhận trên lớp; tự thực hiện và tự kiểm lại ở lượt riêng.`

Trong bảng thành viên chỉ có **một dòng**. Cột người kiểm chéo có thể ghi `Tự kiểm lại ở lượt 2 (cá nhân)` để mô tả trung thực. Đây không phải kiểm chéo độc lập bởi người thứ hai.

Trong bảng trách nhiệm, bạn nhận cả bốn việc: setup/tích hợp, kiểm DMS/OMS/hồ sơ, tổng hợp Ô 4, soát hồ sơ nộp. Sau khi hoàn thành, thêm đường dẫn code, issue và báo cáo vào cột bằng chứng.

### 3.2. Chia thành hai lượt kiểm của cùng một người

1. **Lượt triển khai:** đọc guideline, viết code, chạy lô luyện và ghi kết quả.
2. **Lượt xác nhận:** mở lại dữ liệu theo cờ, ghi nhận điều quan sát được rồi kết luận. Với ca khó, kiểm lại sau một khoảng nghỉ và xem thêm frame lân cận.

Ghi rõ giới hạn trong Ô 4: chưa có người kiểm độc lập, vì vậy các ca mơ hồ phải để lại hành động rà soát và có thể là lý do giữ lô.

### 3.3. Thứ tự làm đề xuất

| Chặng | Công việc | Điều kiện chuyển chặng |
| --- | --- | --- |
| A | Setup, baseline, đọc quy ước | Chạy được checker, grader và 3 lệnh xem mẫu |
| B | TODO-3 và TODO-4 | Có đối chiếu frame/sự kiện và EAR theo clip; đúng trọng tâm thực hành trên lớp |
| C | TODO-1 và TODO-2 | Phiếu, synthetic, leakage, ma trận phủ hoạt động |
| D | TODO-5, TODO-6, TODO-7 | Đủ 7 TODO; các ca hợp lệ quan trọng không bị cờ nhầm |
| E | Lặp lô luyện, sửa FP/FN | Đạt mục tiêu bắt buộc, kiểm tra hồi quy ổn |
| F | CAB-B01, issue, Ô 4 | ≥20 xác nhận, đầy đủ OMS cao, quyết định có bằng chứng |
| G | Prompt AI, báo cáo cá nhân, Ô 5 | Đủ hồ sơ và kết quả thử thực tế |
| H | Tái tạo, soát Git, push, LMS | Report khớp code, fork public truy cập được, nộp riêng Ô 5 |

Đây là thứ tự đề xuất khi tự làm, không phải hạn thời gian chính thức. Checkpoint 60 phút trên lớp chỉ là mốc khởi đầu, không phải toàn bộ khối lượng lab.

## 4. Setup trên Windows PowerShell

### 4.1. Xác nhận đúng thư mục và remote

Mở terminal tại thư mục chứa README và `src/`, không chạy từ bên trong `src/`.

```powershell
Set-Location 'D:\VinUni\Day23\K5-L2-DAY23-DoHuyKien-2A202603216-CabinDataQC'
Get-Location
git status --short
git remote -v
python --version
```

Remote hiện được cấu hình trong bản repo đã đọc:

```text
https://github.com/dohuykienkansy/K5-L2-DAY23-DoHuyKien-2A202603216-CabinDataQC.git
```

Repo đã có remote thì không cần fork/clone lại chỉ để làm theo một bước setup. Trước khi nộp, kiểm tra trên GitHub repo này đúng fork bạn sử dụng và đang **public**. Cấu hình remote không tự chứng minh chế độ public.

Nếu bắt đầu từ máy khác, clone URL HTTPS của fork rồi vào thư mục repo. Tên theo đề là `K5-<Level>-DAY23-<TenNhom>-CabinDataQC`; với cá nhân, phần tên dùng tên bạn theo cách lớp chấp nhận. Không đổi `DAY23` thành `DAY22` vì nhầm tên buổi.

### 4.2. Tạo môi trường Python riêng

Yêu cầu Python ≥3.10. Các lệnh dưới dùng trực tiếp interpreter của venv để không phụ thuộc quyền chạy `Activate.ps1`.

```powershell
python -m venv .venv
$py = Join-Path $PWD '.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
& $py -m pip install opencv-python
& $py -c "import numpy, PIL, matplotlib, cv2; print('Dependencies OK')"
```

`opencv-python` là lựa chọn để `xem.py` đọc video. Nếu máy đã có FFmpeg trong PATH, có thể dùng FFmpeg thay thế. `requirements.txt` gốc chỉ liệt kê `numpy`, `Pillow`, `matplotlib`.

Mỗi khi mở terminal mới, đặt lại `$py` sau khi vào repo. Không cần chạy lại `python -m venv` mỗi buổi.

### 4.3. Chuẩn bị thư mục và bản sao mẫu

```powershell
New-Item -ItemType Directory -Force ket-qua, local, tam | Out-Null
```

Chỉ sao chép các mẫu sau **một lần**, trước khi điền; chạy lại `Copy-Item` có thể ghi đè nội dung đã làm:

```powershell
Copy-Item mau/issue_list.csv ket-qua/issue_list.csv
Copy-Item mau/prompt_ai.md ket-qua/prompt_ai.md
Copy-Item mau/bao_cao_ca_nhan.md report/team/2A202603216_DoHuyKien.md
Copy-Item mau/tu_cham.csv local/tu_cham_2A202603216.csv
```

Xóa **hai dòng ví dụ** trong bản sao `ket-qua/issue_list.csv`, giữ header. Các ID 9000 và `clip_vi_du.mp4` chỉ là minh họa, không được tính là issue thực tế.

Chỉ tạo thư mục ảnh khi thực sự đính kèm ảnh:

```powershell
New-Item -ItemType Directory -Force ket-qua/issue | Out-Null
```

`.gitignore` đã bỏ qua `.venv/`, `tam/`, `local/`, `r_luyen.csv`, `xem_*.png` ở gốc và `tu_cham_*.csv`. Ảnh bằng chứng cần nộp phải được lưu vào đường dẫn như `ket-qua/issue/I-001.png`.

### 4.4. Chạy baseline trước khi sửa code

```powershell
& $py src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
& $py src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
& $py src/xem.py ear luyen/CAB-L01 cab_9002
& $py src/xem.py dms luyen/CAB-L01 cab_9002 85
& $py src/xem.py oms luyen/CAB-L01 9
```

Ba lệnh xem xuất PNG trong `tam/xem/`; thư mục được tạo tự động. Mở PNG bằng trình xem ảnh; lệnh không nhất thiết tự bật cửa sổ.

Khi lập guide, bản starter thực tế chạy được và cho:

| Kết quả baseline lô luyện | Giá trị |
| --- | ---: |
| Tổng cờ | 30 |
| Trúng riêng biệt bắt buộc | 8/26 lỗi |
| Cờ nhầm | 22 |
| Precision bắt buộc | 26,7% |
| Recall bắt buộc | 30,8% |
| Điểm script bắt buộc | 0/40 |

Đây là mốc so sánh của starter, không phải kết quả sau triển khai. Lưu log baseline vào `tam/` nếu cần.

## 5. Hiểu dữ liệu và kiến trúc checker

### 5.1. Quy mô dữ liệu thực tế của bản repo đã đọc

| Thành phần | CAB-L01 luyện | CAB-B01 chấm |
| --- | ---: | ---: |
| Dòng manifest | 141 | 354 |
| Manifest `real` | 120 | 300 |
| Manifest `synth` | 21 | 54 |
| Clip có nhãn DMS trong `frames.csv` | 4 | 8 |
| Dòng nhãn frame DMS | 1.440 | 2.880 |
| Dòng sự kiện | 6 | 11 |
| Dòng landmark Bài 3 | 72.000 | 143.695 |
| Ảnh OMS trong COCO | 16 | 40 |
| Tổng annotation OMS, gồm cả mask | 87 | 264 |
| Annotation person | 32 | 97 |
| Dòng pose | 544 | 1.632 |

Manifest chứa nhiều dòng **chỉ có metadata**. Không phải 354 dòng manifest tương đương 354 video có thể mở. Khi lập Ô 4, phân biệt số dòng hồ sơ, số clip DMS thực có nhãn và số ảnh OMS.

Các số trên là kiểm kê input hiện có, không phải số lỗi hay số cờ. Khi làm bài trên bản dữ liệu khác, tính lại từ dữ liệu của bản đó.

### 5.2. Các phép nối cần dùng

| Dữ liệu | Khóa nối / cách dùng |
| --- | --- |
| `manifest.csv` → `phieu_dong_y.csv` | `consent_id`; đối chiếu thêm `person_id` |
| `manifest.csv` → `nguoi_tham_gia.csv` | `person_id`, lấy `phu_kien` cho ma trận |
| `manifest.csv` → `chia_tap.csv` | `file`, lấy `split` |
| `manifest.csv` → `kich_ban.csv` | `scenario`, lấy sự kiện kỳ vọng nếu làm nâng cao |
| `frames.csv` → `events.csv` | `clip`, xét frame thuộc đoạn `start..end` |
| `frames.csv` → `face_points.csv` | `(clip, frame)`; landmark còn có `group`, `skeleton`, `point_id` |
| COCO annotation → tên lớp | `category_id` → bảng `categories`; không cố định số ID lớp |
| COCO annotation → ảnh | `image_id` → bảng `images`, lấy tên file và kích thước |
| Person COCO → pose | `annotation.id` = `pose_points.person_ann_id` |
| Person → dây | Cùng `image_id`, cùng `attributes.seat`; dây có `part` |
| Ghế → vị trí ảnh | `oms/so_do_ghe.json`, không dùng sơ đồ ghi nhớ từ lab trước |

**Bẫy về giá trị source:** CSV thực tế dùng `real` và **`synth`**. Tài liệu gọi chung là synthetic. Nếu viết `r['source'] == 'synthetic'` để phát hiện synthetic thì sẽ bỏ sót dữ liệu của bộ này. Với TODO-1, cách rõ nhất là chỉ kiểm phiếu khi `source == 'real'`.

CSV dùng chuỗi `'0'`, `'1'` cho nhiều cờ. Không dùng `bool('0')`, vì Python trả `True`. Trong COCO, thuộc tính boolean như `can_review` lại là boolean JSON thật.

### 5.3. Dữ liệu nội bộ `L` từ `nap_lo()`

| Khóa | Cấu trúc đã có |
| --- | --- |
| `L['manifest']` | List dòng manifest |
| `L['nguoi']` | Dict `person_id -> dòng người` |
| `L['phieu']` | Dict `consent_id -> dòng phiếu` |
| `L['chia_tap']` | Dict `file -> split` |
| `L['kich_ban']` | Dict `scenario -> dòng kịch bản` |
| `L['muc_tieu']` | JSON gồm `hang`, `cot`, `muc_tieu_moi_o` |
| `L['frames']` | Dict `clip -> list frame đã sắp theo số frame` |
| `L['events']` | Dict `clip -> list sự kiện` |
| `L['diem']` | Dict `(clip, frame) -> list landmark`, vẫn giữ dòng trùng |
| `L['coco']`, `L['ten_lop']` | COCO gốc và dict tên lớp |
| `L['anh']` | Dict `image_id -> list annotation` |
| `L['pose']` | Dict `person_ann_id -> dict point -> dòng pose` |
| `L['vung_ghe']` | Dict ghế → `[x1, y1, x2, y2]` |

Loader pose đã chuyển thành dict theo point nên không phù hợp để phát hiện dòng pose trùng; TODO-7 không yêu cầu kiểm trùng point pose. Ngược lại, TODO-5 phải kiểm list landmark trước khi chuyển thành dict, nếu không sẽ mất bằng chứng ID trùng.

### 5.4. Quy ước hình học cần nhớ

- DMS: **30 fps**, frame bắt đầu từ 0, khoảng `start-end` tính cả hai đầu.
- COCO `bbox`: `[x, y, width, height]`, không phải `[x1,y1,x2,y2]`.
- Hộp mặt trong `frames.csv`: `face_x1, face_y1, face_x2, face_y2`.
- Vùng ghế JSON: `[x1,y1,x2,y2]`.
- COCO `segmentation` ở bộ này là list polygon; mỗi polygon là dãy `[x0,y0,x1,y1,...]`.
- Visible để đếm/kiểm tọa độ: có đủ `x,y`, `occluded='0'`, `outside='0'`.
- Occluded có thể còn tọa độ nhưng không phải Visible. Outside không đưa vào phép so vị trí.
- Trái/phải luôn theo **ảnh**, không theo giải phẫu người.

## 6. Quy ước report và cách grader ghép lỗi

### 6.1. Dùng đúng `flag()`

Mỗi dòng report có đúng bảy cột:

```csv
phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet
```

Gọi helper có sẵn:

```python
flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)
```

`muc` dùng `cao`, `tb`, `thap`. Giữ quy ước mức của checker sẵn có; với checker mới, chọn mức theo rủi ro và ghi nhất quán. Repo không công bố một bảng mức bắt buộc cho mọi TODO. Không hạ mức cờ chỉ để giảm số OMS phải xác nhận.

### 6.2. Đối tượng và vị trí đúng định dạng

| Phần | `doi_tuong` | `vi_tri` |
| --- | --- | --- |
| Phiếu / manifest | Tên `file` trong manifest | `consent_id`, `file`, `ghi_chu`... |
| Rò rỉ người | `person_id` | `split` |
| Ma trận | `ma_tran` | Ví dụ `kinh|ham` |
| DMS | Mã clip, ví dụ `cab_1003`, không thêm `.mp4` | Frame `160` hoặc đoạn `150-170` |
| DMS cấp clip | Mã clip | Chuỗi rỗng, chỉ dùng nếu quy tắc thật sự cấp clip |
| OMS | `image_id`, không phải tên ảnh | `ann=12` hoặc `ann=12;15` |

Các ID trên minh họa **cú pháp**, không khẳng định đó là lỗi của CAB-B01.

Nếu cờ hồ sơ liên quan nhiều cột, có thể dùng `file+ghi_chu` như starter. Đặt đúng tên cột liên quan; mô tả dài để ở `chi_tiet`.

### 6.3. Một số điều grader thực sự kiểm

1. Cờ phải đúng `phan`, đúng mã `quy_tac`, đúng đối tượng và vị trí phù hợp.
2. DMS có dung sai tối đa 3 frame theo cách khớp của grader. Vẫn báo đoạn phát hiện thực tế; không kéo cờ thành cả clip để cố khớp nhiều lỗi.
3. Cờ DMS cấp clip không được ghép với đáp án có đoạn frame.
4. OMS nhiều annotation ghi `ann=12;15`, không ghi `ann=12;ann=15`. Cần ít nhất một annotation ID khớp.
5. Một cờ và một lỗi chỉ ghép một lần. Cờ trùng với lỗi đã ghép không giúp tăng recall và được thống kê riêng.
6. Mã lạ không tự được tính điểm dù mô tả đúng hiện tượng.
7. Không chép tên `loai` từ đáp án sang `quy_tac` nếu tên đó không phải mã report trong `docs/ma-quy-tac.md`.
8. Chỉ dùng đáp án **CAB-L01** để luyện. CAB-B01 không có đáp án công khai trong repo.

`chi_tiet` nên có số đo hoặc lý do kiểm: số tick thiếu, số frame phù hợp, median EAR/ngưỡng, point ID, tỷ lệ overlap... Điều này giúp xác nhận cờ và viết báo cáo.

### 6.4. Helper nên bổ sung

Nếu thấy code lặp, có thể thêm helper cho:

- Kiểm `x,y` có đủ và đổi được sang số; kiểm Visible.
- Tính giao hai đoạn **inclusive**: `max(0, min(b,d) - max(a,c) + 1)`.
- Gộp frame với `gop_frame()` có sẵn, theo từng clip và từng loại lỗi.
- Raster hóa toàn bộ polygon của annotation thành một mask boolean.
- Lấy person, seatbelt và pose trong cùng một ảnh.

Hàm `runs()` trả **chỉ số trong list boolean**, không tự trả số frame gốc. Phải ánh xạ về `int(row['frame'])`; nếu frame không liên tục thì cắt đoạn tại chỗ đứt số frame.

Nếu gọi checker nhiều lần trong cùng tiến trình để test, `FLAGS` là biến toàn cục: cần `FLAGS.clear()` trước mỗi lượt. Chạy CLI mỗi lần là một tiến trình mới nên không bị tích lũy giữa các lần chạy.

## 7. Triển khai TODO-1: phiếu đồng ý

Hàm: `todo1_hoso_phieu(L)`.

### 7.1. Quy tắc và mã cờ

| Điều kiện | Mã |
| --- | --- |
| File `real` không có `consent_id` | `thieu_phieu` |
| Có mã nhưng không tìm thấy phiếu | `phieu_khong_ton_tai` |
| Phiếu thuộc `person_id` khác | `phieu_sai_nguoi` |
| Phiếu bị rút / thiếu tick / tick không tự nguyện | `phieu_khong_hop_le` |
| File `synth` không có phiếu | **Không cờ thiếu phiếu** |

Phiếu hợp lệ phải có:

- Sáu cột đều bằng `'1'`: `muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi`.
- `nguoi_tick == 'nguoi_tham_gia'`.
- `trang_thai != 'da_rut'` theo quy tắc của TODO.
- Phiếu đúng người của dòng manifest.

### 7.2. Các bước viết

1. Duyệt từng dòng `L['manifest']`.
2. Bỏ qua dòng không phải `real` đối với kiểm phiếu.
3. Nếu trống mã: báo thiếu phiếu, chuyển dòng tiếp theo.
4. Nếu mã không có trong `L['phieu']`: báo không tồn tại, chuyển dòng tiếp.
5. Đối chiếu người và tính hợp lệ của phiếu; ghi rõ điều kiện vi phạm.
6. Báo theo **tên file manifest**, vị trí `consent_id`, đúng gợi ý của TODO.
7. Trong `main()`, **bỏ `hoso_thieu_phieu_co_ban` khỏi danh sách gọi** sau khi TODO-1 hoạt động. Nếu giữ cả hai, checker cũ vẫn báo nhầm synthetic.

Đề không bắt buộc cờ nhiều nguyên nhân trên cùng phiếu theo một kiểu duy nhất. Chọn cách báo có thể giải thích: tách sai người khỏi tính hợp lệ nếu cả hai xảy ra; gom các lý do tick/trạng thái trong một `phieu_khong_hop_le` cho cùng file để tránh lặp không cần thiết.

### 7.3. Ca thử tối thiểu

- `real`, trống phiếu → một `thieu_phieu`.
- `synth`, trống phiếu → không cờ.
- `real`, mã không tồn tại → `phieu_khong_ton_tai`.
- `real`, đúng mã nhưng sai người → `phieu_sai_nguoi`.
- Lần lượt kiểm rút phiếu, một ô tick bằng `'0'`, người tick khác quy định → `phieu_khong_hop_le`.
- `real`, đúng người, sáu tick đủ, chưa rút → không cờ.

**Hoàn tất khi:** synthetic không còn bị thiếu phiếu bởi checker cũ và mọi nhánh trên chạy được mà không lỗi lookup.

## 8. Triển khai TODO-2: chia tập và ma trận phủ

Hàm: `todo2_hoso_chia_tap_ma_tran(L)`.

### 8.1. Synthetic không được nằm ở test

1. Duyệt manifest, lấy `split` bằng tên file từ `L['chia_tap']`.
2. Với dòng `source='synth'` và `split='test'`, báo `synth_trong_test`.
3. Đối tượng là tên file; vị trí là `split`.

Không đánh đồng synthetic ở train với lỗi. Nếu thiếu khóa chia tập, tránh crash và ghi giới hạn hoặc kiểm tra riêng; không tự gán split giả để chạy tiếp.

### 8.2. Một người có dữ liệu ở cả train và test

1. Lập `person_id -> tập hợp split` từ manifest và bảng chia tập.
2. Nếu tập đó chứa cả `train` và `test`, báo `ro_ri_nguoi`.
3. Đối tượng là **person_id**, vị trí `split`; trong chi tiết liệt kê ví dụ file ở hai tập.
4. Một người có nhiều file cùng train là hợp lệ. Không báo một cờ cho mọi cặp file của cùng người.

### 8.3. Ma trận phủ phụ kiện × ánh sáng

1. Lấy hàng/cột từ `L['muc_tieu']['hang']`, `['cot']`.
2. Tạo đủ mọi ô, bao gồm ô có số đếm 0.
3. Chỉ đếm dòng manifest `real` theo quy ước của bộ lab; không chỉ đếm video DMS có file vật lý.
4. Lấy phụ kiện từ `L['nguoi'][person_id]['phu_kien']`, lấy ánh sáng từ manifest.
5. Nếu số đếm nhỏ hơn `muc_tieu_moi_o`, báo `o_thieu` với đối tượng `ma_tran` và vị trí `<phu_kien>|<light>`.
6. Chi tiết ghi `đếm được N / mục tiêu M`.

Bản CAB-B01 hiện có 3 hàng × 5 cột, mục tiêu 10 mỗi ô. Vẫn đọc từ JSON khi chạy; không hard-code 10 hoặc chỉ viết riêng ô `kinh|ham`.

### 8.4. Ca thử tối thiểu

- Synth ở test có cờ; synth ở train không cờ.
- Người có train+test có một cờ leakage; nhiều file chỉ train không cờ.
- Ô đếm 9 với mục tiêu 10 có cờ; ô 10 không cờ.
- Ô không có dữ liệu vẫn được phát hiện thiếu.
- Thêm synth vào một ô không làm tăng số clip thật.

## 9. Triển khai TODO-3: sự kiện và nhãn frame

Hàm: `todo3_dms_su_kien_vs_frame(L)`.

Giữ `dms_bang_su_kien()` để kiểm sự kiện đảo đầu/cuối và quá ngắn. TODO-3 bổ sung bốn nhóm kiểm sau.

### 9.1. Chuẩn bị chỉ mục và ngưỡng

| Sự kiện | Nhãn frame tương ứng | Độ dài tối thiểu |
| --- | --- | ---: |
| `eyes_closed` | `eye == 'closed'` | 16 frame |
| `yawn` | `mouth == 'yawn'` | 30 frame |
| `phone` | `gaze == 'phone'` | 30 frame |

Ngưỡng lấy từ `SO_FRAME_TOI_THIEU`. Nhắm mắt phải **>0,5 giây** nên 15 frame không đạt, 16 mới đạt. Ngáp và điện thoại **≥1 giây** nên 30 frame đạt.

Với sự kiện `end < start`, để checker cơ bản báo lỗi và bỏ qua các phép tính cần đoạn hợp lệ trong TODO-3. Không âm thầm sửa dòng sự kiện rồi coi như dữ liệu hợp lệ.

### 9.2. Chiều events → frame

1. Lấy các frame thuộc clip và đoạn `[start,end]`.
2. Với `eyes_closed`: có frame `eye='open'` trong đoạn thì báo `su_kien_vs_frame`.
3. Với `yawn`: nếu số frame `mouth='yawn'` **ít hơn một nửa** độ dài đoạn thì báo `su_kien_vs_frame`.
4. Với `phone`: tương tự, đếm `gaze='phone'`.
5. Báo đoạn của sự kiện hoặc đoạn vi phạm cụ thể có căn cứ; ghi số frame phù hợp/tổng frame trong chi tiết.

Đúng một nửa đạt yêu cầu. Dùng độ dài inclusive `end-start+1`. Nếu có frame thiếu trong dữ liệu, không mặc định frame thiếu là một nhãn hợp lệ; tránh chia cho 0 và nêu tình trạng thiếu dữ liệu nếu gặp.

### 9.3. Chiều frame → events

1. Với từng loại sự kiện, tạo dãy điều kiện boolean theo frame đã sắp.
2. Lấy các đoạn liên tục thỏa nhãn bằng `runs()` hoặc helper tương đương.
3. Chỉ xét đoạn đạt độ dài tối thiểu tương ứng.
4. Với từng đoạn, tìm sự kiện **cùng loại, cùng clip** giao ít nhất một nửa số frame của đoạn đó.
5. Nếu không có sự kiện nào thỏa, báo `frame_thieu_su_kien` tại đoạn nhãn frame.

Một sự kiện `phone` không dùng để che phủ một đoạn `eyes_closed`. Không nối qua frame bị thiếu hoặc nhãn khác loại.

### 9.4. Nhãn ngoài tập giá trị

Duyệt các cột có trong `GIA_TRI`: `eye`, `mouth`, `head`, `gaze`. Giá trị rỗng hoặc không thuộc danh sách cho cột đó phải được kiểm và báo `gia_tri_khong_hop_le`.

Gộp frame liền nhau theo **clip, cột và nguyên nhân**; không gom lỗi eye của một đoạn với lỗi gaze ở đoạn xa thành một cờ khó xác nhận. Ghi cột và giá trị sai ở chi tiết.

### 9.5. Sự kiện cùng loại chồng nhau

1. Nhóm sự kiện theo `(clip,event)` và sắp theo start.
2. So các đoạn giao nhau, báo `chong_lan`.
3. Hai đoạn `[10,20]` và `[20,30]` giao một frame; `[10,20]` và `[21,30]` không giao.
4. Chỉ kiểm **cùng loại**; một người có thể đồng thời ngáp và nhìn điện thoại.
5. Nếu dùng vòng quét, theo dõi end lớn nhất của nhóm đang giao; chỉ so với sự kiện ngay trước có thể bỏ lọt đoạn lồng nhau.

### 9.6. Ca thử tối thiểu

- `eyes_closed` 16 frame nhưng có một `open` → lệch nhãn.
- `yawn` có 14/30 frame đúng → lệch; 15/30 → không lệch theo điều kiện một nửa.
- Closed 15 frame không sinh thiếu sự kiện; closed 16 frame không có event thì có.
- Một đoạn đủ dài được event cùng loại phủ 50% → không thiếu event.
- Nhãn sai giá trị được phát hiện; nhãn hợp lệ không bị cờ.
- Cùng loại chồng, khác loại chồng, cùng loại sát nhau không giao: kết quả phải phân biệt đúng.

## 10. Triển khai TODO-4: EAR theo từng clip

Hàm: `todo4_dms_ear(L)`.

### 10.1. Quy tắc bắt buộc

- Mắt trái ảnh: corner 14/18, cặp đứng 15/21 và 17/19.
- Mắt phải ảnh: corner 22/26, cặp đứng 23/29 và 25/27.
- Dùng `ear_mat()` trong `cabin_chuan.py`.
- Với **từng clip và từng mắt**, mức mở = trung vị EAR hợp lệ ở các frame `eye='open'` của chính clip.
- Ngưỡng = `0.45 × mức mở`.
- Báo `ear_vs_nhan` cho đoạn **ít nhất 5 frame liên tiếp** vẫn mang nhãn `open` nhưng EAR thấp hơn ngưỡng.

### 10.2. Các bước viết

1. Duyệt các frame trong mỗi clip, lấy landmark bằng `diem_dung_duoc()` hoặc helper có kiểm tọa độ tương đương.
2. Tính riêng EAR hai mắt, cho phép `None` nếu không đủ điểm hoặc khoảng ngang bằng 0.
3. Lọc các EAR hợp lệ tại frame nhãn open rồi lấy median riêng từng mắt.
4. Nếu không có mẫu baseline dùng được cho một mắt, không đặt một median/ngưỡng giả; bỏ phép kiểm mắt đó và ghi giới hạn.
5. Đánh dấu frame vừa open vừa EAR thấp; frame thiếu phép đo phải ngắt đoạn.
6. Gộp frame thực liên tiếp, giữ đoạn dài ≥5, phát cờ.
7. Chi tiết ghi mắt nào, median và ngưỡng để người kiểm đọc được.

Nếu hai mắt cùng báo một khoảng, có thể gom thông tin vào một cờ cho khoảng đó; nếu vẫn báo riêng thì hiểu grader có thể ghi nhận cờ trùng. Không gộp thành một khoảng bao trùm cả đoạn bình thường ở giữa.

### 10.3. Kiểm tay và ca thử

- Bốn frame thấp liên tiếp → không cờ; năm frame → có cờ.
- EAR đúng bằng 45% baseline → không cờ theo dấu `<` trong TODO.
- Hai clip có baseline khác nhau → ngưỡng khác nhau.
- EAR thấp nhưng `eye='closed'` → không phải lỗi của quy tắc này.
- Thiếu điểm → không crash, không biến `None` thành 0 rồi báo nhầm.

Mở biểu đồ và frame bằng:

```powershell
& $py src/xem.py ear luyen/CAB-L01 cab_9002
& $py src/xem.py dms luyen/CAB-L01 cab_9002 85
```

Khi xác nhận: mắt thực sự nhắm có thể cần sửa `eye`; mắt mở nhưng landmark bị lóa kính có thể cần sửa **điểm Bài 3**. Không tự động kết luận mọi cờ EAR đều là nhãn mắt sai.

## 11. Triển khai TODO-5: cấu trúc Facial Landmark 50

Hàm: `todo5_bai3_cau_truc(L)`.

### 11.1. Nhóm điểm chuẩn

| Skeleton | Point ID |
| --- | --- |
| `longmaytrai` | 0–4 |
| `longmayphai` | 5–9 |
| `songmui` | 10–13 |
| `mattrai` | 14–21 |
| `matphai` | 22–29 |
| `moingoai` | 30–41 |
| `moitrong` | 42–49 |

Lấy chuẩn từ `SKELETON`, không viết lại một bộ chỉ số theo chuẩn 68 điểm hoặc chuẩn face mesh khác.

### 11.2. Các bước kiểm

1. Duyệt các frame có nhãn trong `L['frames']`, lấy list landmark tương ứng. Cách này còn thấy frame thiếu toàn bộ landmark.
2. Phân nhóm theo `group` trong mỗi `(clip,frame)`; tránh coi cùng point ID của hai group khác nhau là trùng trong một group.
3. Đếm point ID từ **list gốc**. ID xuất hiện nhiều lần trong cùng group → `trung_point_id`.
4. Skeleton thiếu hẳn, không có bất kỳ dòng điểm nào tương ứng → `thieu_skeleton`.
5. Dòng có cả `occluded='1'` và `outside='1'` → `occ_va_out`.
6. Dùng các điểm có tọa độ và không Outside để tính trung bình x: mắt trái phải ở bên trái mắt phải; tương tự lông mày → vi phạm báo `dao_trai_phai`.
7. Nếu một bên không đủ tọa độ để tính, không lấy trung bình của danh sách rỗng; để checker thiếu skeleton/giới hạn xử lý.
8. Gom các frame liên tiếp theo loại lỗi, group và chi tiết liên quan bằng `gop_frame()`.

**Thiếu skeleton** là không có dòng nào của cả nhóm. Thiếu một điểm trong nhóm không tự động đồng nghĩa thiếu cả skeleton theo TODO này. Một điểm Occluded không tự nó là lỗi; lỗi ở đây là bật đồng thời Occluded và Outside.

### 11.3. Ca thử tối thiểu

- Thêm một dòng point ID trùng trong cùng group → có cờ.
- Xóa toàn bộ nhóm mắt → thiếu skeleton; chỉ xóa một điểm → không kết luận thiếu cả nhóm.
- Một điểm vừa occ vừa out → có cờ; chỉ occ hoặc chỉ out → không cờ theo quy tắc xung đột.
- Đổi x hai nhóm mắt/lông mày → có `dao_trai_phai`.
- Đúng thứ tự theo ảnh → không cờ dù trái/phải giải phẫu của người khác cách gọi.

## 12. Triển khai TODO-6: mặt nạ dây an toàn

Hàm: `todo6_bai2_mat_na(L)`. Đây là **kiểm mặt nạ có sẵn**, không phải yêu cầu ngồi vẽ lại mặt nạ trong lab Day22.

### 12.1. Chuẩn bị theo từng ảnh

1. Lấy kích thước ảnh từ COCO `images`.
2. Tách annotation `person` và `seatbelt` bằng tên lớp qua `L['ten_lop']`.
3. Đọc `attributes.seat`, `attributes.part`, `attributes.belt`.
4. Tạo mask nhị phân cho từng seatbelt bằng `PIL.ImageDraw.polygon`, rồi chuyển sang mảng boolean NumPy.
5. Một annotation có nhiều polygon phải lấy **hợp** toàn bộ polygon. Không dùng riêng polygon đầu tiên.

Giới hạn tọa độ kiểm pixel trong `[0,width)` và `[0,height)`. Với điểm thập phân, chọn cách làm tròn nhất quán và giải thích sai số sát biên nếu cần.

### 12.2. Thiếu dây chéo

Với person `belt='fastened'`, tìm mask **cùng ảnh, cùng seat**, `part='diagonal'`. Nếu không có, báo `thieu_mat_na`, vị trí chứa annotation person.

- Chỉ có `lap` thì vẫn thiếu diagonal.
- Dây của ghế khác không đủ điều kiện.
- `belt='unknown'` hoặc `not_fastened` không kích hoạt quy tắc thiếu mask này.

### 12.3. Dây tô đè lên cổ tay

1. Lấy pose của person qua `person_ann_id`.
2. Chỉ xét cổ tay 10/11 **Visible**, có tọa độ.
3. Kiểm pixel cổ tay có nằm trong mask **diagonal cùng ghế, cùng ảnh** không.
4. Nếu có, báo `mat_na_phu_tay`; vị trí nên chứa mask ID và person ID liên quan, chi tiết nêu point 10/11.

Không chỉ kiểm cổ tay nằm trong **bbox** dây, vì nhiều pixel trong bbox không thuộc polygon. Tay ở trên dây nhưng mask đã chừa phần tay là hợp lệ. Cổ tay Outside/Occluded không dùng như một điểm Visible để kết luận quy tắc này.

### 12.4. Hai mask trùng nhau

Trong cùng ảnh, xét mỗi cặp mask seatbelt đúng một lần. Tính:

```text
overlap = diện tích giao / min(diện tích mask A, diện tích mask B)
```

Nếu `overlap > 0.30`, báo `mat_na_trung`, vị trí `ann=<id_A>;<id_B>`. Mẫu số là diện tích **mask nhỏ hơn**, không phải union và không phải diện tích bbox. Kiểm mask rỗng để tránh chia cho 0.

### 12.5. Ca thử tối thiểu

- Fastened không diagonal → có cờ; có diagonal cùng ghế → không thiếu.
- Chỉ có lap / diagonal ghế khác → vẫn thiếu diagonal đúng ghế.
- Cổ tay Visible trong polygon → cờ phủ tay; ngoài polygon nhưng trong bbox → không cờ.
- Cổ tay Occluded → không cờ chỉ bằng phép kiểm Visible.
- Overlap 31% → có cờ; đúng 30% → không cờ theo dấu `>`.
- Hai mask ở hai ảnh khác nhau → không so trùng với nhau.

## 13. Triển khai TODO-7: Human Pose 17 điểm

Hàm: `todo7_bai4_pose(L)`.

### 13.1. Mốc quan trọng

| Mốc | ID |
| --- | --- |
| Đầu | 1–5 |
| Vai phải ảnh / trái ảnh | 6 / 7 |
| Khuỷu phải / trái | 8 / 9 |
| Cổ tay phải / trái | 10 / 11 |
| Hông phải / trái | 12 / 13 |
| Gối phải / trái | 14 / 15 |
| Cổ chân phải / trái | 16 / 17 |

Pose đánh số **1–17**. Facial Landmark Bài 3 đánh số **0–49**. Không dùng chung một hệ chỉ số.

### 13.2. Các bước kiểm

1. Duyệt mọi annotation **person** trong COCO, không chỉ duyệt person đã có pose.
2. Không có skeleton nào trong `L['pose']` → `thieu_pose`.
3. Điểm đồng thời occ=1, out=1 → `pose_occ_out`.
4. Đếm Visible bằng điều kiện đủ tọa độ, occ=0, out=0.
5. Nếu **dưới 6 Visible**, vẫn còn mốc đầu 1–5 có thể định vị (có tọa độ và không Outside), mà scope khác `UNCERTAIN_SCOPE` → `pose_thieu_scope`.
6. Với cặp vai/hông có tọa độ dùng được, kiểm `x(7) < x(6)` và `x(13) < x(12)`; đảo thứ tự → `pose_dao_lr`.
7. Báo theo image ID, vị trí annotation person; ghi point hoặc cặp điểm gây cờ ở chi tiết.

Đề gọi điều kiện scope là “khi còn mốc đầu 1–5”. Hãy áp dụng nhất quán cách xác định mốc còn trong phạm vi ảnh và đối chiếu guideline lớp nếu cần phân biệt mốc đầu Occluded. Không suy ra mọi pose ít điểm đều thiếu scope, kể cả trường hợp không còn mốc đầu.

CSV lặp `scope` trên các dòng point. Đọc giá trị scope của skeleton có chủ đích; đừng mặc định chỉ dòng đầu luôn là nguồn duy nhất nếu bạn muốn xử lý dữ liệu không đồng nhất. Không đặt yêu cầu mọi pose bình thường phải có scope vì bản dữ liệu có nhiều scope trống hợp lệ.

### 13.3. Bẫy trái/phải và ca thử

- Không có pose → cờ thiếu; pose đầy đủ bình thường → không cờ thiếu.
- Visible 5 + còn mốc đầu + scope trống → có cờ; Visible 6 → không cờ theo điều kiện dưới 6.
- Visible 5 + `UNCERTAIN_SCOPE` đúng → không cờ thiếu scope.
- Cặp vai/hông đảo theo ảnh → có cờ.
- **Không áp bất đẳng thức x cho cổ tay/khuỷu/gối/cổ chân để kết luận đảo L/R.** Khoanh tay vẫn đúng vì điểm đi theo cùng tay/chân.
- Không cờ `age='child', can_review=true`: đây là hàng chờ xem theo guideline, không phải lỗi.

## 14. Lặp kiểm thử trên lô luyện

### 14.1. Chu trình sau mỗi TODO

```powershell
& $py src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
& $py src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
& $py -m unittest discover -s tests -v
```

Các test gốc kiểm hồi quy grader/viewer và một phần checker cơ bản; **không chứng minh toàn bộ 7 TODO đã đúng**. Với logic QC mới, bổ sung test có ý nghĩa ở các biên nêu trong từng mục. Giữ dữ liệu sai cố ý trong fixture/test riêng, không sửa CSV gốc của lô để thử.

Nếu test gọi trực tiếp hàm checker, dùng `FLAGS.clear()` hoặc mock `FLAGS` cho từng ca để số cờ không lẫn giữa các test.

### 14.2. Đọc grader để chọn việc sửa tiếp

- **Lỗi bỏ lọt:** kiểm xem đã có đúng checker, đúng điều kiện và đúng vị trí chưa.
- **Ca hợp lệ bị cờ nhầm:** mở dữ liệu để tìm điều kiện ngoại lệ còn thiếu.
- **Cờ không khớp đáp án nào:** kiểm mã quy tắc, tên đối tượng, kiểu `ann=...`, cột hồ sơ và gộp frame.
- **Cờ trùng:** xem có giữ checker cũ, báo hai mắt cùng lỗi hoặc tạo nhiều cờ cùng nguyên nhân không.
- Đọc riêng dòng **Bắt buộc**, không lấy kết quả điểm cộng để thay precision/recall chính.

Không sửa rule thành danh sách clip/image ID lấy từ đáp án. Đáp án giúp tìm loại lỗi quy tắc chưa xử lý, sau đó phải sửa **logic tổng quát**.

### 14.3. Lưu nhật ký ngắn

Có thể ghi vào `tam/nhat_ky_qc.md` (local) hoặc phần bằng chứng của báo cáo cá nhân:

| Phiên bản | Thay đổi | Precision bắt buộc | Recall bắt buộc | Cờ nhầm còn lại | Việc tiếp theo |
| --- | --- | --- | --- | --- | --- |
| Starter | Chưa làm TODO | 26,7% | 30,8% | 22 | Thay kiểm phiếu, thêm đối chiếu DMS |
| Sau TODO... | Điền thực tế | ... | ... | ... | ... |

Ghi số chạy thật. Nếu thêm checker làm recall tăng nhưng precision giảm mạnh, đọc các cờ mới trước khi nới ngưỡng tiếp.

### 14.4. Điều kiện chốt code bắt buộc

- Đủ 7 TODO, không chỉ xóa chữ TODO nhưng giữ `pass`.
- Đã bỏ lời gọi checker thiếu phiếu cơ bản.
- Chạy được cả hai lô mà không phụ thuộc file ngoài repo.
- Mục tiêu luyện recall ≥80%, precision ≥70%; cố gắng đạt ngưỡng tối đa nếu có thể.
- Test hồi quy và ca biên của logic mới đều đạt.
- Không có mã clip, annotation ID hoặc đáp án CAB-L01 được hard-code để phát hiện lỗi.

## 15. Chạy CAB-B01 và xác nhận issue

### 15.1. Sinh report từ code đã ổn định

```powershell
& $py src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
$report = Import-Csv ket-qua/report_CAB-B01.csv -Encoding UTF8
$report.Count
$report | Group-Object phan,quy_tac,muc | Select-Object Count,Name
$omsCao = @($report | Where-Object { $_.phan -eq 'oms' -and $_.muc -eq 'cao' })
$omsCao.Count
$omsCao | Format-Table doi_tuong,vi_tri,quy_tac,chi_tiet -AutoSize
```

Không chạy grader CAB-B01 với đáp án CAB-L01. Hai lô khác nhau và repo không cung cấp đáp án CAB-B01.

### 15.2. Chọn đủ cờ để xác nhận

1. Đưa **toàn bộ OMS mức cao** vào hàng đợi kiểm tay, kể cả cờ bạn nghi là báo nhầm.
2. Chọn thêm cờ DMS và hồ sơ để có mẫu ở các phần còn lại.
3. Đạt ít nhất **20 cờ khác biệt đã xác nhận**. Nếu OMS cao đã nhiều hơn 20, vẫn phải kiểm hết OMS cao và lấy thêm mẫu DMS/hồ sơ.
4. Ưu tiên đa dạng mã quy tắc, clip/ảnh, loại nguồn và hoàn cảnh khó; mô tả cách chọn mẫu trong Ô 4.
5. Có thể dùng 5 cờ DMS của checkpoint trên lớp nếu chúng còn tồn tại trong report cuối và bạn đã kiểm bằng chứng.

Một cờ có nhiều annotation ID vẫn là một cờ. Không nhân bản một cờ thành nhiều dòng để đủ 20. Nếu report cuối ít hơn 20 cờ, cần rà việc triển khai và báo Coach về cách đáp ứng yêu cầu trên kết quả thật; không tạo cờ/issue giả.

### 15.3. Xác nhận OMS

Lấy image ID từ cờ thực tế rồi xuất overlay, ví dụ cú pháp:

```powershell
& $py src/xem.py oms lo/CAB-B01 21
```

Lệnh sinh `tam/xem/xem_oms_21.png`. Đối chiếu ảnh gốc và overlay để thấy vị trí ghế, box, mask và pose. Nếu cần, xem cả JSON/CSV để đọc đúng thuộc tính hoặc point ID.

Nếu dùng ảnh này làm bằng chứng cho issue đã đánh mã, ví dụ `I-001`, sao chép vào:

```powershell
Copy-Item tam/xem/xem_oms_21.png ket-qua/issue/I-001.png
```

Chỉ dùng ID 21/I-001 khi thực tế bạn đang xác nhận cờ tương ứng. Có thể cắt vùng lỗi bằng trình xem/chỉnh ảnh nhưng giữ đủ ngữ cảnh và tọa độ để đối chiếu. Không cần sửa ảnh nguồn.

### 15.4. Xác nhận DMS

```powershell
& $py src/xem.py ear lo/CAB-B01 cab_1003
& $py src/xem.py dms lo/CAB-B01 cab_1003 160
```

Đây là ví dụ cách gọi viewer; không mặc định frame 160 có lỗi. Với cờ đoạn `a-b`, chọn frame **nằm trong đoạn**, xem thêm đầu/giữa/cuối và frame lân cận khi cần. Với lỗi sự kiện hoặc thời lượng, một ảnh đơn không chứng minh toàn bộ diễn biến: đối chiếu nhãn frame và video/biểu đồ theo thời gian.

Ghi mã clip, số frame/đoạn, point hoặc nhãn liên quan. Phân biệt việc cần sửa nhãn hành vi với việc cần sửa landmark.

### 15.5. Xác nhận hồ sơ

Không cần ảnh cắt nếu lỗi nằm trong bảng. Bằng chứng phải truy lại được:

- Thiếu phiếu: `manifest.csv`, khóa `file`, cột `consent_id`.
- Sai người/phiếu bị rút: thêm `phieu_dong_y.csv`, khóa `consent_id`, cột `person_id` hoặc `trang_thai`.
- Leakage: `manifest.csv` + `chia_tap.csv`, nêu person và các file ở train/test.
- Ma trận: `nguoi_tham_gia.csv` + manifest + mục tiêu JSON, nêu ô và số đếm.

Không tìm video không tồn tại cho mọi dòng manifest chỉ có metadata. Bảng, khóa dòng và cột chính là bằng chứng phù hợp.

### 15.6. Điền đủ 11 cột `issue_list.csv`

| Cột | Cách điền |
| --- | --- |
| `ma_issue` | Duy nhất, ví dụ `I-001`, `I-002`... |
| `phan` | `hoso`, `dms` hoặc `oms` |
| `doi_tuong` | Giữ đúng đối tượng của cờ report |
| `vi_tri` | Giữ nguyên vị trí cờ để đối chiếu tự động; giải thích thêm trong ghi chú |
| `anh_cat_hoac_toa_do` | Đường dẫn tương đối từ gốc repo; hoặc tọa độ/clip-frame/bảng-khóa-cột |
| `bai_phien_ban_dieu_khoan` | Tên bài, guideline/phiên bản và nội dung quy tắc có căn cứ |
| `quyet_dinh` | Phân biệt lỗi thật và hợp lệ sau kiểm tay |
| `viec_can_lam` | Hành động cụ thể, đúng chỗ cần sửa hoặc giữ nguyên |
| `nguoi_xu_ly` | Bạn: MSSV hoặc họ tên nhất quán |
| `quy_tac_script` | Mã quy tắc y hệt cột `quy_tac` của report |
| `ghi_chu` | Điều quan sát được, lý do quyết định, giới hạn hoặc liên kết liên quan |

Mẫu chỉ thể hiện sẵn `loi_that`. Bạn có thể thống nhất thêm `hop_le` cho ca được kiểm là đúng; đây là **quy ước ghi đề xuất**, không phải enum được đề công bố đầy đủ. Nếu dùng `can_xem_them` cho ca chưa rõ thì chưa tính ca đó vào 20 cờ **đã xác nhận**; phải giải quyết hoặc bổ sung đủ cờ khác.

Ví dụ cách diễn đạt, không phải kết luận về dữ liệu:

- `loi_that`: “Mắt mở trong video nhưng điểm mí bị kéo sát → sửa landmark, giữ nhãn eye=open”.
- `hop_le`: “Người lớn bế trẻ cùng ghế → giữ hai person; không xóa box chỉ vì trùng seat”.
- `loi_that`: “Phiếu bị rút → giữ clip khỏi gói xuất và xử lý theo quy định đồng ý”.

Đối với bài nộp, ghi hành động khắc phục và quyết định; **không sửa input chuẩn**. Không ghi “đã sửa” nếu bạn mới đề xuất việc cần làm.

### 15.7. Nếu sửa code sau khi đã kiểm tay

1. Chạy lại CAB-B01.
2. So report mới với cũ: cờ nào thêm, mất hoặc đổi vị trí/mức.
3. Kiểm thêm tất cả OMS cao mới xuất hiện.
4. Cập nhật issue, tổng số, thống kê Ô 4 và quyết định.
5. Nếu giữ ghi nhận lịch sử không còn trong report cuối, tách riêng khỏi issue list chính để không bị hiểu là cờ của phiên bản cuối.

## 16. Lập Ô 4 và quyết định lô

Điền trực tiếp `report/team/group_report.md`. Có thể đổi dòng người lập thành tên bạn và ghi “thực hiện cá nhân”; giữ đường dẫn file.

### 16.1. Mục “Máy quét gì”

- Hồ sơ: số dòng manifest và các bảng được kiểm; số cờ `hoso`, số mức cao.
- DMS: số clip/frame được kiểm; số cờ `dms`, số mức cao.
- OMS: số ảnh và annotation; giải thích có tính cả seatbelt/pose hay không; số cờ `oms`, số mức cao.

Không nhầm số cờ với số lỗi thật hoặc số dòng dữ liệu. Một frame/annotation có thể mang nhiều cờ; nhiều frame có thể được gộp thành một cờ đoạn.

Dùng số từ **report cuối** và dữ liệu được quét, không dùng thống kê baseline hoặc một phiên bản code trước.

### 16.2. Mục “Người xem gì”

Mẫu ghi trong Ô 4 cần làm rõ cả kiểm thị giác và kiểm bảng:

```text
Đã xác nhận: ... cờ, gồm ... OMS cao, ... DMS và ... hồ sơ.
Trong đó: ... cờ đã mở ảnh/video, ... cờ đối chiếu bảng metadata.
Cách chọn: toàn bộ OMS cao + mẫu có chủ đích theo phần/quy tắc...
Kết quả: ... lỗi thật, ... hợp lệ; ... ca chưa rõ được ghi riêng.
```

Precision ước lượng trên cờ đã kết luận:

```text
lỗi thật / (lỗi thật + hợp lệ) × 100%
```

Nếu còn ca chưa rõ, ghi riêng số đó và mẫu số đã dùng. Đây là precision **trên mẫu kiểm tay**, có thiên lệch do ưu tiên OMS cao; không trình bày như precision toàn bộ CAB-B01.

### 16.3. Kiểm tay ngoài cờ

Chọn thêm một mẫu ảnh/clip/annotation không bị cờ để tìm lỗi lọt. Mẫu này độc lập với tối thiểu 20 cờ xác nhận.

Đề không nêu số lượng tối thiểu cho mẫu ngoài cờ. Gợi ý cá nhân: 5–10 đơn vị, có cả OMS và DMS nếu dữ liệu cho phép. Ghi:

- Đơn vị lấy mẫu: ảnh, clip, đoạn frame hay annotation.
- Cách chọn và seed nếu dùng ngẫu nhiên.
- Danh sách ID, điều đã xem và số đơn vị có lỗi tìm thêm.
- Nếu một ảnh được gọi là “ngoài cờ”, kiểm rõ có phải ảnh đó hoàn toàn không có cờ hay chỉ annotation đang xét không có cờ.

Tỷ lệ quan sát “đơn vị có lỗi / đơn vị ngoài cờ đã kiểm” là chỉ báo lỗi lọt trên mẫu đó. Không gọi đây là recall toàn lô hoặc ước lượng tổng số lỗi chính xác khi chưa có thiết kế lấy mẫu tương ứng.

### 16.4. Mục “Rủi ro đã biết”

Ghi giới hạn thực tế, ví dụ:

- Checker cấu trúc không tự nhìn thấy box lỏng hoặc thiếu hẳn person nếu không có điều kiện đối chiếu.
- EAR chỉ đo hình học điểm, không phân biệt chắc chắn nhãn sai và landmark sai.
- Kiểm pixel cổ tay có thể bỏ sót mặt nạ đè lên phần cẳng tay khác.
- Không có baseline EAR hợp lệ thì quy tắc tương ứng không áp dụng.
- Mẫu kiểm ngoài cờ nhỏ và một người tự kiểm nên còn khả năng bỏ lọt.

Nếu nhắc điểm báo nhầm nhiều, nêu mã quy tắc, tình huống gây nhầm và hướng sửa; không chỉ viết “AI chưa chính xác”.

### 16.5. Quyết định Release / Hold / Rework

Đề yêu cầu quyết định có căn cứ nhưng không đưa ngưỡng số lượng lỗi cho từng trạng thái. Có thể dùng cách giải thích làm việc sau, đối chiếu thêm quy ước Day7 của lớp:

| Quyết định | Khi nào có thể chọn | Cần ghi |
| --- | --- | --- |
| `Release` | Bằng chứng đủ và không còn vấn đề chặn xuất trong phạm vi đã kiểm | Issue đã xử lý/được chấp nhận, giới hạn và điều kiện xuất |
| `Hold` | Còn vấn đề đồng ý/danh tính, rủi ro cao hoặc ca chưa rõ cần làm sáng tỏ | Issue chặn, người xử lý, điều kiện mở giữ |
| `Rework` | Cần sửa nhãn/landmark/mask/chia tập hoặc bổ sung dữ liệu trước khi đánh giá lại | Danh sách việc, issue tương ứng và cách QC lại |

Không chọn Release chỉ vì lô luyện đạt điểm. Không khẳng định đã khắc phục khi dữ liệu đầu vào vẫn giữ nguyên. Một kết luận phù hợp có thể là giữ hoặc yêu cầu rework lô **hiện trạng**, kèm điều kiện để đánh giá lại.

Mẫu điền, thay hoàn toàn bằng kết quả thật:

```text
Quyết định: [Release / Hold / Rework]
Căn cứ: I-... cho thấy ...; I-... cho thấy ...
Việc trước khi xuất: ... do [tên/MSSV] xử lý; sau đó chạy lại rule ...
Điều kiện đánh giá lại: ...
Rủi ro còn lại: ...; thực hiện cá nhân, chưa có lượt kiểm độc lập.
```

## 17. Quy tắc nhờ AI: prompt và 10 ca thử

File nộp: `ket-qua/prompt_ai.md`. Đây là hồ sơ việc **đã nhờ AI, đã kiểm**, không chỉ sao chép nguyên mẫu.

### 17.1. Chọn một quy tắc đủ nhỏ để thử

Gợi ý: kiểm phiếu của TODO-1 thành helper nhận dòng manifest và bảng phiếu, trả `None` hoặc mã lỗi. Helper thuần dữ liệu dễ tạo 5 sai/5 đúng; việc tích hợp helper vẫn phải bảo đảm đủ mọi quy tắc của TODO-1.

Giữ ràng buộc mẫu: thư viện chuẩn, dưới 15 dòng cho mỗi quy tắc, không đọc ảnh/video. Ràng buộc này áp dụng **quy tắc bạn nhờ AI trong hồ sơ mẫu**, không có nghĩa toàn bộ checker phải bỏ NumPy/Pillow đang được TODO-6 hướng dẫn sử dụng.

### 17.2. Prompt 4 phần có thể dùng

```text
1. DỮ LIỆU VÀO
Viết helper kiem_phieu(r, phieu) cho QC dữ liệu mô phỏng đã giả danh hóa.
r là dict có file, source, person_id, consent_id.
source thực tế là real hoặc synth; CSV dùng chuỗi '0', '1'.
phieu là dict consent_id -> dict có person_id, muc_dich, du_lieu,
thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai.

2. QUY TẮC LẤY TỪ TODO-1 CỦA LAB
Chỉ source=real cần phiếu. Trống consent_id -> thieu_phieu.
Mã không có trong phieu -> phieu_khong_ton_tai.
Phiếu sai person_id -> phieu_sai_nguoi.
Phiếu có bất kỳ ô nào trong 6 ô khác '1', nguoi_tick khác
nguoi_tham_gia, hoặc trang_thai=da_rut -> phieu_khong_hop_le.
Ngoài các trường hợp trên trả None. source=synth không cờ thiếu phiếu.
Nếu nhiều điều kiện cùng sai, helper ưu tiên theo thứ tự kiểm ở trên;
checker tổng vẫn phải ghi được nguyên nhân liên quan khi cần.

3. KẾT QUẢ RA
Helper trả None hoặc một trong bốn mã quy tắc trên.
Chỉ rõ cách tích hợp vào flag() để report có các cột:
phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet.
Với lỗi phiếu: phan=hoso, doi_tuong=r['file'], vi_tri=consent_id.

4. RÀNG BUỘC
Chỉ thư viện chuẩn; helper dưới 15 dòng; không đọc ảnh/video,
không hard-code person/file ID, không dùng dữ liệu CAB-B01 làm đáp án.
Tách code helper và phần giải thích tích hợp.
```

Đây là prompt gợi ý để thực sự dùng và lưu lại. Không ghi rằng prompt đã được thử thành công khi chưa chạy code AI trả về.

### 17.3. Bộ 5 sai và 5 đúng cụ thể

Tạo phiếu chuẩn `C001` của `P001`: cả sáu tick `'1'`, `nguoi_tick='nguoi_tham_gia'`, `trang_thai='hieu_luc'`. Mỗi ca có bản sao fixture riêng để thay đổi ca trước không ảnh hưởng ca sau.

| Ca sai | Thay đổi từ fixture chuẩn | Kết quả kỳ vọng của helper |
| --- | --- | --- |
| S1 | Manifest real, consent_id rỗng | `thieu_phieu` |
| S2 | Manifest real, consent_id `C999`, bảng phiếu không có mã đó | `phieu_khong_ton_tai` |
| S3 | Manifest P001 nhưng phiếu C001 thuộc P002 | `phieu_sai_nguoi` |
| S4 | Phiếu đúng người nhưng `trang_thai='da_rut'` | `phieu_khong_hop_le` |
| S5 | Phiếu đúng người nhưng `du_lieu='0'`, các phần khác đúng | `phieu_khong_hop_le` |

| Ca đúng | Dữ liệu | Kết quả kỳ vọng |
| --- | --- | --- |
| D1 | Real, P001/C001 đúng và phiếu chuẩn | `None` |
| D2 | Real, P002/C002 đúng, sáu tick đủ và tự tick | `None` |
| D3 | Synth, consent_id rỗng | `None` |
| D4 | Real, phiếu hợp lệ có thêm metadata ngoài các cột được kiểm | `None` |
| D5 | Synth, consent_id không có trong bảng phiếu | `None` vì TODO-1 chỉ kiểm real |

Khi kiểm riêng helper/rule, kỳ vọng **5 ca sai sinh đủ 5 cờ, 5 ca đúng sinh 0 cờ**. Không chạy toàn bộ các checker khác lên fixture này rồi đếm chung cờ, vì chúng có thể kiểm các điều kiện khác như chia tập.

Bổ sung ca `nguoi_tick` sai và biên khác trong test TODO-1 dù không nằm trong đúng 10 ca minh chứng của prompt.

### 17.4. Nội dung phải bổ sung sau khi thử

- Prompt thực tế đã gửi và code AI trả về hoặc đường dẫn code được tích hợp.
- Cách tạo/chạy fixture và lệnh test.
- Expected và actual cho từng ca S1–S5, D1–D5.
- Tổng cờ thực tế: sai `.../5`, đúng `...`.
- Chỗ AI viết sai và bạn sửa; nếu không sửa, ghi đã tự kiểm những gì.
- Vị trí helper/rule trong `src/` để Coach đọc được.

Không đưa ảnh mặt, video, API key, thông tin thật hoặc dữ liệu ngoài bộ lab vào prompt. Chỉ dùng schema, code và dữ liệu giả danh hóa phù hợp quy định.

## 18. Báo cáo cá nhân và Ô 5

### 18.1. Báo cáo cá nhân trên Git

File gợi ý: `report/team/2A202603216_DoHuyKien.md`; kiểm lại MSSV/họ tên theo hồ sơ của bạn.

Giữ các mục của mẫu và viết đủ:

1. MSSV, họ tên, lớp, tên cá nhân và ghi hình thức làm cá nhân.
2. Phần tự thực hiện: setup, 7 TODO, xác nhận issue, Ô 4, prompt/test và nộp bài.
3. Bằng chứng cụ thể: tên hàm, commit nếu có, mã issue, file ảnh hoặc bảng.
4. Kết quả luyện trước/sau với precision, recall thực tế.
5. Một tình huống cần kiểm tay, bạn quan sát được gì và quyết định ra sao.
6. Một loại lỗi có thể còn bỏ lọt và cách dự định kiểm thêm.
7. Cách tự kiểm lần 2 và giới hạn không có người đối chiếu độc lập.

Không viết chung “em làm toàn bộ” mà thiếu ví dụ hoặc đường dẫn kiểm chứng.

### 18.2. Ô 5 nộp riêng trên LMS

Mẫu `mau/tu_cham.csv` có header:

```csv
nhom_ky_nang,buoi,diem_1_den_3,bang_chung (1 câu),viec_cu_the_truoc_Day24
```

Điền **đủ 6 dòng kỹ năng** trong bản sao `local/tu_cham_<MSSV>.csv`, không chỉ dòng Day23:

- Thu thập: Day16.
- Synthetic & domain gap: Day17–18.
- Pipeline & active learning: Day19.
- Road elements & SVM: Day20.
- Gán nhãn DMS & OMS: Day21–22.
- Cabin: thu, đồng ý, script QC: Day23.

Mỗi dòng: điểm 1–3, một câu bằng chứng thật và một việc cụ thể trước Day24. Dùng mô tả mức 1/2/3 do Coach công bố nếu có; repo chỉ nêu thang 1–3, không định nghĩa chi tiết từng mức nên không tự coi một cách diễn giải là quy định chính thức.

Ví dụ hành động đủ cụ thể: “Bổ sung ca kiểm cổ tay trong bbox nhưng ngoài polygon và chạy lại test TODO-6 trước Day24”. Thay bằng việc còn cần làm thật sự của bạn.

Kiểm file được ignore:

```powershell
git check-ignore local/tu_cham_2A202603216.csv
git status --short
```

Tải file CSV lên **mục nộp riêng Ô 5 Day23** trên LMS bằng tài khoản của bạn. Không đính kèm vào fork public và không `git add -f` để vượt `.gitignore`.

## 19. Phần nâng cao lấy điểm cộng

Chỉ làm khi phần bắt buộc và hồ sơ đã đủ. Mỗi nhóm tối đa 2,5 điểm: tối đa 1,5 cho quy tắc đúng kèm bằng chứng lỗi/ca thử, tối đa 1 cho đối chứng hợp lệ và giải thích giới hạn.

| Nhóm | Hàm và mã report | Cách làm / đối chứng cần giữ |
| --- | --- | --- |
| Danh tính nâng cao | `tuychon_danh_tinh_nang_cao`; `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so` | Bắt thêm tên chữ thường dạng chấm, tọa độ không ghi GPS, biển số; **“GPS tắt” không có tọa độ** không tự là lộ vị trí |
| MAR/kịch bản | `tuychon_dms_mar_kich_ban`; `mar_vs_nhan`, `lech_kich_ban` | MAR dùng điểm 42/46 và 44/48; đoạn MAR cao ≥10 frame mà mouth không yawn; đối chiếu số event với kịch bản theo clip |
| OMS nâng cao | `tuychon_oms_nang_cao`; `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`, `seat_theo_hong` | Ghế theo trung điểm hông 12/13, căn cứ thắt dây, ghế trẻ em; đối chứng ghế trẻ trống hợp lệ và dây vẫn thấy dù vai bị che |
| Vị trí Bài 3 | `tuychon_bai3_vi_tri`; `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc` | Điểm ngoài face bbox; nhảy >10% rộng mặt giữa hai frame; trật tự dọc mắt–mũi–miệng; đối chứng mặt ngửa/camera hợp lệ |

Ngưỡng “MAR cao” chưa được starter cho một con số tuyệt đối. Cần giải thích cách hiệu chỉnh từ guideline/ca luyện; không tự trình bày một ngưỡng tùy chọn là chuẩn bắt buộc của lớp. Các dấu hiệu nâng cao vẫn là ứng viên cần xem, nhất là ghế trẻ không có trẻ và thứ tự dọc khuôn mặt.

Mỗi nhóm nên lưu một ca sai và một ca đúng, kết quả chạy và giới hạn. Nếu nâng cao sinh thêm OMS mức cao, các cờ đó cũng phải được đưa vào lượt xác nhận cuối.

## 20. Tái tạo, kiểm tra và nộp bài

### 20.1. Chạy lại sau lần sửa code cuối

```powershell
$py = Join-Path $PWD '.venv\Scripts\python.exe'
& $py -m unittest discover -s tests -v
& $py src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
& $py src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
& $py src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```

Nếu có test mới hoặc script thử AI riêng, chạy chúng ở bước này và ghi đúng lệnh vào hồ sơ. Test gốc đạt nhưng TODO chưa có logic vẫn chưa phải hoàn thành bài.

### 20.2. Kiểm report và độ phủ issue bằng đoạn kiểm local

Sau khi điền issue list, có thể chạy đoạn dưới tại gốc repo. Đoạn này chỉ kiểm **cấu trúc/đối chiếu**; không tự xác nhận ảnh hay quyết định thay bạn. Nó dùng quy ước `loi_that`/`hop_le` đã đề xuất ở mục 15.

```powershell
@'
import csv
from pathlib import Path

def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

report = read("ket-qua/report_CAB-B01.csv")
issues = read("ket-qua/issue_list.csv")
assert report, "Report rỗng: cần kiểm lại checker và dữ liệu"
report_cols = {"phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"}
issue_cols = {"ma_issue", "phan", "doi_tuong", "vi_tri", "anh_cat_hoac_toa_do",
              "bai_phien_ban_dieu_khoan", "quyet_dinh", "viec_can_lam",
              "nguoi_xu_ly", "quy_tac_script", "ghi_chu"}
assert report_cols <= report[0].keys(), "Thiếu cột report"
assert issues and issue_cols <= issues[0].keys(), "Thiếu issue hoặc cột mẫu"
assert all(None not in r and all(v is not None for v in r.values())
           for r in report + issues), "CSV có dòng sai số cột"

def key(r, rule):
    return tuple(r[c].strip() for c in ("phan", "doi_tuong", "vi_tri", rule))

report_keys = {key(r, "quy_tac") for r in report}
confirmed = [r for r in issues if r["quyet_dinh"].strip() in {"loi_that", "hop_le"}]
issue_keys = {key(r, "quy_tac_script") for r in confirmed}
high = {key(r, "quy_tac") for r in report
        if r["phan"] == "oms" and r["muc"] == "cao"}
assert len(issue_keys) >= 20, "Chưa đủ 20 cờ khác biệt đã xác nhận"
assert len({r["ma_issue"] for r in issues}) == len(issues), "Trùng mã issue"
assert all(key(r, "quy_tac_script") in report_keys for r in issues), "Issue không khớp report cuối"
assert not (high - issue_keys), f"Thiếu xác nhận OMS cao: {high - issue_keys}"
required = issue_cols - {"ghi_chu", "vi_tri"}
assert all(all(r[c].strip() for c in required) for r in confirmed), "Issue xác nhận còn ô trống"
assert all(r["vi_tri"].strip() or r["phan"] == "dms" for r in confirmed), "Vị trí trống ngoài cờ DMS cấp clip"
for r in confirmed:
    evidence = r["anh_cat_hoac_toa_do"].strip()
    if evidence.startswith("ket-qua/issue/"):
        assert Path(evidence).is_file(), f"Thiếu ảnh: {evidence}"
print(f"Cấu trúc đạt: {len(report)} cờ; {len(issue_keys)} cờ xác nhận; {len(high)} OMS cao.")
'@ | & $py -
```

Đoạn kiểm cố ý yêu cầu issue giữ nguyên `doi_tuong`, `vi_tri`, `quy_tac` của cờ cuối. Bằng chứng chi tiết và annotation phụ thêm ở các cột mô tả. Nếu bạn lựa chọn một quy ước quyết định khác, sửa bộ giá trị kiểm cho phù hợp, đồng thời bảo đảm vẫn phân biệt lỗi thật và hợp lệ.

### 20.3. Kiểm report tái tạo trùng bản định nộp

Tạo report thứ hai trong thư mục tạm rồi so **toàn bộ bảy cột**, có tính số lần lặp:

```powershell
& $py src/kiem_cabin.py lo/CAB-B01 --out tam/report_tai_tao.csv
@'
import csv
from collections import Counter
cols = ["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"]
def content(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return Counter(tuple(r[c] for c in cols) for r in csv.DictReader(f))
assert content("ket-qua/report_CAB-B01.csv") == content("tam/report_tai_tao.csv"), \
       "Report nộp khác report vừa chạy lại"
print("Report nộp khớp report tái tạo.")
'@ | & $py -
```

Nếu khác, kiểm code đã đổi, thứ tự duyệt không ổn định hoặc bạn từng sửa report bằng tay. Report nộp phải do code sinh. Sau khi tái tạo lại report chính, đồng bộ issue và Ô 4 trước khi chốt.

### 20.4. Kiểm input không bị sửa và nội dung chuẩn bị commit

```powershell
git diff --name-only -- lo luyen
git status --short
git diff --check
git diff --stat
```

Lệnh đầu cần không có thay đổi input. Nếu thấy thay đổi, đọc diff và khôi phục đúng **phần sửa thử của mình** hoặc lấy lại dữ liệu phát hành; không dùng lệnh reset/clean toàn repo vì có thể mất bài đang làm.

Kiểm đủ file, hết dấu `...`/ô trống ở **hồ sơ nộp đã điền**, ảnh tồn tại, không còn hai issue ví dụ và không có bí mật/Ô 5 trong danh sách stage. Các file mẫu gốc hoặc guide này có thể vẫn chứa placeholder minh họa; phân biệt chúng với hồ sơ cuối.

### 20.5. Commit và push

Stage theo các đường dẫn cần nộp, thêm test/module mới nếu có:

```powershell
git add TEAM.md src requirements.txt ket-qua report/team IMPLEMENTATION_GUIDE_CA_NHAN.md
git add tests
git diff --cached --stat
git diff --cached --name-only
git diff --cached --check
git commit -m "Complete individual Cabin Data QC lab"
git rev-parse HEAD
git status --short
```

Chỉ chạy commit/push sau khi tự đọc nội dung stage. Không thêm `local/`, `.venv/` hoặc dùng `git add -f` cho Ô 5. Lưu commit hash cuối để đối chiếu nếu cần.

Sau khi review, **chủ repo tự chạy `git push`**, mở fork trên GitHub và kiểm code/report/issue/ảnh đã lên đúng nhánh. Dùng cửa sổ đăng xuất hoặc riêng tư để kiểm URL public truy cập được. Trợ lý không thực hiện bước push trong phiên này.

### 20.6. Hai việc nộp riêng biệt

1. **Trên mục nộp URL:** nộp URL fork public bằng tài khoản LMS cá nhân của bạn.
2. **Trên mục Ô 5 riêng:** tải `local/tu_cham_<MSSV>.csv` lên mục Day23 mà Coach công bố, có quyền xem giới hạn.

Kiểm cả hai mục có trạng thái gửi thành công; lưu biên nhận nếu LMS có. Push GitHub xong chưa đồng nghĩa đã nộp LMS.

### 20.7. Hạn nộp

Theo `SUBMISSION.md`, URL fork và Ô 5 dùng cùng hạn: **trước buổi Day24 và trước hạn LMS**. Nếu chưa có mốc riêng của lớp, hạn chương trình theo GMT+7 là:

- Ca sáng: trước 23:59 ngày lab.
- Ca chiều/tối: trước 11:59 ngày hôm sau.
- Nếu các mốc khác nhau: hoàn tất theo mốc đến trước.

Repo không cho ngày học, ca học và giờ LMS cụ thể của bạn nên guide không suy ra một deadline theo ngày lịch. Xem đúng lớp và đúng bài Day23 trên LMS.

## 21. Lỗi thường gặp và cách xử lý

| Biểu hiện | Nguyên nhân cần kiểm | Cách xử lý |
| --- | --- | --- |
| `ModuleNotFoundError` | Chạy nhầm Python hoặc thiếu dependency | Dùng `& $py ...`; cài requirements bằng chính `$py` |
| PowerShell chặn Activate.ps1 | Execution policy | Dùng trực tiếp `.venv\Scripts\python.exe` như guide |
| Không xuất được frame | Thiếu OpenCV/FFmpeg, sai clip/frame hoặc video không đọc được | Kiểm dependency, PATH, file và frame thực có |
| PNG được tạo nhưng không thấy cửa sổ | Viewer chỉ lưu file | Mở PNG trong `tam/xem/` |
| Tạo report báo không có thư mục | Checker không tự tạo parent của `--out` | Tạo `ket-qua/` hoặc `tam/` trước |
| Synthetic vẫn bị thiếu phiếu | Giữ checker cơ bản hoặc so source với `synthetic` | Bỏ lời gọi cũ; dùng giá trị CSV `synth`/chỉ kiểm real |
| Đã viết rule nhưng grader không nhận | Sai mã, đối tượng, cột hồ sơ hoặc cú pháp annotation | So `docs/ma-quy-tac.md` và `cham_report.py` |
| Một cờ cả clip không bắt lỗi đoạn | Vị trí rỗng không khớp đoạn DMS | Báo đoạn frame thực của lỗi |
| Cờ EAR phủ cả clip đeo kính | Dùng ngưỡng chung | Median theo từng clip, từng mắt |
| Đoạn bị lệch một frame | Quên tính hai đầu hoặc dùng index list làm frame | Dùng `end-start+1`, ánh xạ số frame thật |
| Không bắt landmark trùng | Đổi list thành dict quá sớm | Đếm list gốc theo group trước |
| Cờ nhầm pose khoanh tay | So trái/phải bằng x của cổ tay | Chỉ dùng vai/hông theo TODO-7 |
| Cờ nhầm child review | Coi can_review của trẻ là lỗi | Giữ child `can_review=true` theo guideline |
| Trùng ghế quá nhiều | Đếm cả child_seat/item hoặc cờ người lớn bế trẻ | Giữ logic ngoại lệ của checker cơ bản |
| Dây phủ tay bị cờ nhầm | Kiểm bbox hoặc dùng cổ tay không Visible | Kiểm pixel polygon thật, đúng ghế và visibility |
| Tỷ lệ mask sai | Dùng IoU hoặc bbox area | Giao mask chia diện tích mask nhỏ hơn |
| Cờ ghế trái/phải sai | Dùng sơ đồ camera Day22 | Đọc `so_do_ghe.json` của lô; S1/S3 ở phải ảnh |
| Có 20 issue nhưng vẫn thiếu yêu cầu | Bỏ sót OMS cao, lặp cờ, hoặc còn ca chưa xác nhận | Đối chiếu tập cờ với report cuối |
| Ảnh không lên Git | Ảnh viewer trong `tam/xem/` bị ignore | Đưa bản bằng chứng vào `ket-qua/issue/` |
| Report/Ô 4 lệch sau sửa code | Chưa tái tạo và đồng bộ hồ sơ | Chạy lại report, xác nhận cờ mới, cập nhật mọi số liệu |
| CSV bị lỗi số cột | Ghi dấu phẩy trong nội dung mà không quote | Dùng csv writer hoặc trình sửa CSV giữ chuẩn UTF-8 |
| Report thay đổi giữa các lần chạy | Thứ tự set hoặc chi tiết không ổn định | Sắp xếp trước khi ghi, bỏ timestamp ngẫu nhiên khỏi nội dung cờ |

## 22. Checklist hoàn tất cá nhân

### A. Đúng bài và thông tin cá nhân

- [ ] Xác định bài đang làm là Cabin Data QC Day23, sử dụng kiến thức Day21–22.
- [ ] `TEAM.md` ghi một người, thông tin thật, toàn bộ vai trò và cách tự kiểm lượt 2.
- [ ] Giữ đường dẫn `report/team/group_report.md` và báo cáo cá nhân theo MSSV.
- [ ] Fork đúng lớp, đúng repo và public.

### B. Code và chất lượng checker

- [ ] TODO-1 đủ các tình huống phiếu; không cờ synth vì thiếu phiếu.
- [ ] Bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`.
- [ ] TODO-2 bắt synth trong test, leakage người và ô phủ thiếu, gồm ô bằng 0.
- [ ] TODO-3 đủ hai chiều events/frame, giá trị nhãn và sự kiện cùng loại chồng nhau.
- [ ] TODO-4 EAR theo từng clip/từng mắt, cờ đoạn ≥5 frame và xử lý thiếu baseline.
- [ ] TODO-5 trùng ID, thiếu skeleton, occ+out, đảo trái/phải và gộp đoạn đúng.
- [ ] TODO-6 thiếu diagonal, mask phủ cổ tay Visible và overlap >30% mask nhỏ hơn.
- [ ] TODO-7 thiếu pose, occ+out, scope và vai/hông L/R; không cờ khoanh tay hợp lệ.
- [ ] Mã report và định dạng vị trí đúng bảng QC.
- [ ] Không hard-code đáp án/ID; không sửa dữ liệu input.
- [ ] Đạt mục tiêu luyện phần bắt buộc và ghi số chạy thật.
- [ ] Test hồi quy và các ca biên liên quan đã chạy đạt.

### C. Xác nhận và hồ sơ

- [ ] `report_CAB-B01.csv` do code cuối tạo và tái tạo khớp đủ bảy cột.
- [ ] Ít nhất 20 cờ khác biệt đã được xác nhận; có mẫu DMS và hồ sơ.
- [ ] Tất cả OMS mức cao của report cuối đều được xác nhận, kể cả cờ hợp lệ/báo nhầm.
- [ ] Không còn issue ví dụ; đủ bằng chứng, guideline, quyết định, hành động và người xử lý.
- [ ] Ảnh/tọa độ và khóa bảng truy lại được; file ảnh đính kèm thực sự tồn tại.
- [ ] Có kiểm mẫu ngoài cờ, ghi đơn vị và cách chọn.
- [ ] Ô 4 khớp report cuối, phân biệt lỗi thật/cờ và nêu giới hạn kiểm cá nhân.
- [ ] Quyết định Release/Hold/Rework dẫn mã issue và có điều kiện xử lý/đánh giá lại.
- [ ] Prompt AI đủ 4 phần, 5 sai/5 đúng và actual sau khi chạy.
- [ ] Báo cáo cá nhân có bằng chứng cụ thể và điều rút ra.
- [ ] Ô 5 đủ 6 dòng, điểm 1–3, bằng chứng và việc trước Day24.

### D. Nộp bài

- [ ] Đọc diff trước commit; không stage Ô 5, secrets hoặc môi trường Python.
- [ ] Push code, report, issue, ảnh và báo cáo lên fork.
- [ ] Kiểm file trên GitHub và khả năng truy cập public.
- [ ] Nộp URL fork qua LMS bằng tài khoản cá nhân.
- [ ] Nộp riêng CSV Ô 5 qua đúng mục LMS có quyền xem giới hạn.
- [ ] Kiểm trạng thái gửi thành công của cả hai mục và đúng hạn sớm nhất.

**Tiêu chí tự chốt:** từ code trên fork có thể chạy lại report; từ report truy được issue; từ issue truy được bằng chứng và quyết định; Ô 4 phản ánh đúng toàn bộ chuỗi đó.
