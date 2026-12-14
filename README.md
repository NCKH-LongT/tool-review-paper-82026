# Liêm Research Paper

Liêm Research Paper quản lý thư viện bài báo riêng theo tài khoản Google, review khoa học song ngữ bằng Gemini và thanh toán credit qua PayOS.

**Mới:** kiểm tra định dạng PDF với các cấu hình IEEE Conference A4 / US Letter, Springer LNCS; admin nạp template PDF, Word `.docx`, LaTeX `.tex` hoặc JSON quy tắc. Giao diện có mục **Chuẩn định dạng** và hỗ trợ desktop, tablet, điện thoại.

- [Cấu hình, quản lý template và sử dụng kiểm tra định dạng](docs/format-checking.md)
- [Review hình, bảng, OCR, bằng chứng và đánh giá chất lượng](docs/review-pipeline.md)
- [Cài đặt Linux, biến môi trường, Docker Compose và Jenkins](docs/deployment.md)
- [Dung lượng 50 MB, gói mua bằng credit, Google Drive và rate limit](docs/storage-and-limits.md)
- [Quản lý user, dashboard doanh thu/credit và hướng dẫn từng menu quản trị](docs/admin-guide.md)

## Chức năng

- **Đăng ký / đăng nhập Google:** lần đăng nhập đầu tự tạo tài khoản; quản lý tên, tổ chức và giới thiệu trong hồ sơ. Không cần mật khẩu riêng.
- **Thư viện riêng:** nội dung PDF/review chỉ truy cập được bởi chủ tài khoản. Admin xem metadata tài nguyên, giao dịch và nhật ký phục vụ vận hành.
- **Gemini cá nhân:** mở Google AI Studio để tạo key rồi lưu key mã hóa trong profile. Review dùng **3 credit Liêm Research Paper / lần**; chi phí / quota Gemini thuộc tài khoản Google của người dùng. Liêm Research Paper không phát hành API key Google.
- **Gemini hệ thống:** **10 credit / lần review**; mặc định **10 credit = 1.000 VNĐ** (100đ / credit), nạp tối thiểu **10.000 VNĐ = 100 credit**. Mỗi lần review lại là một lần tính phí mới.
- **PayOS:** tạo link thanh toán, lịch sử đơn nạp, đối soát, webhook có xác minh chữ ký, sổ biến động credit. Số tiền phải là bội số nguyên của giá credit.
- **Admin:** quản lý giá credit, mức nạp tối thiểu, model / key Gemini, Google Client ID, CAPTCHA, PayOS, khóa / mở khóa và cấp quyền tài khoản, đối soát đơn. Thay đổi cấu hình và quyền được ghi nhật ký; giá mới không thay đổi số credit của đơn cũ.
- **Dung lượng:** miễn phí 50 MB/tài khoản; admin chỉnh quota, giới hạn mỗi PDF và giá 100 MB/30 ngày. Mua thêm cộng dồn vào một gói, thu đủ phí phần thêm và giữ ngày gia hạn chung; gia hạn thanh toán toàn bộ dung lượng.
- **Hết hạn và email:** vượt mức miễn phí sẽ khóa xem toàn bộ thư viện; vẫn cho gia hạn hoặc chọn bài xóa cứng DB + PDF + artifact. Sau 7 ngày tự dọn bài cũ nhất vượt mức, có email ghi phí gia hạn và credit còn thiếu. SMTP chưa gửi được thông báo thì chưa tự xóa; cấu hình SMTP qua ENV hoặc admin.
- **Local/Google Drive:** quản lý vị trí từng file trong DB. Drive ghi local trước, upload và xác minh size/checksum rồi mới xóa local; lỗi giữ file để thử chuyển lại. Chọn local thì giữ file trên server.
- **Review của admin** dùng 0 credit với cả key hệ thống và key cá nhân, kể cả khi ví trống. Admin không bị giới hạn lượt review theo phút, ngày hoặc số bài chạy đồng thời. Hạn mức Gemini, dung lượng, CAPTCHA và giới hạn API chung vẫn áp dụng. Mỗi bài chỉ chạy một review tại một thời điểm.
- **Chống spam** áp dụng giới hạn theo IP và tài khoản. Với người dùng thường, review AI mặc định có 6 lượt/phút, 50 lượt/ngày UTC, 2 bài đồng thời/tài khoản và 8 bài đồng thời trên toàn bộ nhóm. Admin có thể chỉnh các mức này. Xóa bài không đặt lại lượt đã dùng.
- **Review khoa học** hỗ trợ PDF, Markdown và TXT UTF-8, ba mức `lenient / balanced / strict`, yêu cầu hội nghị và tùy chọn văn phong. Hệ thống lưu bằng chứng, kiểm tra điểm và rà soát bản Anh–Việt trước khi xuất báo cáo.
- **Nhiều loại review:** admin thêm / sửa / bật tắt loại review bằng hướng dẫn Markdown. User chọn loại trước khi review; mỗi kết quả giữ phiên bản hướng dẫn đã sử dụng.

