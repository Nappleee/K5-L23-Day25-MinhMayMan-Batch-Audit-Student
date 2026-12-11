# TK-4 · Nghi Car lo4 bị co kích thước

- **Mã:** TK-4
- **Batch:** lo4
- **Mức:** chinh (đề xuất nếu xác minh đúng)
- **Trạng thái:** mở, cần thêm bằng chứng
- **Kiểu:** L-SIZE (nghi vấn)
- **Hiện tượng:** 135 Car gốc trên 6 frame có kích thước trung vị 3,5398 × 1,4863 × 1,2741 m; ngoài Bảng 4.3 theo dài/rộng/cao là 79,3%/100%/93,3%.
- **Bằng chứng:** batch_report.json, class_stats.Car và batch_rule_size của lo4; số liệu trước sửa tay. Chưa chứng minh mọi box đều bị cùng phép co.
- **Ví dụ:** s02f06, p20 trong JSON gốc, pp_id=625 có cờ E2/E3 lúc chọn mẫu. Phải dùng pp_id để nối bản mới do xóa box làm thay đổi p<n>. pp_id=185 cùng frame vẫn có E3 ở bản xuất mới, nhưng người dùng xác nhận đã ôm đúng vật; cần giữ phản chứng này.
- **Tác động:** 135 Car thuộc nhóm được đo, không có nghĩa 135 lỗi đã xác nhận. Các ca 949 bị xóa và 823 đổi Truck cho thấy có lỗi lẻ/class lẫn trong tập Car.
- **Đề nghị:** Kiểm hệ số scale, đơn vị kích thước và phân lớp. Tách box sai class/box ma khỏi đánh giá; không kéo mọi xe tới kích thước tham chiếu.
- **Đã làm:** Người thực hành sửa một số box lo4, đã lưu snapshot local/t4_lo4_manual_5.json. Chưa áp phép scale cả lô; chưa có đủ xác minh cùng lỗi trên ít nhất ba frame và chưa QC cuối.
