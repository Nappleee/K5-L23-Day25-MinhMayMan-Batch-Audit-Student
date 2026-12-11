# Kế hoạch kiểm định · Nhóm MinhMayMan

Lập ngày 11/12/2026, sau 15:36 (Asia/Saigon, UTC+7). Đã qua hạn 15:00 của lịch lab; không ghi nhận kế hoạch này là push đúng hạn. Giờ push thực tế lấy trên GitHub.

Tại lúc lập kế hoạch, chỉ xem số box theo class và danh sách frame của sáu lô; chưa chạy thống kê hình học hay mở box sáu lô trong các thao tác của phiên hướng dẫn này. T1 dùng s01f06 Day 24, task luyện riêng số 13, nên không trừ ngân sách sáu lô. Nếu nhóm đã mở box sáu lô ngoài phiên này, phải ghi bổ sung nhật ký và trừ vào phần dự phòng trước khi tiếp tục.

## 1. Giả thuyết (có thể bác bỏ bằng số)

Các giả thuyết áp dụng độc lập cho từng lô lo1–lo6; chưa quy lô nào mắc lỗi. Ngưỡng dưới đây được chọn trước T3, là ngưỡng sàng lọc để xác minh, không phải đáp án.

- H1 — L-Z ở Car: có lô lệch độ cao theo cùng chiều trên nhiều frame. Đo d = z − h/2 − ground_z. Nghi ngờ khi |median(d)| > 0,30 m, ít nhất 60% box lệch > 0,30 m cùng chiều và median(d) cách trung vị các lô còn lại > 0,20 m. Bác bỏ giả thuyết này nếu một trong ba điều kiện không đạt khi đủ mẫu; thiếu mẫu thì chưa kết luận.
- H2 — L-SIZE ở Car: có lô bị co hoặc giãn kích thước. Nghi ngờ khi median ít nhất một cạnh lệch > 15% so với tham chiếu Car 4,42 × 1,80 × 1,55 m, đồng thời cạnh đó lệch > 10% so với trung vị các lô còn lại và ≥ 60% box ra ngoài khoảng Bảng 4.3 ở cạnh đó. Bác bỏ khi một trong ba điều kiện không đạt khi đủ mẫu. Khác biệt đội xe thực tế vẫn phải xác minh.
- H3 — L-YAW ở Cyclist: có lô ngược hướng so với Car lân cận. Với mỗi Cyclist, chọn Car gần nhất trong bán kính ngang 8 m; đo tỷ lệ lệch yaw > 135°. Nghi ngờ khi tỷ lệ ≥ 60% và cao hơn trung vị các lô khác ≥ 20 điểm phần trăm. Bác bỏ khi một điều kiện không đạt khi đủ cặp. Đây chỉ là dấu hiệu: phải xem ảnh camera ở ít nhất 2 lượt mở khác nhau để xác nhận trước khi kết luận.
- H4 — L-XY ở Car: có lô lệch tâm theo một hướng. Đo vector từ tâm box đến trung vị XY của điểm trong box; nghi ngờ khi chuẩn vector trung vị > 0,30 m, ≥ 60% box có độ lệch theo hướng vector đó > 0,30 m và độ lệch này cao hơn trung vị các lô khác > 0,15 m. Bác bỏ khi một điều kiện không đạt khi đủ mẫu. Chỉ thấy một mặt vật do che khuất có thể gây lệch điểm, nên không sửa chỉ dựa trên chỉ số này.

## 2. Thống kê sẽ tính (script)

Số lượng có trước khi lập quy tắc:

