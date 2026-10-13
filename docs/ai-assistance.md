# Giá AI, hỗ trợ sửa bài và quản trị nội dung

## Cấu hình trên web

Mở **Quản trị → AI & model**. Có sáu mức phí nguyên không âm, đơn vị credit/lượt:

| Tác vụ | Key hệ thống mặc định | Key cá nhân mặc định |
| --- | ---: | ---: |
| Review (mọi loại review đã tạo) | 10 | 3 |
| Gợi ý cải tiến bản thảo | 10 | 3 |
| Phân tích phản hồi reviewer | 10 | 3 |

Giá 0 cho phép miễn phí dịch vụ; quota/chi phí Gemini vẫn theo tài khoản sở hữu key. Các giá này khác giá VNĐ/credit trong **Thanh toán PayOS**. Chỉ admin sửa giá. Lượt mới chụp giá, model, chế độ đọc, nội dung yêu cầu và hướng dẫn. Trừ credit/tạo job trong một transaction; retry cùng UUID và cùng nội dung không trừ lại. Đổi nội dung với UUID đã dùng bị từ chối. Giao diện gửi giá đang hiển thị; nếu admin đã đổi giá trước khi nhận job, server từ chối và yêu cầu tải lại để xác nhận giá mới. Khi lỗi hoặc restart, hoàn đúng giá đã chụp, một lần. Tác vụ hỗ trợ dùng chung rate limit, quota, concurrency và lịch sử với review.

## Người dùng sửa bài

Mở một bài trong thư viện:

1. **Chủ đề & từ khóa**: nhập chủ đề và keyword để phục vụ quản lý/tìm kiếm. Không cần gọi AI cho thao tác này.
2. **AI hỗ trợ chỉnh sửa**: chọn “Gợi ý cải tiến bản thảo” hoặc “Phân tích phản hồi reviewer”.
3. Nhập mục tiêu chỉnh sửa, hoặc dán nhận xét reviewer / nạp file `.txt`, `.md` UTF-8 tối đa 24 KB. Phân tích reviewer yêu cầu có nhận xét.
4. Chọn key hệ thống hoặc key cá nhân; xem phí rồi chạy. Kết quả và phí được lưu trong **Lịch sử đánh giá**.

Báo cáo hỗ trợ viết bằng tiếng Việt, có thể đề xuất đoạn tiếng Anh để đưa vào bản thảo. AI cần phân biệt đề xuất, bằng chứng và việc chưa làm; không được tự khẳng định đã chạy thí nghiệm hay sửa bài. Kết quả là bản đề xuất/nháp phản hồi; PDF gốc không bị ghi đè, metadata bài không bị thay bằng suy đoán của AI. Tác giả cần kiểm tra nội dung trước khi sử dụng. Có thể sao chép báo cáo từ giao diện.

## Quản trị bài báo và tài khoản

**Bài báo toàn hệ thống** hỗ trợ:

- Tìm theo tiêu đề, tác giả, abstract, tên/email tài khoản.
- Lọc keyword, chủ đề (trường chủ đề hoặc nội dung tiêu đề/abstract), user ID, trạng thái và ngày upload UTC; phân trang 25 bài.
- Mở bài để xem metadata, PDF local/Drive, toàn bộ báo cáo review/hỗ trợ, nhận xét reviewer đã gửi và các kết quả kiểm tra định dạng.
- Truy cập đọc bài/PDF của admin được ghi vào nhật ký với admin ID, paper ID và owner ID; không ghi nội dung bản thảo vào audit log.

API admin riêng yêu cầu quyền admin; API thư viện cá nhân vẫn kiểm tra chủ sở hữu, kể cả khi người gọi là admin. Quyền admin cho phép đọc nội dung của các tài khoản khác, được thông báo trên form upload. Bài đang xóa không mở được.

Để cấp quyền: **Người dùng → tìm tên/email → mở tài khoản → Quyền: Admin → Lưu quyền & trạng thái**. Người nhận quyền phải có tài khoản Google đã đăng nhập vào ứng dụng ít nhất một lần. Không được tự hạ quyền hoặc tự khóa admin đang thao tác. Mọi thay đổi quyền có nhật ký. `ADMIN_EMAILS` chỉ bootstrap lần đăng nhập đầu, không thay thế màn hình này.

