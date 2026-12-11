# TK-3 · Nghi lệch độ cao Car lo6

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** chinh (đề xuất nếu xác minh đúng)
- **Trạng thái:** mở, cần thêm bằng chứng trực quan
- **Kiểu:** L-Z (nghi vấn)
- **Hiện tượng:** Trong bản gốc, 117 Car có ground hợp lệ trên 6 frame lệch đáy trung vị +0,518 m; 90/117 lệch dương >0,30 m.
- **Bằng chứng:** batch_report.json, evidence.class_stats.Car.ground của lo6; script_note.md. Đây là số đo bằng ground ước lượng, không phải mặt đất chuẩn.
- **Ví dụ:** s03f57, p39 trong JSON gốc, pp_id=489 có E2; chưa ghi là đã xác minh trực quan. pp_id=348 đã bị người dùng xóa nhưng chưa rõ lý do, không dùng nó làm ví dụ box ma đã xác nhận.
- **Tác động:** Nghi lỗi lặp trên Car; số cờ chưa phải số lỗi thật. Không kết luận Cyclist/Pedestrian đã đúng khi Car hết cờ.
- **Đề nghị:** Truy quy ước tâm/đáy box, đơn vị và phép đổi tọa độ z; kiểm ground estimator, dốc và class trước khi kết luận model/quy trình.
- **Đã làm:** Bản nháp local/height-flag-trial-1/mean/lo6_fixed.json hạ 89 Car lệch dương >0,30 m xuống 0,55398 m. E2 Car 90→17 trên 116 mẫu ground hợp lệ; hai frame không dùng để fit 26/38→4/38. Chưa đẩy bản thử lên CVAT, chưa chốt final và chưa xác minh hai box khác sau sửa. Không xóa thêm box.
- **Giới hạn:** Cùng ground estimator dùng để chọn mẫu và đo kết quả; đã thử nhiều phương án trên cùng hai frame nên kết quả mang tính thăm dò. Ngân sách T4 chưa xác định, không mở thêm để xác minh khi chưa xử lý với Coach.

