# Tình trạng ngân sách kiểm định T4

Cập nhật 2026-12-11 23:26 +0700 (giờ Việt Nam).

Người thực hành cho biết không nhớ số lượt đã mở và đã xem khá nhiều box. Nhật ký hiện chỉ có 2 dòng opened=Y; đây là số lượt đã ghi, không phải tổng thực tế. Không dùng 40 − 2 để khẳng định còn ngân sách. Không suy số lượt từ số box đã sửa/xóa hoặc số lần Save. Chưa xác định có vượt 40 lượt hay không.

Đã dừng hướng dẫn mở thêm box T4. Chỉ tiếp tục đo bằng script, giữ bản thử và soạn báo cáo. Hai box dự kiến xác minh lo6 chưa được ghi là đã mở; không tự tạo dòng nhật ký cho lượt không biết.

Cần báo Coach tình trạng thiếu nhật ký và xin hướng dẫn xử lý trước khi tiếp tục mở ở T4. Không đổi các lượt T4 thành QC T6 và không tự đặt lại ngân sách. QC T6 là lượt riêng, phải chốt phiên bản nhãn trước khi rút mẫu và xem thật theo quy trình.

T4 chưa hoàn tất: ngân sách chưa đối soát, sửa thử lo6 chưa được xác minh trực quan trên ít nhất hai box khác, chưa đủ bằng chứng chốt sáu lô. Chưa có lock-d25 hoặc quyết định Release mới từ bước này.

Không ghi một tổng lượt ước đoán vào audit_log.csv. Hồ sơ này chỉ ghi sự thiếu hụt thông tin; không thay cho nhật ký chi tiết.

Lệnh tổng hợp phù hợp khi nhật ký thiếu: `python scripts/audit_report.py ket-qua/audit_log.csv --budget-unknown --json local/t4_budget_status.json`. Kết quả opened/budget_left=null, logged_opened chỉ là số dòng đã ghi. Các bảng theo lô/người cũng chỉ phản ánh phần đã ghi, không phải toàn bộ lịch sử.
