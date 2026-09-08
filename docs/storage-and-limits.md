# Dung lượng, gói lưu trữ và giới hạn tác vụ

## Chính sách mặc định

| Cấu hình | Mặc định | Nơi thay đổi |
| --- | --- | --- |
| Dung lượng miễn phí mỗi tài khoản | 50 MB | Quản trị → Cấu hình lưu trữ và chống spam |
| Kích thước tối đa mỗi PDF | 50 MB | Cùng màn hình, tối đa cho phép cấu hình 200 MB |
| Gói bổ sung | 100 MB, hiệu lực 30 ngày | Giá và bật/tắt bán gói do admin cấu hình |
| Giá một gói | 10 credit | Giá mặc định của ứng dụng, admin nên đặt theo chính sách dịch vụ |
| Nơi lưu file mới | Local server | Admin có thể chuyển sang Google Drive hệ thống |

Trong ứng dụng, **1 MB = 1.048.576 byte**. Hạn mức tài khoản và kích thước mỗi file là hai giới hạn độc lập: mua thêm dung lượng không tự nâng kích thước tối đa của một PDF.

Dung lượng đã dùng = tổng kích thước PDF + các file artifact review đã đăng ký, kể cả file local, Drive và thao tác xóa chưa hoàn tất. Bản local tạm giữ trong lúc chuyển lên Drive không bị tính hai lần. Reservation của upload đang chạy làm giảm dung lượng còn trống, ngăn hai upload cùng dùng một khoảng dung lượng.

Quota không tính byte vật lý của SQLite, template dùng chung, log, backup hoặc bản tải xuống tạm thời. Báo cáo/check trong database được xóa cùng bài, nhưng kích thước file SQLite có thể không giảm ngay: các trang được tái sử dụng. Không chạy VACUUM sau mỗi lần xóa. Admin cần quản lý dung lượng đĩa, backup và dung lượng Drive của hệ thống riêng với quota người dùng.

Một review đã được chấp nhận có thể sinh artifact làm tài khoản vượt hạn mức. Hệ thống giữ kết quả đã tạo; lần upload/review/check mới sẽ bị chặn nếu tài khoản đang vượt quota. Không bỏ kết quả hay tự xóa bài để ép quota sau khi AI chạy.

## Người dùng thao tác

1. Mở **Dung lượng** trong menu tài khoản để xem tổng đã dùng, dung lượng miễn phí, gói còn hạn, PDF và kết quả.
2. Danh sách bài sắp xếp theo dung lượng giảm dần. Chọn một hoặc nhiều bài rồi bấm **Xóa bài đã chọn**, hoặc xóa từng bài. Có xác nhận xóa vĩnh viễn.
3. Khi upload vượt quota, hộp thoại hỏi có muốn chọn bài cũ để xóa; cũng có nút mua thêm. File đang chọn không bị tự động upload lại sau khi dọn dẹp: mở Upload và gửi lại.
4. Trong **Mở rộng lưu trữ**, chọn số gói 100 MB, kiểm tra tổng credit rồi xác nhận. Credit được trừ từ ví hiện có; dùng **Nạp thêm credit** nếu thiếu.
5. Xem từng gói, thời điểm bắt đầu/hết hạn và giá đã thanh toán trong **Các gói đã mua**. Ví credit ghi nhận giao dịch loại “Mua gói dung lượng”.
6. Nếu hệ thống bật Drive, bài local có nút **Chuyển lên Drive**. Chuyển lỗi giữ bản local; bấm **Thử chuyển lại**. Trang tự cập nhật khi đang chuyển.

## Thời hạn và thanh toán nhiều lần

Mỗi lần mua là một khoản dung lượng độc lập:

- Một “tháng” của gói được định nghĩa rõ là **30 × 24 giờ**, không phụ thuộc số ngày của tháng lịch.
- Bắt đầu ngay khi transaction mua thành công; hết hạn chính xác sau 30 ngày, lưu bằng Unix timestamp UTC. Giao diện hiển thị múi giờ thiết bị.
- Mỗi lần mua từ 1 đến 100 đơn vị; các đơn vị trong cùng lần mua cùng ngày hết hạn.
- Gói đang còn hạn cộng dung lượng với nhau. Mua mới không kéo dài hoặc rút ngắn gói cũ.
- Không tự gia hạn, không trừ credit định kỳ, không chuyển ngày còn lại giữa các gói và không quy đổi prorate. Khi cần tiếp tục, người dùng chủ động mua gói mới.
- Đổi giá hoặc tắt bán không sửa các khoản đã thanh toán. Giá/đơn vị byte/credit/ngày hết hạn được chụp lại tại lúc mua.
- Client gửi UUID và giá đang hiển thị. Retry cùng UUID/cùng lựa chọn trả lại khoản mua cũ, không trừ tiền lần hai. Giá thay đổi trước lúc xác nhận sẽ trả `409`, cần tải lại giá.
- Kiểm tra credit, trừ credit, tạo khoản mua và ghi ledger trong cùng transaction SQLite `BEGIN IMMEDIATE`.

