# PaperScope Review Studio

WebUI cục bộ để quản lý và review bài báo khoa học theo `AGENTS.md` và đặc tả song ngữ của project.

## Chức năng

- Tự động nhập các PDF trong thư mục project và ba báo cáo đã có trong `outputs/`.
- Upload PDF tối đa 30 MB và trích xuất profile: tiêu đề, tác giả, abstract, keywords, số trang.
- Lưu paper profile, lịch sử review, điểm số và trạng thái job trong SQLite.
- Chạy AI review nền với `lenient`, `balanced` hoặc `strict`.
- Lưu riêng từng lần review theo chế độ; có thể mở lại và so sánh điểm/recommendation giữa các lần chạy.
- Khóa `Overall recommendation` vào đúng năm giá trị: `Strong Reject`, `Reject`, `Borderline`, `Accept`, `Strong Accept`.
- Sinh báo cáo Anh–Việt và đủ chín artifact JSON/Markdown theo project agent.
- Dashboard thống kê số bài, trạng thái, điểm trung bình và phân bố quyết định.
- Xem PDF, profile, lịch sử và toàn bộ báo cáo ngay trong WebUI.

## Cài đặt

Yêu cầu Python 3.11 trở lên.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Nếu project đã được cài trước khi chuyển sang Gemini Interactions API mới, nâng cấp SDK:

```bash
python -m pip install --upgrade "google-genai>=2.0,<3"
```

Điền Gemini API key trong `.env`:

```dotenv
AI_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.7-flash
```

Không có API key, WebUI vẫn dùng được để upload, quản lý và xem các review cũ; nút AI Review sẽ trả về lỗi cấu hình rõ ràng.

Nếu cần quay lại OpenAI, đổi cấu hình thành:

```dotenv
AI_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-5.5
```

## Chạy ứng dụng

```bash
source .venv/bin/activate
python run.py
```

Mở [http://127.0.0.1:8000](http://127.0.0.1:8000).

API documentation có tại [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Luồng sử dụng

1. Chọn **Upload bài báo** và tải PDF lên.
2. Mở paper card để kiểm tra profile tự động.
3. Chọn strictness, sau đó bấm **AI review**.
4. WebUI theo dõi job nền và cập nhật khi hoàn tất.
5. Mở báo cáo trong lịch sử review hoặc so sánh các chế độ ngay trên paper profile.
6. Artifact của mỗi lần chạy nằm tại `outputs/<paper_slug>/review_<id>_<strictness>/` nên không bị ghi đè.

## Dữ liệu

- SQLite: `data/review_agent.db`
- PDF upload: `data/uploads/`
- Review artifacts: `outputs/<paper_slug>/`

Database và PDF upload được bỏ qua bởi Git. Các PDF đã có ở thư mục gốc không bị sao chép hoặc thay đổi.

## AI review

Backend mặc định dùng Gemini Interactions API qua SDK `google-genai` với Structured Outputs. OpenAI Responses API vẫn được giữ như provider tùy chọn. Toàn văn PDF được trích xuất cục bộ rồi gửi cùng project instructions tới model đã cấu hình. Không upload bài báo nhạy cảm nếu chính sách dữ liệu của bạn không cho phép gửi nội dung tới nhà cung cấp AI.

Các review được kiểm tra trước khi lưu:

- Mọi điểm số nằm trong 1–5.
- Recommendation thuộc đúng năm nhãn hợp lệ.
- Số lượng strengths/changes Anh–Việt khớp nhau.
- `review_scores.json` được tạo từ cùng structured result dùng để render Markdown.

## Kiểm thử

```bash
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
```