| Lô | Frame | Car | Cyclist | Pedestrian | Truck | Bus | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|
| lo1 | 6 | 142 | 69 | 9 | 0 | 0 | 220 |
| lo2 | 6 | 82 | 34 | 14 | 11 | 4 | 145 |
| lo3 | 6 | 138 | 38 | 7 | 0 | 0 | 183 |
| lo4 | 6 | 135 | 30 | 5 | 0 | 0 | 170 |
| lo5 | 6 | 123 | 49 | 10 | 0 | 0 | 182 |
| lo6 | 6 | 128 | 59 | 5 | 0 | 0 | 192 |
| Tổng | 36 | 748 | 279 | 50 | 11 | 4 | 1092 |

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị dài, rộng, cao; tỷ lệ trong Bảng 4.3 | Từng class của từng lô | README và trung vị cùng class ở lô khác | H2 cho Car; class khác dùng Bảng 4.3 để sàng lọc, không áp kích thước Car |
| Trung vị đáy z − h/2; d so với ground_z | Từng class | Mặt đất cục bộ; đáy tham chiếu từng class; các lô khác | H1 cho Car; ghi cả số mẫu có ground_z hợp lệ |
| Vector lệch tâm tới trung vị điểm; số điểm/box | Từng class | Điểm LiDAR và lô khác | H4; chỉ dùng box có ≥ 20 điểm cho thống kê tâm |
| Tỷ lệ Cyclist lệch yaw > 135° với Car gần nhất trong 8 m | Cyclist | Các lô khác và camera | H3; không có hàng xóm hợp lệ thì loại khỏi mẫu số |
| Tỷ lệ box bị cảnh báo E1–E8 | Từng class/lô | Tỷ lệ trên các lô khác | Ghi tử số/mẫu số; không coi cờ tự động là lỗi đã xác minh |

Điều kiện đủ mẫu cho kết luận cấp class: ≥ 20 box hợp lệ trên ≥ 3 frame; H3 cần ≥ 20 cặp trên ≥ 3 frame. Mẫu thiếu ground_z/điểm/hàng xóm không được tính là box đạt. So sánh với lô khác chỉ dùng class đủ mẫu ở ≥ 3 lô đối chiếu. Chỉ số thiếu điều kiện phải báo chưa đủ bằng chứng, không tạo kết luận chắc chắn.

Bus, Truck và Pedestrian hiện ít mẫu; vẫn thống kê và ghi lỗi lẻ, không tự kết luận lỗi cả lô chỉ từ vài box. Mọi chỉ số luôn ghi số box, số frame và phạm vi khoảng cách; mẫu mở ưu tiên trong 50 m. Nếu khác biệt chỉ do thành phần khoảng cách hoặc vật bị che, ghi hạn chế trước khi kết luận.

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 3 | 8 |
| lo2 | 0 | 3 | 2 | 3 | 8 |
| lo3 | 0 | 3 | 2 | 1 | 6 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 1 | 6 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

Seed lấy mẫu: chuỗi `MinhMayMan-D25-plan-v1`. Khi cần một seed số, lấy số nguyên big-endian từ 8 byte đầu SHA256 UTF-8 của chuỗi; dùng random.Random(seed). Đây là seed rút mẫu của Day 25, không thay seed chọn frame Day 24.

- Sắp xếp lô, frame, rồi chỉ số box trong JSON gốc (đếm từ 1) trước khi lấy mẫu; lưu ID và seed để tái lập.
- Vòng 2 mỗi lô: 2 box thuộc nhóm cảnh báo có bằng chứng mạnh nhất, ưu tiên khác frame và vùng khoảng cách; cộng 1 box ngẫu nhiên chưa chọn làm đối chứng. Nếu không có cảnh báo thì chọn 3 box ngẫu nhiên, ưu tiên 3 frame khác nhau. Cùng mức cảnh báo thì phá hòa bằng thứ tự frame và chỉ số box.
- Nghi lỗi cả lô: dùng dự phòng để mở thêm tối đa 3 box khác, ưu tiên ít nhất 3 frame tổng cộng. Lo1 và lo2 được dự phòng ban đầu lớn hơn vì lo1 có nhiều box nhất, lo2 có nhiều class nhất; đây không phải suy đoán lô bị lỗi.
- Vòng 3: sau sửa mở ít nhất 2 box khác chưa dùng để chẩn đoán, ưu tiên 2 frame; chạy lại toàn bộ chỉ số. Lô không sửa dùng 2 lượt này kiểm đối chứng độc lập. Không tự tiêu hết phần xác minh cho vòng chẩn đoán.
- Có thể chuyển dự phòng giữa lô bằng dòng thay đổi có giờ và lý do trước khi mở; tổng ngân sách vẫn ≤ 40. Hết lượt mà chưa đủ bằng chứng thì Hold, không mở thêm ngoài ngân sách.
- Mỗi lần mở, kể cả mở lại, ghi một dòng opened=Y và reviewer=P1/P2/P3 trong audit_log.csv. Không tính 2 góc nhìn của cùng lần mở thành hai box; mở lại vào lượt khác là lượt mới. Kiểm camera yaw ở ít nhất 2 lượt box riêng. Chạy script không tốn lượt. QC T6 được ghi riêng, không tính 40 lượt này.

