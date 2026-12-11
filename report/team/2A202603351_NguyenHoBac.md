# Báo cáo cá nhân · Nguyễn Hồ Bắc

MSSV: 2A202603351. Vai: P1. Nhóm: MinhMayMan. Trọng tâm: Quyết định và mã lỗi.

Báo cáo phân tích theo phân công của bài tập và bằng chứng chung trong repo; không bổ sung lời xác nhận rằng thành viên đã thực hiện những lượt xem chưa có nhật ký. QC hiện có 20 dòng mang mã vai P1. Đây là phân công của bài tập, chưa chứng nhận đủ 20 lượt kiểm độc lập thực tế.

## Phân tích theo chặng

| Phần | Kết luận | Dấu hiệu có trong hồ sơ | Việc cần xác minh |
| --- | --- | --- | --- |
| T1 | Cost không thấy sửa vượt ngưỡng, chưa khẳng định đúng | 19 giữ, công 0; so tham chiếu tạm còn 4 cặp, công 2,0 | Chấp nhận nguồn pre-label/bản v1 |
| Vòng 1: lo1, lo2 | Đọc đủ điều kiện và evidence trước kết luận | Lo4 L-SIZE, lo6 L-Z; lo1/2/3/5 L-NONE | Xem đối chứng, không coi L-NONE là Release |
| Vòng 2: lo5, lo6 | Giữ snapshot, không tự áp bản thử chưa xác minh | Lo4 156 box, lo6 191 box trên đĩa | Đối soát task và nhật ký |
| Vòng 3: lo3, lo4 | Chưa đủ xác minh độc lập sau sửa | Hai box xác minh thử lo6 chưa có lượt ghi mới | Ít nhất hai box khác sau sửa, sau xử lý ngân sách |
| Cảnh báo có thể nhầm | E6 ít điểm chưa chứng minh box ma | Xe xa/bị che cũng có <5 điểm | Camera trên đúng phiên bản |
| Ca cần sửa thay vì giữ | Lo4/823 gán Car nhưng vật thật là Truck theo xác nhận có sẵn | Đã đổi class/hình học trong fix_log.csv | Không nhận đây là lượt mở mới của P1 |

## Điều cần lưu ý khi quyết định

Không chọn Rework chỉ vì bản gốc từng hỏng; áp quyết định lên bản sau sửa và đọc đủ evidence. Hai ca 949/823 có xác nhận của người thực hành, nhưng không suy ra nguồn gốc mọi lỗi của lô.

Giữ Hold sáu lô. Lo4 sau sửa còn 121 Car với kích thước trung vị 3,5796 × 1,4972 × 1,2805 m. Lo6 còn lệch ground +0,5172 m trên 116 Car nhưng bản live chưa khớp snapshot. Root_cause cho việc giữ lô là quy trình, không mặc định lỗi model. Chưa có phản biện/đáp án Coach để nhận là đã đổi quyết định sau T7.

## Exit ticket

### 1. Lỗi cả lô khác lỗi một box thế nào?

Lỗi một box có thể là class sai, box ma hoặc hình học sai lẻ. Lỗi cả lô lặp theo class trên nhiều frame và lệch rõ so với các lô khác. Ví dụ L-SIZE lo4: 121 Car sau sửa có trung vị 3,5796 × 1,4972 × 1,2805 m, nhỏ hơn tham chiếu 4,42 × 1,80 × 1,55 m. Người khác kiểm lại evidence.class_stats.Car trong batch_report_sau_sua.json và các ví dụ s03f52/pp_id=31, s03f52/pp_id=638, s05f09/pp_id=674 trong báo cáo nhóm. Đây là cảnh báo mạnh cần xác minh, không suy từ một box nhỏ thành lỗi toàn lô.

### 2. Bằng chứng nào để giữ hay hoàn tác phép sửa?

So cùng tập box, đếm cả cải thiện lẫn xấu đi và xác minh ít nhất hai box khác sau sửa. Thử hạ chọn lọc 89 Car lo6 làm E2 90/116 xuống 17/116; hai frame không fit có 26/38 xuống 4/38. Tuy vậy dùng chung estimator và frame đã được thử nhiều lần có thể lạc quan. Thử dịch toàn Car làm 20/116 box tăng lệch và phát sinh 13 E2. Chưa có hai lượt xác minh độc lập nên chưa giữ bản thử vào final; nếu bản mới làm lỗi tăng thì hoàn tác về snapshot trước rồi xét lại.

### 3. Nếu sau sửa chỉ còn 7 box QC đủ điều kiện?

Chọn Hold, xem hết 7 box, để công cụ bù mẫu từ lô khác cho đủ 60 khi còn đủ tổng. Ghi qc_shortfall mô tả số box còn lại trong mục lô của diagnosis.json và giải thích trong decision.md. Giữ Hold đến nộp. Thiếu lượt review của người xem không phải trường hợp qc_shortfall.

Nguồn: ket-qua/decision.md, script_note.md, audit_budget_note.md, fix_log.csv và model_defect_report.md.