## Cài đặt trên Windows

Python 3.10 trở lên. Trong PowerShell:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-dev.txt
# Chỉ sao chép nếu chưa có .env; giữ nguyên key hiện có khi nâng cấp.
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
.venv/Scripts/python.exe run.py
```

Trên Linux / macOS, dùng `.venv/bin/python` thay cho `.venv/Scripts/python.exe`.

Khi cập nhật mã nguồn, chạy lại `python -m pip install -r requirements.txt` trong môi trường `.venv` đang dùng để cài đủ các thư viện mới, rồi khởi động lại server.

Để đọc bản scan cục bộ, cài Tesseract với dữ liệu ngôn ngữ `eng` và `vie` trên PATH. Docker đã tích hợp OCR. Dùng model có thể nhận ảnh và sinh JSON có cấu trúc. Review hội nghị thường gọi AI 4 lượt, review Markdown 2 lượt. Hệ thống vẫn tính một lần credit cho mỗi job. Xem [chi phí và giới hạn xử lý](docs/review-pipeline.md).

Mở **http://localhost:8000**, khớp chính xác với `APP_BASE_URL`. API docs ở `/docs`. Không ghi đè `.env` đang sử dụng; bổ sung các biến mới từ [.env.example](.env.example).

Trang chủ chuyển về hostname được cấu hình trong `APP_BASE_URL` để không đổi miền cookie giữa `127.0.0.1` và `localhost` khi quay lại từ PayOS. Lần tải trang hiển thị trạng thái chờ xác thực; chỉ hiện login khi máy chủ xác nhận chưa đăng nhập. F5 khôi phục mục đang mở theo từng tài khoản; PayOS quay lại trực tiếp Ví credit.

## Quản lý loại review

1. Trong menu **Loại review** của nhóm cấu hình quản trị, chọn **Thêm loại review**.
2. Điền tên / mô tả và nhập hướng dẫn, hoặc chọn file `.md` UTF-8 tối đa 128 KB. File có thể mô tả tiêu chí, cấu trúc báo cáo, thang điểm và ngôn ngữ riêng.
3. Bấm **Tạo loại review**. Loại đang bật xuất hiện trong danh sách lựa chọn trên bài báo của user.
4. Chọn một loại đã có để sửa nội dung, tải lại `.md`, hoặc bỏ chọn “Cho phép người dùng chọn” và lưu để tắt.

**Review hội nghị** (ID 1) được tạo một lần từ đặc tả hiện tại; giữ cấu trúc điểm, khuyến nghị và bản Anh–Việt. Những loại thêm mới trả về báo cáo Markdown theo mẫu riêng, không áp đặt phiếu hội nghị. Thống kê điểm / khuyến nghị và bảng so sánh điểm chỉ sử dụng review hội nghị; tổng số bài đã review bao gồm tất cả loại.

Mỗi lần nhận review chụp lại tên loại, phiên bản, nội dung hướng dẫn, định dạng báo cáo và phí. Sửa hoặc tắt loại review không làm thay đổi job đã nhận / báo cáo cũ. Bản chụp nằm trong database và các artifact `review_template.md`, `review_metadata.json`; báo cáo tùy chỉnh nằm ở `final_review.md`. Báo cáo hội nghị giữ các artifact song ngữ cũ.

## Cấu hình đăng nhập và admin

1. Tạo OAuth Client ID loại **Web application** trong Google Cloud, cấu hình consent screen, thêm người thử nghiệm nếu ứng dụng còn ở chế độ testing.
2. Authorized JavaScript origins phải chứa `APP_BASE_URL`, ví dụ `http://localhost:8000` hoặc `https://paperscope.example.com`. Ứng dụng dùng Google Identity Services popup + ID token; không dùng OAuth client secret hay redirect callback của ứng dụng.
3. Đặt `GOOGLE_CLIENT_ID` trong `.env`.
4. **Trước lần đăng nhập đầu của admin**, thêm email Gmail / Google Workspace vào `ADMIN_EMAILS` (nhiều email phân tách bằng dấu phẩy). Với Google account dùng miền email khác, dùng Google subject ID tin cậy trong `ADMIN_GOOGLE_SUBS`.
5. Khi đã có admin, mở **Người dùng**, chọn tài khoản rồi cấp / thu quyền. Thay `ADMIN_EMAILS` không tự nâng quyền một tài khoản đã tồn tại. Không tự cấp admin cho tài khoản đầu tiên bất kỳ.