## 4. Khi nào dừng, khi nào kết luận

- Trước khi sửa cả lô: chỉ số đủ mẫu, lệch rõ so với lô khác, và cùng kiểu sai được xác minh ở ≥ 3 box thuộc ≥ 3 frame; yaw còn cần camera ≥ 2 lượt. Nếu chỉ số gợi ý nhưng trực quan mâu thuẫn, giữ cảnh báo là chưa xác minh và dùng dự phòng hoặc Hold.
- Chưa phát hiện lỗi cả lô khi các chỉ số đủ mẫu không vượt điều kiện đã lập và mẫu đối chứng không cho thấy cùng lỗi lặp; vẫn ghi lỗi lẻ và không gọi đây là đảm bảo sạch lỗi.
- Tham số sửa lấy từ số đo, không lấy số ví dụ trong README. Lưu bản thử vào local trước, ghi fix_log, so chỉ số trước/sau và mở ít nhất 2 box khác sau sửa. Xấu đi thì hoàn tác; không kết luận phép sửa đúng chỉ vì hết cờ.
- Kết luận cuối áp dụng cho bản sau sửa. Release nếu không còn lỗi cả lô theo bằng chứng và QC; Hold nếu thiếu bằng chứng/mẫu; Rework nếu lỗi cả lô còn tồn tại và nhóm chưa sửa được. Lệch phổ biến giống nhau giữa các lô cần báo cáo cho đội model và áp dụng quy tắc quyết định trong README.
- Dừng một nhánh khi giả thuyết đã bị bác bỏ bằng số và đối chứng, hoặc đã xác minh đủ rồi dành lượt cho kiểm sau sửa. Không đổi ngưỡng để khớp quan sát mà không ghi thay đổi.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

thay đổi 2026-12-11 23:26 +0700: Tạm dừng mở thêm box T4 vì không xác định tổng lượt thực tế; người thực hành báo đã xem nhiều và không nhớ số lượt. Không tăng ngân sách 40, không khẳng định còn lượt và không thay đổi ngưỡng đã lập. Xem audit_budget_note.md. Tiếp tục thống kê bằng script và báo cáo; xử lý ngân sách cần Coach hướng dẫn.

Mọi thay đổi sau commit/push kế hoạch phải thêm dòng `thay đổi hh:mm: nội dung vì lý do`, giữ nguyên bản gốc trong lịch sử Git.

## 6. Kiểm lại quy tắc và bằng chứng

Kế hoạch dùng tài liệu và số lượng nhãn; không dùng việc xem ảnh hay point cloud trong phiên lập kế hoạch làm bằng chứng kiểm định. Nhóm phải kiểm quy tắc bằng script, ví dụ số liệu và mẫu mở thật. Mọi nhận xét trực quan, quyết định lỗi và lượt opened=Y do người thực hiện xác nhận; không tạo nhật ký giả. Bản T1 dựng lại và bản đối chiếu tạm đã ghi rõ hạn chế trong prelabel_report.md.