Ví dụ: mua 100 MB ngày 01/09/2026 lúc 10:00, hết hạn 01/10/2026 lúc 10:00. Mua thêm 200 MB ngày 11/09 lúc 10:00, hết hạn 11/10 lúc 10:00. Trước 01/10, tổng quota là 350 MB; từ 01/10 đến trước 11/10 là 250 MB; sau đó còn 50 MB nếu không có lần mua khác. Các mốc ví dụ cùng múi giờ, không đổi DST.

Hết hạn được tính trực tiếp khi truy vấn/nhận tác vụ, không cần cron. File cũ vẫn đọc/tải/xóa được. Nếu vượt quota, chặn upload và nhận review/check mới cho đến khi giải phóng hoặc mua thêm; job đã nhận tiếp tục hoàn tất. Admin giảm dung lượng miễn phí cũng áp dụng nguyên tắc này.

## Xóa vĩnh viễn và khôi phục khi gặp lỗi

`DELETE /api/papers/{id}` chỉ dành cho chủ bài; admin không có quyền ngầm xóa bài của tài khoản khác.

1. Khóa thao tác trên bài và kiểm tra trong transaction: không có review/check đang queued/running, không đang chuyển file.
2. Ghi `papers.deletion_pending=1`; từ đây không nhận job mới hoặc tải PDF cho bài này.
3. Đăng ký các artifact cũ, kiểm tra đường dẫn thuộc thư mục quản lý và từ chối symlink.
4. Xóa từng file Drive vĩnh viễn (không đưa vào thùng rác) và file local; ghi tiến độ `stored_files.deleted`. File đã mất được xử lý idempotent.
5. Xóa thư mục output của review khi rỗng, rồi xóa `papers`. Foreign key cascade xóa `reviews`, `format_checks`, `stored_files`.

DB và filesystem/Drive không có transaction chung. Nếu một bước lỗi, trả `503`, giữ bản ghi cùng dung lượng đã tính và hiện **Thử xóa lại**. Retry tiếp tục theo manifest; không giải phóng quota trước khi hoàn tất. Không có worker tự lặp vô hạn thao tác xóa. Lịch sử thanh toán/ledger và bộ đếm chống spam vẫn giữ lại, không chứa nội dung báo cáo đã xóa.

Đường dẫn được phép xóa/chuyển: PDF dưới `data/uploads/`, artifact dưới `outputs/`. Bài import cũ tham chiếu PDF còn tồn tại ngoài thư mục upload vẫn đọc được, nhưng thao tác xóa/chuyển sẽ bị chặn để tránh xóa file ngoài vùng quản lý. Khi bảo trì, admin cần sao chép PDF vào thư mục upload và cập nhật cả `papers.file_path` lẫn `stored_files.local_path` trước khi thao tác. Không tự chuyển/xóa manuscript gốc trong Git.

Một tải PDF đã bắt đầu có thể hoàn tất bằng bản snapshot tạm dù người dùng xóa bài sau đó; bản tạm được dọn khi response kết thúc. Backup bên ngoài hệ thống không bị thay đổi bởi thao tác này.

## Kết nối Google Drive hệ thống

Đây là danh tính lưu trữ do đơn vị vận hành cung cấp, độc lập với Google Login của người dùng. Không dùng Google ID token đăng nhập để truy cập Drive.

### Cách A: service account và Shared Drive

1. Bật **Google Drive API** trong Google Cloud project, tạo service account riêng cho lưu trữ.
2. Tạo Shared Drive/thư mục hệ thống và cấp service account quyền thêm, đọc và xóa vĩnh viễn file. Dùng vai trò phù hợp có `canAddChildren` và `canDeleteChildren`, ví dụ Manager cho Shared Drive dành riêng ứng dụng.
3. Tải credentials JSON của service account, đặt ngoài repository, ví dụ `/secure/liem-research/drive-credentials.json`. Chỉ tài khoản vận hành và process ứng dụng được đọc.