Google token được kiểm tra chữ ký, audience, issuer, hạn dùng, email verified và nonce dùng một lần. Phiên đăng nhập kéo dài 7 ngày, lưu cookie HttpOnly; các yêu cầu ghi cần CSRF token. Xem [hướng dẫn xác minh ID token của Google](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token).

## CAPTCHA

- Tạo widget Cloudflare Turnstile, cho phép hostname của `APP_BASE_URL`.
- Mặc định `CAPTCHA_ENABLED=false`: không tải widget và không gọi Turnstile; đăng nhập, upload, review và nạp credit không cần token CAPTCHA. Rate limit vẫn hoạt động.
- Khi muốn bật, điền `TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY` rồi đặt `CAPTCHA_ENABLED=true`, hoặc bật trong trang quản trị.
- Nếu đã bật nhưng thiếu key thì các thao tác yêu cầu CAPTCHA bị chặn. Kiểm tra cả `success`, `action`, `hostname` từ Siteverify; token hết hạn / dùng lại không được chấp nhận.
- Site key đưa ra trình duyệt; secret key chỉ ở server. Xem [Turnstile server-side validation](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/).

## PayOS

1. Tạo kênh thanh toán trên PayOS, điền `PAYOS_CLIENT_ID`, `PAYOS_API_KEY`, `PAYOS_CHECKSUM_KEY`.
2. Đặt `APP_BASE_URL` thành URL HTTPS công khai của Liêm Research Paper.
3. Trên PayOS, cấu hình webhook tới **`https://your-domain/api/payments/payos/webhook`**. Webhook cần truy cập được từ Internet. Payload kiểm tra có chữ ký hợp lệ nhưng không khớp đơn nội bộ chỉ được xác nhận, không cộng tiền.
4. User mở **Ví credit**, nhập số tiền, bấm tạo link và chuyển sang trang PayOS thanh toán.
5. Khi quay lại, server đối soát với PayOS; tham số URL do trình duyệt gửi không được dùng để cộng credit. Có thể bấm **Kiểm tra** trong lịch sử khi webhook chưa đến.

Webhook phải có chữ ký hợp lệ, mã giao dịch thành công, tiền tệ VND, mã đơn / số tiền / payment link khớp. Cộng credit và ghi sổ nằm trong một transaction; webhook lặp không cộng thêm. Đối soát qua API chỉ nhận thanh toán đủ tiền, không còn số dư phải trả. Quy đổi credit được chốt lúc tạo đơn.

