# Đo thử công sửa pre-label · Nhóm MinhMayMan

Trạng thái: đã đo snapshot người dùng lưu ở job luyện T1 số 13; nguồn pre-label dựng lại và bản đối chiếu vẫn cần Coach chấp nhận trước khi chốt T1 chính thức.

## Lần đo sau khi người dùng báo đã Save

### Lần lưu thứ hai (kết quả mới nhất)

Người dùng đã xác nhận quyết định giữ bản thay đổi này. Bản giữ là `local/t1_final_round2.csv`; không tự sửa nhãn theo bản đối chiếu tạm.

Đã xuất lại job 13 thành `local/t1_final_round2.csv` (19 box). So với đầu vào, có thay đổi số liệu ở p1, p3, p5, p6; tâm dịch lần lượt khoảng 6,27 cm, 7,22 cm, 11,01 cm và 7,55 cm. Không đổi yaw hay kích thước. Tất cả vẫn dưới ngưỡng tâm > 30 cm nên `cost` trả: giữ 19, sửa 0, xóa 0, thêm 0, công sửa 0. So với bản tham chiếu tạm vẫn còn 4 cặp vượt ngưỡng, công đối chiếu 2,0. Chưa kết luận bản tham chiếu đúng tuyệt đối hay bản người dùng sai khi chưa xác minh trực quan. Các box p2 và p8 chưa có thay đổi số liệu so với đầu vào. Kết quả chi tiết: `local/t1_saved_measurement_round2.json`.

### Lần lưu đầu tiên

Đã xuất annotation hiện tại của job 13 tại `http://localhost:8081` bằng `quality_3d.py fetch-job`, lưu `local/t1_final.csv`: 1 frame `s01f06`, 19 box.

| So sánh | Giữ theo ngưỡng cost | Sửa | Xóa | Thêm | Công sửa |
|---|---:|---:|---:|---:|---:|
| Pre-label dựng lại → bản vừa lưu job 13 | 19 | 0 | 0 | 0 | 0,0 |
| Pre-label dựng lại → bản Day 24 đối chiếu tạm | 15 | 4 | 0 | 0 | 2,0 |
| Bản vừa lưu job 13 → bản Day 24 đối chiếu tạm | 15 | 4 | 0 | 0 | 2,0 |

Kết quả `cost` chưa thấy thay đổi vượt ngưỡng trong bản vừa lưu. Điều này không chứng minh các box đã đúng hoặc người dùng chưa kiểm tra; thao tác giữ nguyên cũng có thể là kết quả kiểm tra. Cần xác nhận người dùng lưu đúng job 13 và đối chiếu lại các box p2, p8, p17, p19 đang khác bản tham chiếu tạm. Không tự áp nhãn tham chiếu lên bài người dùng. Không diễn giải con số tiết kiệm 100% khi giữ nguyên toàn bộ thành độ chính xác 100%.

So sánh số liệu chi tiết có thay đổi ở p1: tâm dịch khoảng 0,06274 m (6,27 cm), yaw và kích thước không đổi. Do nhỏ hơn ngưỡng tâm 0,3 m của `cost`, công cụ vẫn xếp box này vào nhóm giữ theo ngưỡng. Phải phân biệt thao tác sửa thực tế với số đếm theo ngưỡng.

Chi tiết lần đo: `local/t1_saved_measurement.json`. Các kết quả hồi cứu dưới đây được giữ để truy nguồn; mô tả "chưa tự sửa" bên dưới nói về thời điểm đo thử ban đầu.

Frame: `s01f06`, 19 box trong bán kính ngang 50 m. Chọn frame đầu theo thứ tự tên trong `pp_L1.json`, không chọn theo kết quả lỗi.

## Nguồn và giới hạn

