# Báo cáo nhóm · Day 25 · MinhMayMan

Lớp theo TEAM: K5-L2. Thành viên: Nguyễn Hồ Bắc (P1), Nguyễn Nhật Minh (P2), Đinh Hữu Thái An (P3). MSSV và phân công ở [TEAM.md](../../TEAM.md). Báo cáo hoàn thiện ngày 12/12/2026 cho bài tập tự tạo theo bối cảnh người dùng xác nhận.

## Kết luận

Giữ **Hold cả sáu lô** vì bằng chứng chưa đủ để Release hoặc khẳng định Rework trên đúng bản cuối. Script phát hiện lo4 L-SIZE và lo6 L-Z. Các lô khác không có cờ cấp lô theo ngưỡng đã lập, nhưng điều đó không chứng minh nhãn đúng. Quyết định và nguyên nhân gốc cho từng lô ở [decision.md](../../ket-qua/decision.md) và [diagnosis.json](../../ket-qua/diagnosis.json).

## T1 · Công sửa và nguồn tham chiếu

Frame s01f06 có 19 box. Lần lưu thứ hai thay đổi tâm ở bốn box khoảng 6,27/7,22/11,01/7,55 cm, đều dưới ngưỡng cost 30 cm nên pre-label → final vẫn đếm giữ 19, sửa/xóa/thêm 0, công 0. So final với bản tham chiếu tạm còn bốn cặp vượt ngưỡng, công 2,0. Nguồn pre-label dựng lại và bản Day 24 v1 tạm chưa được Coach xác nhận, vì vậy không kết luận model mới đạt 100% hay tiết kiệm thực tế 100%. Xem [prelabel_report.md](../../ket-qua/prelabel_report.md).

## T2–T3 · Kế hoạch và đo cả lô

Kế hoạch có bốn giả thuyết H1–H4 cho độ cao, kích thước, yaw và tâm. Mỗi chỉ số cần ít nhất 20 box/cặp, ba frame và ba lô đối chiếu đủ mẫu. Gói gốc có 1.092 box, 1.060 trong 50 m. Script xuất 516 dòng cờ thuộc 456 box. Kế hoạch lập sau hạn, không khẳng định push đúng giờ.

| Lô | Car gốc / sau | Trung vị L × W × H sau (m) | Đáy–ground sau (m) | Cờ sau |
| --- | ---: | --- | ---: | --- |
| lo1 | 141 / 141 | 4.038 × 1.728 × 1.488 | +0.068 | L-NONE |
| lo2 | 61 / 61 | 4.386 × 1.827 × 1.559 | +0.079 | L-NONE |
| lo3 | 138 / 138 | 4.019 × 1.737 × 1.495 | +0.049 | L-NONE |
| lo4 | 135 / 121 | 3.580 × 1.497 × 1.280 | +0.082 | L-SIZE |
| lo5 | 123 / 123 | 4.116 × 1.741 × 1.504 | +0.143 | L-NONE |
| lo6 | 128 / 127 | 3.981 × 1.722 × 1.495 | +0.517 | L-Z |

Car lo4 sau sửa tay vẫn nhỏ rõ so với tham chiếu 4,42 × 1,80 × 1,55 m. Lo6 vẫn lệch độ cao rõ hơn các lô còn lại. Các số đo lấy từ batch_report.json và batch_report_sau_sua.json, cùng phạm vi trong 50 m. Script chưa kiểm E1/E4/E5/E7/E8 từng box; null trong báo cáo không đồng nghĩa không có lỗi. Lo2 centroid 0,564 m nhưng chỉ 50,9% cùng hướng, dưới H4 60%, nên không gán L-XY. Yaw thiếu đối chiếu hoặc cặp ở các lô, không hạ ngưỡng để ép kết luận.

## T4 · Sửa, xác minh và ngân sách

Nhật ký có hai dòng opened=Y, đều lo4/P1. Đây là lượt đã ghi, không phải tổng lượt thực tế. Người thực hành đã báo xem nhiều nhưng không nhớ tổng. Không tính còn 38 lượt, không bổ sung lịch sử đoán, không đổi T4 thành T6. Ngân sách kế hoạch 40, ngân sách thực tế và mức vượt chưa xác định.

Hai ca có xác nhận: pp_id=949 lo4/s05f09 bị xóa vì không có Car thật; pp_id=823 lo4/s04f07 đổi Car sang Truck và sửa hình học. Bản final trên đĩa là lo4_fixed.json (156 box), lo6_fixed.json (191 box), các lô khác giữ gốc. Chưa xác minh độc lập ít nhất hai box khác sau sửa.

Bản thử local lo6 hạ 89 Car dz=-0,55398 m làm E2 90/116 → 17/116, hai frame không dùng fit 26/38 → 4/38. Các frame đã tham gia nhiều thử nghiệm, kết quả chỉ thăm dò. Thử dịch toàn Car từng làm 20/116 box tăng lệch, phát sinh 13 E2. Không giữ phép sửa chỉ vì tổng cờ giảm; bản thử không được áp vào file cuối. Nguồn: fix_log.csv, audit_budget_note.md và model_defect_report.md.

