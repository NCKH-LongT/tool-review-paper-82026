# Review khoa học với bằng chứng từ bản thảo

Chọn **Upload bài báo** để gửi PDF, Markdown `.md` hoặc văn bản `.txt` mã hóa UTF-8. Trong chi tiết bài, chọn loại review, độ nghiêm và chế độ thanh toán. Nếu có thể lệ, nhập chủ đề, giới hạn và yêu cầu chính thức trong phần **Yêu cầu hội nghị và văn phong**. Ô văn phong dành cho gợi ý biên tập. Hệ thống gắn nguồn do người dùng cung cấp cho hai trường này. Khi chưa biết phạm vi hội nghị, nhận xét độ phù hợp dựa trên lĩnh vực suy ra từ bài.

## Tài liệu và hình ảnh

- Khi upload, `pypdf` tạo hồ sơ nhanh của PDF. Khi bắt đầu review, `pdfplumber` đọc chữ và trích các ô bảng có đường kẻ phù hợp. PDFium dựng ảnh từng trang có nội dung với cạnh dài tối đa 2.000 pixel. Chữ và ảnh đi kèm mã nguồn như `S3-C2`.
- Nếu lớp chữ thưa hoặc hỏng, hệ thống thử Tesseract qua stdin, với thời gian tối đa 25 giây mỗi trang. Docker cài sẵn dữ liệu tiếng Anh và Việt. Khi chạy trực tiếp, cài Tesseract trên PATH và kiểm tra bằng `tesseract --list-langs`. Khi thiếu OCR, mô hình vẫn nhận ảnh trang và hệ thống lưu cảnh báo.
- Các nhận xét về trục, đơn vị, số liệu, sơ đồ và công thức cần đối chiếu ảnh với văn bản. Bảng không có đường kẻ có thể chỉ được đọc qua ảnh. OCR và nhận xét trực quan đều có thể sai. Trạng thái `partial` phải nêu phần chưa đọc rõ. Khi nội dung thiết yếu không đọc được, luồng dừng và hoàn credit.
- Markdown và TXT có vị trí theo dòng. Hệ thống chỉ đọc nội dung file đã tải lên, không mở liên kết hoặc ảnh bên ngoài. Hãy dùng PDF khi cần đánh giá hình và bố cục. Chức năng kiểm tra định dạng PDF cục bộ hoạt động riêng.

## Từ phân tích tới báo cáo

1. `app/evidence.py` băm nội dung SHA-256, nhận diện tiêu đề, chia đoạn trong từng trang và lập danh sách ảnh, bảng, cảnh báo. Các mục suy ra từ tiêu đề được ghi là ước lượng. ID ổn định khi giữ nguyên nguồn, công cụ, phiên bản và thiết lập trích xuất.
2. `app/review_pipeline.py` yêu cầu phân tích khoa học trước khi chấm điểm. 23 mục trong `app/review_schemas.py` bao gồm đóng góp, lịch sử dùng dữ liệu, đối chứng, thống kê, tính tái lập và trình bày. Mỗi mục có trạng thái đã đánh giá, không áp dụng, không báo cáo hoặc không đủ thông tin. Khi kết luận thiếu thông tin, phải chỉ ra vùng đã kiểm tra.
3. `app/review_checks.py` kiểm tra ID, câu trích, nguồn cho phê bình quan trọng, liên kết tới claim và độ phủ ảnh. Kết quả đã kiểm tra cùng văn bản nguồn được dùng tạo phiếu tiếng Anh, chấm 8 điểm, đánh giá tái lập và quyết định riêng cho tạp chí và hội nghị. Lỗi nền tảng được xác nhận và gắn với claim trung tâm chặn quyết định chấp nhận.
4. Mô hình dịch từng trường. Ứng dụng dùng chung điểm, quyết định và vị trí bằng chứng khi ghép bản Anh và Việt. Bộ kiểm tra phát hiện số, chữ viết tắt và liên kết sai lệch. Một lượt AI riêng đọc lại nguồn kèm hình và kết quả để rà soát nội dung, mức chắc chắn, quyết định và bản dịch. Lượt này dùng cùng mô hình và vẫn có thể bỏ sót lỗi.
5. Tối đa một lần sửa trong cả job. Bước lỗi được chạy lại với phản hồi kiểm tra, dùng lại bản trích xuất và các bước còn hợp lệ. Lỗi lần hai trả về mã `schema`, `evidence` hoặc `consistency`. Các lỗi đầu vào, kết nối và lưu file được xử lý riêng.
6. Báo cáo và JSON được ghi vào thư mục tạm cùng ổ đĩa, đọc lại, rồi đổi tên thư mục trước khi đánh dấu hoàn tất. Hệ thống giữ nguyên bản chụp template, phiên bản và số credit của job. Job cũ giữ nguyên dữ liệu và được gắn phiên bản luồng 1 khi nâng cấp. Quy tắc kiểm tra phiên bản 2 áp dụng cho job mới, kể cả mẫu hội nghị đã được admin sửa.