- Nguồn ở repo cùng máy `K5-L2-Day24-MinhMayMan-Cuboid-Chain-Student`.
- Đầu vào `local/pp_L1.json` có metadata: `Reconstructed from supplied r0 snapshot; not a new PointPillars run`. Bản sao Day 25: `local/t1_pp_reconstructed.json`, chuyển bằng `prelabel.py to-csv` thành `local/t1_pre.csv`.
- Bản đã sửa vòng 1: `ket-qua/snapshots/r1_L1_K2.csv`, sao thành `local/t1_day24_r1_k2.csv`.
- Bản đối chiếu tạm: `ket-qua/snapshots/r2_L1_K2.csv`, sao thành `local/day24_v1_candidate.csv`. Chưa xác nhận đây là CSV v1 Coach chỉ định cho T1.
- Chưa chạy PointPillars mới, chưa tự sửa 10 box trong CVAT ở buổi Day 25. Không dùng snapshot cũ làm bằng chứng cho thao tác mới.

## Kết quả chạy công cụ

Mỗi phép so sánh dùng `python scripts/prelabel.py cost <trước.csv> <sau.csv> --frame s01f06`.

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa |
|---|---:|---:|---:|---:|---:|
| r0 dựng lại → Day 24 vòng 1 K2 | 15 | 4 | 0 | 0 | 2,0 |
| r0 dựng lại → bản v1 đối chiếu tạm | 15 | 4 | 0 | 0 | 2,0 |
| Day 24 vòng 1 K2 → bản v1 đối chiếu tạm | 19 | 0 | 0 | 0 | 0,0 |

Công sửa = 0,3 × xóa + 1 × thêm + 0,5 × sửa. Vẽ mới 19 box tốn 19 đơn vị; sửa theo snapshot tốn 2 đơn vị, tiết kiệm khoảng **89,5%**. Đây là chi phí quy ước, không phải số phút đo thực tế hay hiệu quả đã kiểm chứng của model chạy mới.

`cost` ghép box theo BEV IoU ≥ 0,5, chỉ tính trong 50 m. Một cặp tính là sửa nếu đổi class, lệch tâm > 0,3 m, lệch yaw > 10° hoặc một kích thước lệch > 0,2 m. "Giữ nguyên" ở bảng nghĩa là không vượt các ngưỡng này, không đảm bảo giống từng giá trị.

## Ví dụ có số liệu

ID pre-label `p<n>` do bước chuyển đổi từ JSON cấp; ID sau sửa thuộc snapshot gốc, không phải ID server Day 25.

| Box trước | ID sau | Class | Chênh z sau − trước (m) | Cảnh báo trước sửa |
|---|---|---|---:|---|
| p2 | 4252 | Car | −0,3401 | E2 |
| p8 | 4258 | Car | −0,4048 | E2, E3 |
| p17 | 4267 | Car | +0,5882 | E2 |
| p19 | 4269 | Car | −0,4087 | E2, E3 |

## Kiểm bằng script Day 24

Đã chạy `ket-qua/checks.py` của Day 24 trên `local/t1_pre_frame.csv` với `--data-vf` trỏ dữ liệu Day 24, đầu ra `local/t1_flags.csv`.

- 19 box, 10 cảnh báo trên 8 box: 8 E2 và 2 E3.
- Cả 4 cặp thay đổi theo ngưỡng `cost` đều có cảnh báo E2 trước sửa.
- Bốn box khác có cảnh báo E2: p9, p12, p14, p16. Chưa xác minh trực quan nên chưa gọi là cảnh báo nhầm.
- Chưa đủ bằng chứng để ghi một lỗi script bỏ sót hoặc xác nhận box đúng về hình học.
- Chi tiết phép đo và ghép cặp lưu tại `local/t1_trial_results.json`.

## Việc cần làm để chốt T1

1. Xác nhận CSV v1 với Coach và nguồn pre-label PointPillars đúng yêu cầu; nếu thiếu thì nhận frame có sẵn từ Coach.
2. Dùng task riêng cho frame T1, xử lý 10 box đầu theo pp_id, ghi vật bị bỏ sót, lưu và xuất bản thực sự vừa sửa.
3. Chạy lại ba phép so sánh trong mẫu T1 trên đúng các bản đó.
4. Sau khi xem trực quan, ghi 3 box tin, 3 box không tin cùng lý do; bổ sung một lỗi script bắt được và một lỗi bỏ sót nếu có bằng chứng.

Lượt mở box thuộc 6 lô Day 25 trong phép đo thử này: **0**. Không thay đổi annotation trong CVAT.
