# TK-2 · Xe tải bị gán Car

- **Mã:** TK-2
- **Batch:** lo4
- **Mức:** chinh (đề xuất, cần xác nhận)
- **Trạng thái:** mở, chờ Coach tiếp nhận
- **Kiểu:** E4
- **Hiện tượng:** Người thực hành xác nhận pp_id=823 là Truck, đổi từ Car và chỉnh hình học.
- **Bằng chứng:** audit_log.csv dòng s04f07/p22 và xác nhận trực quan của người dùng; chưa có lượt kiểm ảnh độc lập được ghi nhận. Snapshot local/t4_lo4_manual_3.json: class Truck; bản xuất mới hơn local/t4_lo4_manual_5.json vẫn có Truck này.
- **Ví dụ:** s04f07, p22 trong JSON gốc, pp_id=823. Gốc Car: 2,8543 × 1,4247 × 1,3158 m. Lần sửa đầu thành Truck: 6,0424 × 2,6596 × 2,7996 m; những chỉnh tiếp theo phải tra bản mới nhất, không dùng số cũ như nhãn final.
- **Tác động:** 1 box sai class được người kiểm xác nhận; không suy các Car nhỏ khác đều là Truck.
- **Đề nghị:** Kiểm lỗi phân lớp Car/Truck và việc nhập class/kích thước; đối chiếu trực quan thay vì đổi class để vượt ngưỡng kích thước.
- **Đã làm:** Sửa trong CVAT. Script sau lần sửa đầu không còn E2/E3/E6 cho box này, nhưng chưa có kiểm tra độc lập sau sửa và chưa QC cuối.

