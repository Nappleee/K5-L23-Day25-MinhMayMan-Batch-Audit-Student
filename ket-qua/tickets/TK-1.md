# TK-1 · Box Car không có vật thật theo người kiểm

- **Mã:** TK-1
- **Batch:** lo4
- **Mức:** chinh (đề xuất, cần xác nhận)
- **Trạng thái:** mở, chờ Coach tiếp nhận
- **Kiểu:** E6
- **Hiện tượng:** Người thực hành xác nhận không có Car thật tại box pp_id=949 và chủ ý xóa.
- **Bằng chứng:** audit_log.csv, dòng có frame s05f09 và box_id=p1; xác nhận của người dùng trong phiên hướng dẫn. Chưa có lượt kiểm ảnh độc lập được ghi nhận. Snapshot xuất sau sửa không còn pp_id=949.
- **Ví dụ:** s05f09, p1 trong JSON gốc, pp_id=949; kích thước gốc 2,4305 × 1,4582 × 1,2509 m.
- **Tác động:** 1 box được người kiểm xác nhận; chưa suy thành lỗi cả lô. Không gán mọi box ít điểm là box ma.
- **Đề nghị:** Đội model/quy trình truy nguyên trường hợp false positive; xem khoảng cách và che khuất khi đánh giá ngưỡng, không tự xóa theo điểm ít.
- **Đã làm:** Xóa trong CVAT lo4; bản xuất local/t4_lo4_manual_5.json giữ kết quả. Chưa có lo4_fixed.json final ở ket-qua, chưa QC cuối.

