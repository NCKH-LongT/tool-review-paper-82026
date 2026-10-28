# Review có bằng chứng và kế hoạch sửa

## Đối chiếu staging với file review-baibao-1.md

Đối chiếu mã nguồn/spec tại commit 4bc62fcf6f7fbc01a9645a6a66ae5cb0d78f3d10; không đọc database triển khai nên không khẳng định admin chưa tự tạo loại tương tự.

| Nhóm từ file nguồn | Đã có | Bổ sung |
|---|---|---|
| Nguyên tắc đúng mức bằng chứng | Canonical spec và build_review_request yêu cầu Claim → Evidence → Assessment, không bịa dữ liệu | Bốn mức claim và câu sửa tương ứng trong rubric mới |
| P1–P11 | Conference schema có tám điểm 1–5, đánh giá phương pháp/thực nghiệm/tái lập | Rubric riêng từng phần, chuẩn hóa tổng 101 về 100, đạo đức độc lập |
| R1–R7 | Spec có đánh giá writing/references | CARS, framing, hedging, cấu trúc và bảng điểm riêng /17 |
| A1–A4 | Đã có claims.json và kiểm tra overclaim | Bảng claim–evidence, workflow ứng dụng và nhận xét văn phong không suy đoán AI |
| Quyết định | Hội nghị có năm nhãn cố định | Mức sẵn sàng sửa bài riêng, điểm không tự quyết định nhận/từ chối |
| Lưu và phiên bản | Custom Markdown, snapshot khi nhận job, phí và hoàn phí | Tận dụng nguyên luồng, thêm template mặc định qua migration một lần |

## Quy trình sử dụng

1. Xác định loại bài và venue nếu có. Bắt đầu bằng review toàn văn, balanced; strictness không thay thế bằng chứng.
2. Chọn Review hội nghị cho phiếu TPC hoặc Review bài báo ứng dụng cho rubric theo phần. Các loại dùng thang khác nhau, không so trực tiếp điểm.
3. Ưu tiên lỗi critical/high: thiết kế nghiên cứu, leakage, so sánh không công bằng, claim không được hỗ trợ. Phân biệt lỗi xác nhận, rủi ro, thông tin thiếu và gợi ý.
4. Lập danh sách sửa có vị trí, ảnh hưởng, hành động và tiêu chí hoàn thành. Không xem gợi ý viết lại là thực nghiệm đã thực hiện.
5. Dùng góp ý sửa bài theo mục sau khi chốt vấn đề khoa học; đọc giới hạn phạm vi nếu công cụ chỉ dùng đoạn trích. Kiểm tra định dạng bằng công cụ riêng.
6. Upload bản sửa và review lại với cùng loại, phiên bản hướng dẫn nếu muốn đối chiếu. Hiện bảng so sánh điểm chỉ dành cho hội nghị; báo cáo custom cần đối chiếu nội dung và snapshot. Mỗi lượt review lại tính phí như hiện tại.

## Tích hợp và vận hành

Template ở `app/review_templates/applied_journal.md`, được đóng gói cùng `app/` trong Docker. Migration `applied_journal_review_v1` thêm loại Markdown với ID tự cấp, không ghi đè loại cũ. Sửa/tắt/xóa trong DB không bị seed lại khi marker còn tồn tại. File nguồn không thay thế canonical conference spec. Admin đã tự tạo loại tương tự có thể tắt một loại để tránh trùng lựa chọn.

Điểm kỹ thuật: tổng điểm đạt / tổng tối đa áp dụng ×100; N/A cần lý do và loại khỏi cả tử/mẫu, thiếu mô tả không tự thành N/A. Writing Craft /17 tách riêng. P11 Unknown không đồng nghĩa vi phạm; chẩn đoán đạo văn, xác minh citation, đạo đức và AI disclosure cần bằng chứng/chính sách tương ứng.

## Hướng mở rộng tiếp theo

| Ưu tiên | Hướng | Tiêu chí nghiệm thu |
|---|---|---|
| 1 | Schema riêng cho rubric journal | Backend xác thực P/R, giới hạn điểm, mẫu số N/A và tính tổng; hiện custom Markdown chỉ được kiểm tra cấu trúc phản hồi cơ bản. |
| 2 | Bảng theo dõi sửa giữa các phiên bản | Liên kết issue theo vị trí/claim, ghi open/resolved với bằng chứng; không tự nhận đã sửa chỉ vì AI nói vậy. |
| 3 | Profile theo loại bài và venue | Quy tắc được nhập có nguồn và phiên bản; survey/qualitative/system dùng tiêu chí phù hợp. |
| 4 | Đo chất lượng review | Bộ bản thảo có chuyên gia gán nhãn, đo độ đúng của dẫn chứng, lỗi bịa, độ bao phủ vấn đề và thời gian/chi phí; dùng kết quả để tinh chỉnh rubric. |

Các hướng trên là kế hoạch, chưa phải chức năng đã triển khai. Bản này tích hợp bộ hướng dẫn vào luồng review hiện có; không chứng minh chất lượng đầu ra Gemini bằng kiểm thử giả lập.
