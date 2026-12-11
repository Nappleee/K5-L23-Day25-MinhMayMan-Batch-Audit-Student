# Ghi chú script · Nhóm MinhMayMan

## 1. Quy tắc và ngưỡng

Đã thay quy tắc đáy tham chiếu mẫu bằng bốn quy tắc H1–H4 theo `audit_plan.md`, không điều chỉnh ngưỡng sau khi thấy kết quả. Mỗi lô được đo trước; khi so sánh, loại chính lô đang xét và lấy trung vị của từng lô đối chiếu, không gộp để lô nhiều box lấn át lô nhỏ.

- `batch_rule_base` (H1, L-Z, Car): |trung vị đáy trừ mặt đất cục bộ| > 0,30 m; ≥ 60% mẫu lệch > 0,30 m cùng chiều; lệch trung vị lô khác > 0,20 m.
- `batch_rule_size` (H2, L-SIZE, Car): ít nhất một cạnh có trung vị lệch tham chiếu > 15%, lệch trung vị lô khác > 10%, và ≥ 60% box ngoài Bảng 4.3 trên chính cạnh đó.
- `batch_rule_yaw` (H3, L-YAW, Cyclist): chọn Car gần nhất trong 8 m ở cùng frame; tỷ lệ lệch yaw > 135° đạt ≥ 60% và vượt lô khác ≥ 20 điểm phần trăm. Cần người xác minh camera ở ≥ 2 lượt box riêng.
- `batch_rule_centroid` (H4, L-XY, Car): vector trung vị từ tâm box tới trung vị điểm trong box có chuẩn > 0,30 m; ≥ 60% vector điểm chiếu cùng hướng > 0,30 m; chuẩn vector trung vị vượt lô khác > 0,15 m. Chỉ dùng box có ≥ 20 điểm.

Mỗi metric cần ≥ 20 box/cặp hợp lệ trên ≥ 3 frame và ≥ 3 lô đối chiếu đủ mẫu. Dữ liệu thiếu được ghi `insufficient_evidence`, không suy thành đạt. Kết quả `L-NONE` nghĩa là chưa có quy tắc nào tạo cảnh báo, không phải quyết định Release.

`class_stats` giữ số box/frame, trung vị dài/rộng/cao, tỷ lệ trong bảng và ngoài từng cạnh, đáy tham chiếu, độ lệch mặt đất, vector tâm điểm, số cặp yaw, tử số/mẫu số cờ E. Các chỉ số này có cho mọi class hiện diện, kể cả ít mẫu. Quy tắc kết luận Car/Cyclist giữ đúng phạm vi đã lập ở T2.

Ba quy tắc từng box của starter được giữ: E2 lệch đáy > 0,30 m; E3 ngoài Bảng 4.3 mở rộng ±15%; E6 có < 5 điểm. E3 từng box khác tiêu chí ngoài bảng chính xác dùng cho H2. Mã E1/E4/E5/E7/E8 chưa có quy tắc từng box nên ghi count/rate=null và implemented=false; không diễn giải là không có lỗi. Cache kết quả điểm trong box và mặt đất để dùng lại giữa các quy tắc.

## 2. Kết quả chạy T3

Lệnh: `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv`.

Tổng dữ liệu có 1.092 box; trong bán kính ngang ≤ 50 m có **1.060 box** được đo. 32 box ngoài phạm vi không bị xóa khỏi dữ liệu. Có **516 dòng cờ**, thuộc **456 box khác nhau**; một box có thể có nhiều mã. Đây là cảnh báo, chưa phải số lỗi thật.

| Lô | Box ≤ 50 m | Kết quả sàng lọc | Bằng chứng chính |
|---|---:|---|---|
| lo1 | 219 | Chưa có cảnh báo cấp lô | Car lệch đáy–mặt đất trung vị +0,068 m |
| lo2 | 114 | Chưa có cảnh báo cấp lô | Car lệch đáy–mặt đất +0,079 m; centroid cần đối chứng trực quan |
| lo3 | 183 | Chưa có cảnh báo cấp lô | Car lệch đáy–mặt đất +0,049 m |
| lo4 | 170 | Nghi L-SIZE, cần xác minh | 135 Car: trung vị 3,540 × 1,486 × 1,274 m; tỷ lệ ngoài bảng ở l/w/h: 79,3% / 100% / 93,3% |
| lo5 | 182 | Chưa có cảnh báo cấp lô | Car lệch đáy–mặt đất +0,143 m |
| lo6 | 192 | Nghi L-Z, cần xác minh | 117 Car có mặt đất hợp lệ trên 6 frame; lệch trung vị +0,518 m, 90/117 (76,9%) lệch dương > 0,30 m; lô khác trung vị +0,079 m |

