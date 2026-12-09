# Quy tắc nhờ AI — kiểm phiếu TODO-1

Ngày 09/12/2026. Chủ bài: Do Huy Kien / 2A202603216. Trợ lý: Codex trong phiên hoàn thiện Day23. Đặc tả bốn phần dưới đây được dùng trong lượt triển khai; không giả lập cuộc hội thoại hay một lần kiểm độc lập khác.

## 1. Dữ liệu vào

Viết `kiem_phieu(r, phieu)` cho dữ liệu mô phỏng/giả danh hóa. `r` có file, source, person_id, consent_id. Source là real/synth. `phieu` là dict theo consent_id, có person_id, sáu ô muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi và nguoi_tick, trang_thai. Tick là chuỗi `'0'`/`'1'`.

## 2. Quy tắc bám guideline

Nguồn: docstring `todo1_hoso_phieu()` của starter và README Day23.

1. Chỉ source=real cần phiếu.
2. Trống mã: `thieu_phieu`; mã không tồn tại: `phieu_khong_ton_tai`.
3. Phiếu khác person_id: `phieu_sai_nguoi`.
4. Một trong sáu tick khác `'1'`, người tick khác nguoi_tham_gia hoặc đã rút: `phieu_khong_hop_le`.
5. Ngoài ra trả None; synth không cờ thiếu phiếu. Nếu nhiều lỗi, trả lỗi đầu theo thứ tự trên; wrapper lưu giá trị nguồn để đối chiếu nguyên nhân khác.

## 3. Kết quả ra

Trả mã hoặc None. Wrapper gọi flag với phan=hoso, đối tượng tên file manifest, vi_tri=consent_id, mức cao. Giữ bảy cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet.

## 4. Ràng buộc

Chỉ thư viện chuẩn, helper dưới 15 dòng, không đọc ảnh/video, không dùng đáp án CAB-B01 hoặc hard-code ID. Chỉ schema/code và dữ liệu giả danh hóa; không đưa ảnh mặt, video, khóa hay dữ liệu thật ngoài lab vào prompt.

## Code và kết quả thử thực tế

Helper [`src/quy_tac_phieu.py`](../src/quy_tac_phieu.py) có **14 dòng**. Wrapper trong [`src/kiem_cabin.py`](../src/kiem_cabin.py). Mỗi ca dùng fixture độc lập: manifest chuẩn có file=fixture.mp4, source=real, person_id=P001, consent_id=C001; phiếu C001 của P001 có sáu tick bằng chuỗi 1, nguoi_tick=nguoi_tham_gia, trang_thai=hieu_luc. Bảng dưới nêu thay đổi so với fixture chuẩn; D2 dùng phiếu C002 của P002 với các trường hợp lệ tương tự.

| Ca | Dữ liệu | Expected | Actual | Cờ |
| --- | --- | --- | --- | ---: |
| S1 | real, mã trống | thieu_phieu | thieu_phieu | 1 |
| S2 | real, C999 không tồn tại | phieu_khong_ton_tai | phieu_khong_ton_tai | 1 |
| S3 | P001 dùng phiếu P002 | phieu_sai_nguoi | phieu_sai_nguoi | 1 |
| S4 | Phiếu đã rút | phieu_khong_hop_le | phieu_khong_hop_le | 1 |
| S5 | du_lieu=0 | phieu_khong_hop_le | phieu_khong_hop_le | 1 |
| D1 | real, P001/C001 hợp lệ | None | None | 0 |
| D2 | real, P002/C002 hợp lệ | None | None | 0 |
| D3 | synth, mã trống | None | None | 0 |
| D4 | real hợp lệ, thêm metadata | None | None | 0 |
| D5 | synth, mã không tồn tại | None | None | 0 |

**Đã chạy: 5/5 ca sai ra 5 cờ; 5/5 ca đúng ra 0 cờ.** Bảng trên là kết quả thực tế. Mỗi ca gọi trực tiếp `kiem_phieu(r, phieu)` và so sánh với Expected; None được tính 0 cờ, mã lỗi được tính 1 cờ. Không chạy các checker khác lên fixture kiểm phiếu.

Các chỗ đã tự động rà/sửa trong phiên: so chuỗi `'1'` thay bool(string), chỉ kiểm real thay so chuỗi synthetic không có trong CSV, bỏ lời gọi checker thiếu phiếu cũ, xử lý lookup không tồn tại trước khi truy cập và thử riêng từng ô tick/người tick.

Giới hạn: không xác minh chữ ký/ý chí người thật. Nếu phiếu đồng thời sai người và thiếu tick, mã ưu tiên là sai người; wrapper vẫn ghi các trường gốc. Các ghi nhận kiểm code/test ở đây do Codex thực hiện, không giả nhận người học đã tự chạy từng lệnh trước phiên review.