## T5 · Phiếu lỗi

TK-1 ghi box ma 949, TK-2 ghi sai class 823, TK-3 nghi L-Z lo6, TK-4 nghi L-SIZE lo4. Bảng class × khoảng cách × lô trong model_defect_report.md đếm cờ/tổng box, không phải precision. So Day 24, hai điểm cần chú ý là sai class/box ma và lệch hình học còn lại sau chỉnh tâm nhỏ; chưa có số so sánh tỷ lệ model đủ tin cậy giữa hai ngày.

## T6 · QC và quyết định

| Lô | Sau sửa | QC n | Chính | Nặng | Mã chính lặp nhiều nhất | Quyết định |
| --- | --- | ---: | ---: | ---: | --- | --- |
| lo1 | L-NONE | 10 | 7 | 0 | E6 6/10 | Hold |
| lo2 | L-NONE | 9 | 1 | 0 | E4 1/9 | Hold |
| lo3 | L-NONE | 10 | 6 | 0 | E6 3/10 | Hold |
| lo4 | L-SIZE | 10 | 10 | 0 | E3 10/10 | Hold |
| lo5 | L-NONE | 10 | 7 | 0 | E6 6/10 | Hold |
| lo6 | L-Z | 11 | 9 | 0 | E6 5/11 | Hold |

Seed MinhMayMan. Tệp qc.csv đủ danh tính/SHA256 theo bản trên đĩa, ba vai mỗi vai 20 dòng. Các mã vai thể hiện phân công trong bài tập, chưa chứng nhận ba người đã hoàn thành các lượt kiểm độc lập. Một phần đánh giá còn sơ bộ. Bản dựng của 60 dòng gồm 11 dòng lo6 thuộc snapshot khác live. Phép chiếu camera còn chưa xác minh và không thể hiện mũi hướng yaw, nên chưa công nhận mọi OK là nhãn đúng.

Ba ví dụ lo4 có kích thước nhỏ: s03f52/pp_id=31 (3,5509 × 1,5454 × 1,2815), s03f52/638 (3,7318 × 1,6295 × 1,2264), s05f09/674 (4,0292 × 1,5280 × 1,2223 m). Lo1/615 có mâu thuẫn giữa nhận xét box ma và crop xe thật, cần xem trực tiếp.

## T7–T8 · Phản biện và điều bỏ sót

Chưa có đáp án Coach hoặc phản biện thực tế; không viết kết quả giả cho sự kiện này. Giữ sáu quyết định Hold vì không có bằng chứng mới đủ mạnh. Slide 4 ghi điều bỏ sót: phải chốt phiên bản trước rút QC, lưu lượt mở ngay lúc xem và không đồng nhất giảm cờ với sửa đúng.

Bốn câu hỏi để phản biện, kèm câu trả lời từ hồ sơ:

1. Hai dòng audit có chứng minh còn 38 lượt không? Không, tổng thực tế chưa biết.
2. Vì sao chưa áp thử lo6 dù E2 giảm 90→17? Chưa có hai box xác minh độc lập và dùng chung estimator chọn/đánh giá.
3. Lo4 còn L-SIZE sau sửa không? Có, 121 Car trong 50 m còn trung vị 3,580 × 1,497 × 1,281 m.
4. Vì sao không lấy summary để Release lo2/lo3? Kết quả QC còn sơ bộ và camera chưa xác minh; thiếu bằng chứng nên Hold.

## Bài học

Cờ tự động giúp chọn nơi xem. Kết luận chất lượng cần nối đúng phiên bản nhãn, bằng chứng trực quan và nhật ký. Các báo cáo cá nhân trình bày phân tích theo vai và trả lời đủ ba exit ticket; không dùng chúng để bổ sung những lượt opened chưa được ghi nhận.

## Tự soát gói nộp

- Bộ kiểm định `python -m labkit --checkpoint lock`: đã đạt cấu trúc hồ sơ trong lần kiểm trước; cần chạy lại trên phần stage hiện tại.
- Bộ kiểm định `python -m labkit --checkpoint submit`: chỉ hoàn tất khi đã có tag lock-d25 hợp lệ và nội dung stage khớp mốc khóa.
- Kiểm tra hồi quy: 68 tests và 3 subtests đạt.
- present.pdf: 5 trang, đã trích xuất chữ và xem bản render từng trang, không chứa camera/LiDAR gốc.
- Các commit/tag chuẩn bị trước đã được gỡ theo yêu cầu người thực hành tự commit. Cần tự tạo mốc lock-d25 và submit-d25 theo SUBMISSION.md, không tái dựng thời điểm lịch sử của buổi học.
- Trạng thái commit hiện tại lấy từ Git; thay đổi rà soát cuối chỉ được stage để người thực hành tự commit. Không khẳng định đúng hạn nộp lịch lớp.
- Các kiểm tra trên xác nhận cấu trúc và tính nhất quán hồ sơ, không thay cho xác minh thực tế còn thiếu đã nêu ở phần kết luận.