## Token AI

**Sử dụng token AI** có tổng toàn hệ thống, lọc theo user ID, bài ID và ngày UTC; mỗi dòng là một lần gọi API của một tác vụ. Trong hồ sơ user có nút mở bộ lọc token; chi tiết bài có tổng token của bài.

Lưu riêng input, output, thinking, cached, tool và total do Gemini cung cấp. Cached là một phần ngữ cảnh được cache, không cộng lần nữa vào total; không tự suy total bằng phép cộng các trường. Tổng hiển thị chỉ gồm các giá trị được nhà cung cấp báo cáo; `NULL` là chưa có dữ liệu. Có số lần gọi chưa rõ tổng và số job chưa có telemetry. Lượt cũ trước nâng cấp không được ước đoán bằng 0. Nếu API lỗi trước khi trả usage, job thuộc nhóm chưa có dữ liệu; nếu API trả usage nhưng nội dung không hợp lệ, token vẫn được ghi và credit dịch vụ vẫn hoàn.

Bảng `ai_usage` giữ ID user/bài/job và số liệu sau khi bài/artifact bị xóa; không giữ nội dung bản thảo, key hay prompt. Token không phải chi phí tiền thực tế: giá Gemini phụ thuộc model, key, tier và cơ chế billing của Google. Sổ credit là nguồn đối soát phí của ứng dụng.

## MCP và chọn ngữ cảnh

MCP là giao thức truy cập công cụ, không tự giảm token. Kết quả công cụ vẫn vào ngữ cảnh; việc chọn đoạn có thể bớt input nhưng thêm một lần gọi lựa chọn. Chưa có benchmark với tài khoản/model thực nên không cam kết tiết kiệm.

Bản này sử dụng **Gemini function calling trong server**, chưa triển khai remote MCP endpoint. Hai công cụ chỉ đọc `read_chunks` và `search_manuscript` được giới hạn trong đúng bản thảo của job đã được kiểm tra ownership; AI không được chọn user ID, file path hay URL. Không cần công khai API nội dung hoặc phát thêm bearer token cho một MCP server.

Admin có thể chọn **Ngữ cảnh góp ý → AI chọn đoạn liên quan (thử nghiệm)**:

- Tách text PDF theo trang thành chunk 4.000 ký tự; gửi outline tối đa 600 chunk và yêu cầu của người dùng để model chọn/tìm bằng công cụ.
- Tối đa 8 tool calls trong lượt chọn; tối đa 12 ID mỗi lần đọc hoặc 6 chunk mỗi lần tìm; tổng bằng chứng tối đa 48.000 ký tự.
- Một lượt Gemini tiếp theo viết báo cáo từ bằng chứng đã chọn. Hai lượt đều ghi usage. Báo cáo luôn hiển thị giới hạn phạm vi; danh sách chunk đọc được lưu trong `context_coverage.json`.
- Không chọn được bằng chứng hoặc model không hỗ trợ công cụ: tác vụ lỗi và hoàn credit; admin có thể chuyển về **Đọc toàn văn**.
- Mặc định giữ **Đọc toàn văn**. Review khoa học đầy đủ luôn đọc toàn văn, không dùng chọn đoạn vì có thể bỏ sót bằng chứng quan trọng.
- Các lời gọi đặt `store=false`; không dựa vào lịch sử `previous_interaction_id`. Chưa triển khai explicit context cache. PDF chỉ trích xuất text, chưa OCR hay hiểu hình ảnh.

Nguồn kỹ thuật: [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling), [context caching](https://ai.google.dev/gemini-api/docs/caching), [Interactions usage](https://ai.google.dev/api/interactions-api). Cần thử trên model/key thực trước khi bật chọn đoạn cho toàn bộ người dùng.

## Kiểm thử và nâng cấp

Schema bổ sung idempotent, không tự sửa số dư lịch sử. Trước restart bản đang vận hành, sao lưu DB, PDF/artifact và khóa mã hóa; chạy một worker/database. Bộ kiểm thử giả lập Gemini và thanh toán, bao gồm trừ/hoàn phí, retry/concurrency, scope dữ liệu, telemetry trên output lỗi và browser desktop/mobile. Không gọi AI tính phí trong CI.