Mẫu tùy chỉnh tạo báo cáo Markdown theo tiêu chí admin, có danh sách kiểm tra và liên kết nguồn riêng. Hệ thống kiểm tra lại với bản thảo. Các tiêu chí tự do phụ thuộc cách mô hình hiểu hướng dẫn. Chỉ mẫu hội nghị có điểm dùng cho dashboard.

## Chi phí và giới hạn

Một review hội nghị thường dùng 4 lượt AI, mẫu Markdown dùng 2 lượt. Vòng sửa có thể chạy lại các bước phụ thuộc, tối đa 8 hoặc 4 lượt tương ứng, chưa kể thử lại ở tầng kết nối. Cả phân tích và kiểm tra cuối đều gửi ảnh trang PDF và văn bản đến mô hình. Cấu hình model phải hỗ trợ ảnh và JSON có schema.

Người dùng thường trả credit một lần cho mỗi review và được hoàn nếu review thất bại. Admin không mất credit và không bị giới hạn số lượt review hoặc số bài chạy đồng thời. Với mọi tài khoản, nhà cung cấp tính hạn mức và chi phí theo các lượt gọi thực tế.

| Biến | Mặc định | Công dụng |
|---|---|---|
| `REVIEW_OCR_LANG` | `eng+vie` | Bộ ngôn ngữ Tesseract |
| `REVIEW_MAX_INPUT_CHARS` | 600000 | Tổng ký tự của các đoạn nguồn, bao gồm OCR và bảng |
| `REVIEW_MAX_IMAGE_BYTES` | 12000000 | Tổng byte JPEG trước khi mã hóa base64 |
| `REVIEW_CONTEXT_BUDGET` | 500000 | Ngân sách ước lượng mỗi yêu cầu |
| `REVIEW_MODEL_LIMITS` | `{}` | JSON ánh xạ tên model tới ngân sách riêng |

Giới hạn upload của tài khoản và giới hạn xử lý là hai bước riêng. Tối đa 200 trang PDF. Ngân sách ước lượng cộng byte UTF-8 của chỉ dẫn, nội dung và schema với 4.096 đơn vị mỗi ảnh và 16.384 đơn vị dự phòng. Cần điều chỉnh theo model và giới hạn kích thước request thực tế. Khi vượt ngưỡng, hệ thống dừng với mã `context` và giữ nguyên bản thảo. Có thể giảm dung lượng file ảnh đầu vào hoặc chọn model và ngân sách phù hợp.

## Kiểm tra lại bằng chứng

Trong thư mục từng lần review, `review_scores.json` giữ định dạng điểm cũ và `final_review_bilingual.md` giữ biểu mẫu hội nghị. Mở `evidence_store.json` theo mã được dẫn trong nhận xét để xem trang, đoạn, ô bảng hoặc vị trí ảnh trong bản thảo gốc. Dữ liệu ảnh chỉ được giữ trong bộ nhớ khi chạy. Nhận xét hình ảnh có nhãn riêng. Các file sau hỗ trợ đối chiếu.

| File | Cách dùng |
|---|---|
| `extraction_report.json` | Xem độ phủ trang, cảnh báo OCR và bảng |
| `review_coverage.json` | Xem kết luận và bằng chứng của từng mục |
| `issues.json` | Xem đầy đủ phát hiện, kể cả trình bày và tài liệu tham khảo |
| `review_result.json` | Đối chiếu phân tích, liên kết điểm và nội dung cuối |
| `validation_report.json` | Xem bước cần sửa và kết quả kiểm tra cuối |
| `review_metadata.json` | Xem phiên bản, model, hash tài liệu và rubric, thời gian và usage được trả về |

## Đo chất lượng với nhận xét độc lập

Chạy `python scripts/evaluate_reviews.py labels.jsonl` trên các thư mục review hội nghị phiên bản 2 đã có. Công cụ chạy cục bộ, không gọi AI. Mỗi dòng JSON do người có chuyên môn gán nhãn cho một lần chạy. Ví dụ dữ liệu giả lập dưới đây minh họa cấu trúc.

```json
{"directory":"outputs/demo/review_1_balanced","expected_issues":["leakage","sampling"],"matches":{"I1":"leakage"},"supported_findings":["I1"],"applicable_topics":["leakage","sampling_and_splits"],"bilingual_equivalent":true}
```

Dùng đường dẫn tương đối với file nhãn. `expected_issues` chứa mã lỗi chuẩn do người đánh giá đặt. `matches` ánh xạ một phát hiện đúng tới một lỗi chuẩn, tối đa một lần mỗi lỗi. `supported_findings` liệt kê các phát hiện có căn cứ sau khi người đánh giá kiểm tra bản thảo. Loại gợi ý biên tập `Reviewer suggestion` khỏi danh sách này. `applicable_topics` dùng tên mục trong `review_coverage.json`. Gán `bilingual_equivalent` sau khi đối chiếu hai bản.

Kết quả gồm precision, recall, tỷ lệ nhận xét có căn cứ, độ phủ, mức tương đương Anh–Việt và tỷ lệ đổi quyết định từng cặp chạy cùng đầu vào và cấu hình. Mẫu số bằng 0 cho kết quả `null`. Tách tập nhãn theo loại bài và mức khó trích xuất để so sánh. Chỉ số trên dữ liệu thử không đại diện cho độ chính xác thực tế.