Timeout tạo link được giữ lại dưới trạng thái `creating` để tránh mất một giao dịch đã tạo bên PayOS. Kiểm tra đơn trước khi tạo đơn mới; admin có nút đối soát. Không cho đổi thông tin kênh PayOS khi còn đơn `creating/pending`. Không gửi thanh toán thật trong bộ kiểm thử.

Tích hợp dùng [PayOS Python SDK](https://payos.vn/docs/sdks/back-end/python/) và [PayOS API](https://payos.vn/docs/api/). Việc đăng ký kênh, xác nhận webhook và kiểm thử thanh toán thật cần thực hiện với tài khoản PayOS của người vận hành.

## Gemini và lưu key

`GEMINI_API_KEY` là key hệ thống; `GEMINI_MODEL` là model cho cả hai cách review. Giữ model hiện có hoặc chọn model Gemini Interactions khả dụng trong project Google của bạn. Các request của user dùng key truyền trực tiếp vào provider, không thay biến môi trường toàn cục. Luồng web dùng Gemini; provider OpenAI cũ còn trong mã nguồn để dùng riêng.

Key cá nhân và secret cấu hình trong SQLite được mã hóa Fernet. Admin chỉ thấy trạng thái đã cấu hình; để trống ô secret khi lưu nghĩa là giữ key hiện tại, checkbox xóa sẽ xóa key. Cấu hình đã lưu trong trang quản trị ưu tiên hơn `.env`, kể cả giá trị đã xóa; `APP_BASE_URL`, `APP_ENV`, khóa mã hóa và bootstrap admin chỉ quản lý qua môi trường triển khai.

Sinh khóa mã hóa cho production bằng:

```powershell
.venv/Scripts/python.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Đặt kết quả vào `APP_ENCRYPTION_KEY` và `APP_ENV=production`; dùng HTTPS cho `APP_BASE_URL` để cookie được đặt `Secure`. Không đưa khóa này vào Git. Local development tự tạo `data/.encryption-key` nếu chưa cấu hình. **Sao lưu và giữ khóa đang dùng cùng bản sao database**; khi chuyển local sang production, dùng chính khóa cũ để giải mã dữ liệu đã lưu. Không thay khóa tùy ý khi còn dữ liệu mã hóa.

## Tính phí và vận hành

- Khi nhận review, hệ thống kiểm tra chủ bài, vai trò tài khoản và loại review, chống trùng, tính phí và tạo tác vụ trong cùng giao dịch SQLite. Người dùng thường trả **10 credit với key hệ thống / 3 credit với key cá nhân**. Review của admin không phát sinh giao dịch ví.
- Review hoàn tất giữ khoản trừ. Review lỗi hoặc job gián đoạn khi máy chủ khởi động lại được đánh dấu thất bại và hoàn đúng khoản đã trừ một lần, kể cả key cá nhân.
- Frontend gắn UUID cho yêu cầu review và nạp tiền. Retry cùng UUID không tạo thêm khoản trừ / đơn nạp; UUID review được lưu cả khi job đã hoàn tất.
- **Chạy một API worker cho mỗi database**, không dùng nhiều replica chia sẻ database này. Khóa tiến trình ngăn worker thứ hai chạy nhầm quy trình phục hồi. Tắt `REVIEW_APP_RELOAD` khi vận hành thực tế. Kiến trúc hiện dùng tác vụ nền trong tiến trình, chưa có hàng đợi worker phân tán.
- Chạy sau reverse proxy HTTPS, đặt giới hạn request body ít nhất `upload_max_mb + 1 MB` (mặc định 51 MB). Backend cũng kiểm tra tổng dung lượng, gồm request chunked. Chỉ tin forwarded headers từ reverse proxy được chỉ định, ví dụ `uvicorn app.main:app --workers 1 --proxy-headers --forwarded-allow-ips=127.0.0.1`; không dùng `*` trên server có thể truy cập trực tiếp.
- Rate limit lưu trong SQLite nên không mất khi reload. Không lấy IP từ header tùy ý do client gửi.
- Ví hiển thị 100 đơn / biến động gần nhất; các trang quản trị user, giao dịch, sổ credit và nhật ký có tìm kiếm/lọc và phân trang. Hồ sơ từng user thống kê tài nguyên, nạp, sử dụng và active/deactive. Dashboard thống kê tiền nạp đã thanh toán và credit theo ngày UTC. Xem [hướng dẫn quản trị](docs/admin-guide.md).

## Nâng cấp dữ liệu cũ

Nâng cấp sang đơn vị credit mới chạy đúng một lần, có ghi nhận tại `app_migrations.credit_unit_v2`: giữ giá trị tiền bằng cách nhân số dư, biến động credit, số credit của đơn cũ và phí review cũ với `giá credit cũ / 100`. Với cấu hình cũ mặc định, **1 credit cũ → 50 credit mới**; đơn 50.000đ / 10 credit cũ trở thành 500 credit mới. Số tiền VNĐ và trạng thái thanh toán không thay đổi; webhook đến muộn và hoàn phí review cũ vẫn dùng snapshot đã quy đổi. Giá nạp được đặt thành 100đ / credit và mức nạp tối thiểu 10.000đ; thay đổi sau đó qua admin được giữ khi khởi động lại.

Nếu giá credit cũ không chia hết cho 100đ, ứng dụng yêu cầu đối soát quy đổi thay vì tự làm tròn tiền. Sao lưu database trước khi nâng cấp bản có số dư thật.

Schema được bổ sung tự động, không xóa bài báo hoặc review cũ. Các bài chưa có chủ sở hữu không hiển thị với người dùng. Admin dùng **Nhận vào thư viện của tôi** để gán các bài cũ; thao tác ghi nhật ký. Không tự nhập toàn bộ thư mục `outputs/` khi server khởi động để tránh gán nhầm báo cáo của tài khoản khác.

Trước khi nâng cấp bản đang chạy, dừng server và sao lưu database, file PDF, artifact, khóa mã hóa. Việc khởi động lại sẽ hoàn credit cho review đang gián đoạn; người dùng cần chạy lại review đó.

## Kiểm thử

```powershell
.venv/Scripts/python.exe -m pytest -q
node --check app/static/app.js
node --check app/static/accounts.js
node --check app/static/admin.js
```

Bộ kiểm thử sử dụng database tạm, Google / Turnstile / API thanh toán giả lập; kiểm tra chữ ký webhook qua PayOS SDK thật với khóa test, chống trùng và số dư khi chạy đồng thời. Không gọi Gemini tính phí, đăng nhập Google thật hay chuyển khoản thật. Cần kiểm thử cuối với thông tin tích hợp thật trên tên miền triển khai.

Kiểm thử giao diện tùy chọn (Chromium, desktop và mobile; request chuyển vào server test dùng database tạm):

```powershell
.venv/Scripts/python.exe -m pip install playwright
.venv/Scripts/python.exe -m playwright install chromium
$env:PAPERSCOPE_BROWSER_TEST='1'
.venv/Scripts/python.exe -m pytest -q
```

## Vị trí dữ liệu

- SQLite: `data/review_agent.db` (đổi bằng `REVIEW_DB_PATH`).
- PDF upload: `data/uploads/`.
- Artifact: `outputs/<paper_slug>/review_<id>_<strictness>/`.
- Khóa local: `data/.encryption-key` (không dùng khi đã có `APP_ENCRYPTION_KEY`).

Chỉ public thư mục `app/static/`. API đọc bản thảo và báo cáo yêu cầu phiên của chủ sở hữu. Khi người dùng chạy review, hệ thống gửi văn bản cùng ảnh các trang PDF có nội dung tới Gemini để phân tích và đối chiếu.