Service account không có quota cá nhân và không thể sở hữu file My Drive. Dùng Shared Drive cho phương án này; file thuộc tổ chức. Xem [Google: shared drives](https://developers.google.com/workspace/drive/api/guides/about-shareddrives).

### Cách B: My Drive của tài khoản hệ thống

Nếu đơn vị không có Shared Drive, dùng tài khoản Google riêng của hệ thống và credentials OAuth `authorized_user` có refresh token. Không dùng API key thuần hoặc JSON OAuth client secret chưa được cấp quyền.

Có thể tạo credentials bằng Google Cloud CLI trên máy vận hành: tạo OAuth client riêng, tải file client, rồi đăng nhập đúng tài khoản lưu trữ với scope Drive. Lệnh dưới thay thông tin ADC đang lưu trên máy vận hành; dùng môi trường cấu hình CLI riêng nếu máy có workload khác.

```bash
gcloud auth application-default login \
  --client-id-file=/secure/liem-research/oauth-client.json \
  --scopes=https://www.googleapis.com/auth/drive
```

Sao chép file ADC `application_default_credentials.json` được tạo vào vị trí bảo mật của dịch vụ và cấu hình đường dẫn bên dưới. Đảm bảo vòng đời consent/refresh token phù hợp khi triển khai dài hạn; token bị thu hồi cần cấp lại. Hướng dẫn CLI và scope ngoài Cloud: [Google Cloud: application-default login](https://docs.cloud.google.com/sdk/gcloud/reference/auth/application-default/login).

### Khai báo ENV và bật trên web

Chạy Python trực tiếp:

```dotenv
SYSTEM_DRIVE_CREDENTIALS_FILE=/secure/liem-research/drive-credentials.json
```

Với Docker, thêm vào `.env`:

```dotenv
SYSTEM_DRIVE_CREDENTIALS_HOST_PATH=/secure/liem-research/drive-credentials.json
```

Chạy cùng overlay mount chỉ đọc; credentials trong container là `/run/secrets/system-drive.json`:

```bash
docker compose -f docker-compose.yml -f docker-compose.drive.yml up -d --build --wait
```

File trên host phải đọc được bởi UID/GID `10001:10001` trong container. Dùng owner/group và quyền hạn chế phù hợp; không bake credentials vào image. Các lệnh Compose sau đó dùng cùng hai `-f` để giữ mount.

Trong **Quản trị → Cấu hình lưu trữ và chống spam**, nhập ID thư mục lấy từ URL Drive, bấm **Kiểm tra kết nối Drive**, chọn **Google Drive hệ thống** và lưu. Với My Drive, chọn thư mục do tài khoản hệ thống sở hữu; `canDeleteChildren` chỉ được Google trả cho Shared Drive, nên ứng dụng kiểm tra quyền sở hữu khi dùng My Drive. Xem [Google: khả năng và quyền sở hữu file](https://developers.google.com/workspace/drive/api/reference/rest/v3/files).

Kiểm tra kết nối đọc metadata/quyền thư mục; việc upload, download, xóa thực tế cần kiểm tra bằng một bài thử của chính admin. Google Drive của bạn phải còn dung lượng vật lý; mua quota ứng dụng không mua thêm dung lượng từ Google.

### Cách lưu và truy xuất

`stored_files` ghi từng PDF/artifact: `paper_id`, `review_id`, `kind`, `local_path`, `backend`, `drive_id`, `drive_folder_id`, `size`, `sha256`, `deleted`.

- PDF được kiểm tra và ghi local trước. Nếu bật Drive, lưu remote ID vào DB **trước** upload, dùng resumable upload và xác minh kích thước/SHA-256 trước khi đổi backend rồi xóa bản local. Retry sử dụng cùng ID để tránh nhân bản khi timeout. Xem [Google: upload files](https://developers.google.com/workspace/drive/api/guides/manage-uploads), [generateIds](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/generateIds) và [file checksums](https://developers.google.com/workspace/drive/api/reference/rest/v3/files).
- Artifact được tạo local, đăng ký dung lượng rồi chuyển tương tự. Drive lỗi không làm mất review đã hoàn thành; file chưa chuyển ở local, có thông báo trạng thái.
- PDF ở Drive được tải qua API có xác thực vào thư mục tạm, kiểm tra size/checksum rồi dùng cho review/format/tải file. Không phát URL Drive công khai cho user. Xem [Google: download files](https://developers.google.com/workspace/drive/api/guides/manage-downloads).
- Xóa dùng Drive `files.delete` với `supportsAllDrives=true`. Quyền xóa vĩnh viễn khác với chỉ đưa file vào thùng rác. Xem [Google: delete files](https://developers.google.com/workspace/drive/api/guides/delete).
- Đổi backend/folder chỉ ảnh hưởng file mới chưa có đích. ID/folder cũ giữ nguyên; danh tính hệ thống phải tiếp tục có quyền với file cũ. Chưa có nút di chuyển toàn bộ Drive về local hoặc chuyển hàng loạt sang tài khoản Drive khác.
- Khởi động lại đăng ký file cũ, dọn file upload dang dở có reservation và gỡ cờ chuyển đang dở. Các chuyển/xóa còn lỗi được thử lại từ giao diện, không tự xóa dữ liệu vì hết hạn gói.

## Giới hạn request và AI

| Lớp | Mặc định | Có thể chỉnh |
| --- | --- | --- |
| API / tài khoản / phút | 180 | Admin |
| API / IP / phút | 5 × giới hạn tài khoản | Theo cấu hình API |
| Upload / tài khoản / phút | 10 | Admin |
| Upload đang xử lý | 2 / tài khoản, 8 toàn hệ thống | Giới hạn cứng |
| Nhận review AI / phút / tài khoản | 6 | Admin |
| Nhận review AI / ngày UTC / tài khoản | 50 | Admin |
| Review AI đang queued/running | 2 / tài khoản, 8 toàn hệ thống | Admin |
| Format / tài khoản | 6 request/phút, 100 job/ngày UTC, 2 job đồng thời | Admin chỉnh mức ngày |
| Format đồng thời toàn hệ thống | 4 | Admin |
| Mua gói / tài khoản | 6 request/phút | Giới hạn endpoint |
| Xóa bài / tài khoản | 30 request/phút | Giới hạn endpoint |
| Tải PDF / tài khoản | 20 request/phút | Giới hạn endpoint |

Các giới hạn áp dụng cả admin và key Gemini cá nhân/hệ thống. Rate limit request là cửa sổ 60 giây bắt đầu từ request đầu; budget AI/format dùng phút/ngày UTC cố định. Phản hồi `429` có `Retry-After`; frontend hiển thị số giây cần chờ. Healthcheck được miễn giới hạn API tổng.

`usage_budgets` lưu độc lập với bài/review nên xóa bài, đăng xuất hoặc khởi động lại không đặt lại quota AI. Job lỗi/hoàn credit vẫn tính lượt chống spam. Request bị từ chối trước khi nhận job không trừ credit hay budget; retry UUID job cũ không tính job mới (nhưng vẫn là một HTTP request). Kiểm tra quota/concurrency/budget, trừ credit và tạo review nằm trong một transaction.

Theo dõi đĩa/RAM và điều chỉnh concurrency theo workload. Compose dành tối đa 1 GB `/tmp` và giới hạn container 2 GB RAM mặc định; file Drive cần vùng tạm khi đọc, multipart cũng có thể spool ra đĩa. Những con số này cần tăng/giảm cùng nhau khi nâng giới hạn file. Reverse proxy nên có giới hạn body ít nhất `upload_max_mb + 1 MB`, timeout phù hợp và rate limit kết nối/IP ở biên; chỉ tin forwarded headers từ proxy được kiểm soát. Bộ giới hạn trong app bảo vệ tác vụ và tài khoản, không thay thế chống DDoS ở hạ tầng.

## API chính và vận hành

| Endpoint | Công dụng |
| --- | --- |
| `GET /api/storage` | Quota, bài, vị trí, giá, gói, giới hạn của tài khoản |
| `POST /api/storage/purchases` | JSON `units`, `expected_price`, UUID `request_id` |
| `DELETE /api/papers/{id}` | Xóa cứng và retry xóa |
| `POST /api/papers/{id}/storage/drive` | Chuyển hoặc thử chuyển lại file của bài |
| `GET/PUT /api/admin/storage/settings` | Xem/lưu cấu hình có validation và audit |
| `POST /api/admin/storage/drive/test` | JSON `folder_id`, kiểm tra kết nối/quyền |

Nâng cấp: backup DB + `data/uploads` + `outputs` + khóa mã hóa trước khi thay phiên bản, sau đó khởi động **một worker**. Schema bổ sung tự tạo; giá trị mặc định áp dụng khi chưa có setting. Không tự mua gói hoặc chuyển bài cũ sang Drive. Dữ liệu ngoài local cần kế hoạch backup Drive và khôi phục database cùng các ID đã lưu.

Kiểm thử offline dùng `tests/test_storage.py`: quota/concurrency, giá/expiry/idempotency, ownership, hard-delete/cascade, symlink, lỗi xóa/chuyển, phục hồi staging, rate limit, budget AI và Drive giả lập. Browser test tùy chọn dùng `PAPERSCOPE_BROWSER_TEST=1`; không cần và không sử dụng credentials Drive thật.
