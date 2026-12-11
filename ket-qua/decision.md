# Quyết định cho 6 lô · MinhMayMan

Seed QC: `random.seed("MinhMayMan")`.

Lệnh rút mẫu: `python scripts/qc_sample.py draw data --group MinhMayMan --fixed ket-qua --out ket-qua/qc.csv`.

Mẫu hiện tại có 60 dòng, lo1–lo6 lần lượt 10, 9, 10, 10, 10, 11 box, đều trong 50 m, không trùng danh tính và khớp SHA256 của nguồn trên đĩa. P1/P2/P3 là ba vai của bài tập, mỗi vai 20 dòng. Các mã vai thể hiện phân công trong bài tập. Một phần đánh giá còn sơ bộ, chưa được xác nhận bằng lượt kiểm độc lập; bảng dưới đây không phải độ chính xác thực tế của model.

| Lô | Sau sửa | QC n | Chính | Nặng | Mã chính lặp nhiều nhất | Quyết định |
| --- | --- | ---: | ---: | ---: | --- | --- |
| lo1 | L-NONE | 10 | 7 | 0 | E6 6/10 | Hold |
| lo2 | L-NONE | 9 | 1 | 0 | E4 1/9 | Hold |
| lo3 | L-NONE | 10 | 6 | 0 | E6 3/10 | Hold |
| lo4 | L-SIZE | 10 | 10 | 0 | E3 10/10 | Hold |
| lo5 | L-NONE | 10 | 7 | 0 | E6 6/10 | Hold |
| lo6 | L-Z | 11 | 9 | 0 | E6 5/11 | Hold |

## Lý do cho từng lô

- **lo1:** Chưa có cảnh báo cấp lô, nhưng QC bài tập lặp E6 6/10 và có mâu thuẫn pp_id=615. Chưa xác nhận camera/class và nguyên nhân nên giữ Hold.

- **lo2:** Không có cảnh báo cấp lô; QC bài tập có 1 E4/9. Centroid Car 0,564 m nhưng chỉ 50,9% cùng hướng, chưa đạt H4. Chưa đủ xác minh độc lập cho Release.

- **lo3:** Không có cảnh báo cấp lô; QC bài tập có E6 3/10 và E2 3/10. Mỗi mã đúng 30%, chưa vượt ngưỡng >30%, nhưng camera còn chưa xác minh nên Hold.

- **lo4:** Sau sửa tay vẫn L-SIZE ở 121 Car; trung vị 3,5796 × 1,4972 × 1,2805 m. QC bài tập E3 10/10. Chưa xác minh đủ ba frame và còn nhãn sai class/box ma lẫn trong tập Car nên chưa chốt nguyên nhân lỗi cả lô.

- **lo5:** Không có cảnh báo cấp lô; QC bài tập E6 6/10, có vật bị che và camera chưa xác minh. Không suy Rework từ tỷ lệ chưa được xác minh.

- **lo6:** Snapshot 191 box khác kiểm tra live cũ 180 box; pp_id=354 có roll/pitch chưa xuất được. Snapshot còn L-Z: 116 Car có ground, lệch trung vị +0,5172 m. Chưa thể Release hoặc chốt lỗi phiên bản live.

## Luật quyết định và nguyên nhân gốc

Giữ luật README: thiếu hoặc mơ hồ bằng chứng thì Hold. Kết quả summary có thể gợi ý Release/Rework theo tỷ lệ mã lặp, nhưng nhóm không dùng tỷ lệ chưa được xác minh để khẳng định chất lượng thực tế. Riêng lo4/lo6 có cảnh báo định lượng rõ, song bản live và xác minh độc lập còn thiếu. Root_cause của quyết định Hold là `quy trình`: thiếu xác minh, đối soát phiên bản và nhật ký; chưa phân định model/nhãn/cảm biến gây ra hình học bất thường.

Không khai `qc_shortfall`: cả sáu lô có đủ box đủ điều kiện trên đĩa, vấn đề nằm ở kiểm chứng chứ không phải thiếu box vật lý. `opened=null` trong diagnosis.json thể hiện chưa biết tổng lượt thực tế, không đồng nghĩa 0. Không tự chuyển bản thử hạ 89 Car lo6 thành bản cuối. final_file chỉ định đúng snapshot dùng để rút mẫu, riêng lo6 vẫn Hold vì khác live.

## Phản biện và mốc khóa

Chưa có đáp án Coach hoặc phiên phản biện được ghi nhận. Không tạo verdict_revised.json khi chưa có đổi quyết định sau phản biện. Các quyết định này là kết luận thận trọng từ hồ sơ hiện có, không tái dựng giờ khóa 17:25 của buổi học.
