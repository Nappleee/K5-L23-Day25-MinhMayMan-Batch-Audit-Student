# Báo cáo lỗi model · Nhóm MinhMayMan

**Trạng thái: bản dự thảo T5; chưa có QC cuối, chưa kết luận cả sáu lô.**

## 1. Tóm tắt

T3 phát hiện nghi L-SIZE ở Car lo4 và L-Z ở Car lo6. Người thực hành xác nhận pp_id=949 lo4 không có Car thật và xóa; xác nhận pp_id=823 lo4 là Truck rồi sửa class/hình học. Đây là xác nhận do người thực hành cung cấp; chưa có lượt kiểm độc lập được ghi nhận. Chưa đủ bằng chứng phân biệt nguyên nhân model và biến đổi/nhập dữ liệu.

Ngân sách thực tế chưa xác định; đã dừng mở thêm T4 và ghi audit_budget_note.md. Các bản height_trial/height_flag_trial vẫn là thử nghiệm trong local, chưa là bản final hay cập nhật CVAT.

## 2. Cờ theo class × khoảng cách × lô

Bảng dùng pre-label gốc và flags.csv của T3. Mỗi ô là **số box có ít nhất một cờ / tổng box trong khoảng**; không phải số lỗi thật hoặc precision. Bán kính ngang ≤ 50 m; khoảng [0,15), [15,30), [30,50]. Một box nhiều cờ chỉ đếm một lần. Không trộn bản sửa tay vào số liệu gốc.

| Lô | Class | <15 m | 15–30 m | 30–50 m |
|---|---|---:|---:|---:|
| lo1 | Car | 10/29 | 22/55 | 24/57 |
| lo1 | Cyclist | 7/9 | 23/35 | 8/25 |
| lo1 | Pedestrian | 0/1 | 2/3 | 4/5 |
| lo2 | Bus | 0/0 | 0/0 | 1/2 |
| lo2 | Car | 1/17 | 3/17 | 4/27 |
| lo2 | Cyclist | 0/3 | 5/16 | 4/11 |
| lo2 | Pedestrian | 1/3 | 0/5 | 1/5 |
| lo2 | Truck | 0/3 | 1/3 | 0/2 |
| lo3 | Car | 4/31 | 6/43 | 23/64 |
| lo3 | Cyclist | 4/9 | 5/15 | 6/14 |
| lo3 | Pedestrian | 0/0 | 1/3 | 2/4 |
| lo4 | Car | 17/28 | 24/51 | 24/56 |
| lo4 | Cyclist | 3/4 | 10/16 | 1/10 |
| lo4 | Pedestrian | 0/0 | 0/2 | 2/3 |
| lo5 | Car | 8/29 | 17/36 | 16/58 |
| lo5 | Cyclist | 3/4 | 9/24 | 6/21 |
| lo5 | Pedestrian | 2/2 | 3/6 | 2/2 |
| lo6 | Car | 29/32 | 32/51 | 32/45 |
| lo6 | Cyclist | 9/9 | 25/31 | 6/19 |
| lo6 | Pedestrian | 0/0 | 2/3 | 2/2 |

## 3. Nguyên nhân gốc

| Lô / ca | Giả thuyết nguyên nhân | Bằng chứng và giới hạn |
|---|---|---|
| lo4, 949 / 823 | model hoặc quy trình (chưa phân biệt) | Xóa box ma / đổi Car sang Truck theo người thực hành; chưa truy được nơi phát sinh |
| lo4, L-SIZE | model hoặc quy trình scale (chưa xác minh) | 135 Car gốc, trung vị 3,540 × 1,486 × 1,274 m; chưa xác minh đủ mẫu có cùng lỗi |
| lo6, L-Z | model hoặc quy trình tọa độ z (chưa xác minh) | Car gốc lệch mặt đất trung vị +0,518 m; chưa loại trừ sai ước lượng mặt đất |
| Các lô khác | Chưa xác định | Chưa có kiểm định trực quan/QC đủ để chốt |

Không dùng các giả thuyết trên làm root_cause đã xác nhận trong diagnosis.json.

## 4. Phép sửa thử và kết quả

Lo6: bản thử hạ riêng 89 Car có ground hợp lệ, lệch dương >0,30 m trong 50 m, mức hạ 0,55398 m; mức hạ tính từ trung bình 63 mẫu trên bốn frame rồi trừ mức lệch tham chiếu 5 lô khác. Không xóa thêm box. Trên 116 Car có ground: E2 90→17; trong hai frame không dùng để fit: E2 26/38→4/38. Các chỉ số dùng cùng bộ ước lượng ground để chọn và đánh giá, nên có thể lạc quan; hai frame đã được dùng trong nhiều thử nghiệm, không còn là phép kiểm định độc lập mới.

Kết quả toàn-Car trước đó: dịch −0,42893 m làm 20/116 Car tăng lệch tuyệt đối, phát sinh 13 E2. Vì vậy không áp đồng loạt và không chọn phép sửa chỉ vì tổng số cờ giảm. Chưa có lượt xác minh trực quan bản thử sau sửa, chưa chốt final_file.

## 5. So với Day 24

T1 dùng frame s01f06 với pre-label dựng từ r0 và bản v1 đối chiếu tạm; nguồn vẫn cần Coach chấp nhận. Không dùng phép đo hồi cứu này để khẳng định chất lượng PointPillars mới. Các kiểu lỗi độ cao/kích thước/class xuất hiện ở cả quy trình kiểm nhãn, nhưng chưa đủ dữ liệu để so tỷ lệ model giữa hai ngày.

## 6. Chưa kiểm và việc còn thiếu

- Chưa đối soát được tổng lượt T4 và các lượt mở lại; nhật ký thiếu không thể bù bằng dữ liệu sửa.
- Chưa xác minh độc lập bản hạ Car lo6; không áp cho Cyclist/Pedestrian và class khác.
- Các cờ lo1/lo2/lo3/lo5 chưa đủ bằng chứng để chốt sạch lỗi; yaw thiếu cặp/lô đối chiếu theo kế hoạch.
- Chưa QC ≥60 box, ≥8 mỗi lô trên bản final, chưa chốt quyết định sáu lô.
- Mức nghiêm trọng của các phiếu là đề xuất cần Coach/người kiểm xác nhận; không bịa số phút sửa hoặc lượt mở.

Phiếu: TK-1 E6 lo4; TK-2 E4 lo4; TK-3 nghi L-Z lo6; TK-4 nghi L-SIZE lo4.