Lo4: các cạnh Car lệch tham chiếu khoảng −19,9%, −17,4%, −17,8%; lệch trung vị các lô khác khoảng −12,3%, −14,4%, −14,8%. Không tự suy tham số sửa chính xác từ kích thước xe tham chiếu.

Yaw chưa đủ điều kiện kết luận ở cả 6 lô: lo2/lo3/lo4 chỉ có 3/17/15 cặp hợp lệ; lo1/lo5/lo6 có 35/23/27 cặp nhưng chỉ còn 2 lô đối chiếu đủ mẫu. Không hạ ngưỡng mẫu để ép có cảnh báo.

Lo2 có độ lệch vector trung vị tâm điểm Car 0,564 m, nhưng chỉ 50,9% mẫu vượt 0,30 m cùng hướng (< 60%); H4 không kích hoạt. Đây là ví dụ phải đọc đủ các điều kiện, không kết luận L-XY chỉ từ trung vị lớn.

## 3. Cảnh báo nhầm và hạn chế

Chưa mở box sáu lô để xác minh trong T3, nên chưa có cảnh báo nào được xác nhận đúng hoặc nhầm. Chưa tính precision/recall. Nguy cơ cảnh báo nhầm: ước lượng mặt đất trên dốc/vật thấp; xe xa hoặc bị che có ít điểm; centroid lệch về phía nhìn thấy; hai xe gần nhau nhưng chạy ngược chiều; kích thước đội xe thực khác tham chiếu.

Script không xác minh được đầu xe từ ảnh, vật bị bỏ sót E5, class sai chỉ qua hình ảnh, hay occluded sai. Ngưỡng đủ mẫu có thể bỏ lọt lỗi thật ở class ít mẫu hoặc lô thiếu cặp yaw. Cần bù bằng mẫu đối chứng ngẫu nhiên, camera, các góc nhìn CVAT và QC T6. Không lấy một cảnh báo từng box làm bằng chứng cả lô.

## 4. Kiểm tra code và bước tiếp

Các ca số liệu tự tạo kiểm tra đủ mẫu, thiếu mẫu/mặt đất/hàng xóm, lệch chung giữa lô, ngưỡng nghiêm ngặt, hướng lệch và bốn loại cảnh báo. Bộ công cụ còn kiểm tra sửa nâng/hạ lô rồi chạy lại, flags CSV và đường dẫn --fixed. Dữ liệu VF không đưa vào test hay commit. Trên Windows, chạy test với PYTHONUTF8=1 để các tiến trình Python con dùng UTF-8.

Kết quả: `python -m pytest -q --basetemp local/pytest-t3-validation-20261211a` đạt **62 tests, 3 subtests**. Dùng thư mục tạm riêng vì lần chạy với thư mục tạm mặc định gặp lỗi quyền truy cập khi pytest dọn `pytest-current`. `python -m labkit --checkpoint script` đạt cấu trúc hồ sơ. Fixture kiểm tra công cụ được tăng lên 8 frame/24 Car để đáp ứng điều kiện ≥ 20 box đã chốt; không hạ ngưỡng code để khớp fixture cũ 12 Car.

T4 cần ưu tiên xác minh lo4 và lo6 nhưng vẫn khảo sát các lô còn lại theo ngân sách. Không thay đổi annotation, không sửa cả lô trong T3; số lượt mở box được tạo bởi thao tác T3: **0**. Ghi audit thực tế khi người kiểm mở box; sau sửa chạy lại với `--fixed ket-qua` và mở ít nhất 2 box khác.

AI hỗ trợ code và thống kê số nhãn/điểm; không xem ảnh hay point cloud bằng công cụ hội thoại. Người thực hành phải xác minh bằng CVAT; chưa có kết luận hình ảnh do AI tạo ra.
