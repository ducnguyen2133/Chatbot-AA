# Chatbot-AA

Chatbot tư vấn tuyển sinh cho **Trường Đại học Công nghệ Thông tin và Truyền thông Thái Nguyên (ICTU)**, xây dựng bằng **[Rasa](https://rasa.com/)**. Hội thoại bằng **tiếng Việt**: tra cứu ngành học, điểm chuẩn, khối xét tuyển, học phí, v.v. từ cơ sở dữ liệu nội bộ; khi không khớp dữ liệu có thể bổ sung câu trả lời qua **Google Gemini**.

Giao diện chat dùng widget mã nguồn mở (tham khảo [Chatbot-Widget](https://github.com/JiteshGaikwad/Chatbot-Widget)), kết nối Rasa qua REST.

## Tính năng chính

- **NLU tiếng Việt**: pipeline DIET, nhận diện intent/entity (tên ngành, khối, điểm…).
- **Trả lời có cấu trúc**: truy vấn SQLite (`data/data_crawl.db`) theo ngành, nhóm ngành, điểm, tổ hợp môn.
- **LLM (tuỳ chọn)**: fallback / mở rộng câu trả lời bằng Gemini khi đặt biến môi trường `GEMINI_API_KEY`.
- **Widget web**: thư mục `Chatbot-Widget/` — chat realtime qua `localhost:5005`.

## Cấu trúc thư mục

| Thư mục / tệp | Mô tả |
|---------------|--------|
| `data/` | `nlu.yml`, `stories.yml`, `rules.yml`, `mapping.json`, `data_crawl.db` |
| `actions/` | Custom actions Python (`actions.py`) |
| `Chatbot-Widget/` | Frontend HTML/JS, trỏ tới `http://localhost:5005/webhooks/rest/webhook` |
| `convert/` | Script và nguồn dữ liệu CSV để build/tái tạo DB |
| `tests/` | `test_stories.yml`; script thử Gemini (`test_actions.py`) |
| `results/` | Báo cáo/hình ảnh đánh giá intent sau huấn luyện (nếu có) |
| `config.yml`, `domain.yml`, `endpoints.yml`, `credentials.yml` | Cấu hình Rasa |

Thư mục `models/` chứa bản build sau `rasa train` (các file `.tar.gz` thường không đưa lên git — xem `.gitignore`).

## Yêu cầu

- Python 3.8+ (khuyến nghị môi trường bạn dùng khi train Rasa 3.x)
- [Rasa](https://rasa.com/docs/installation/) và `rasa-sdk` cùng phiên bản tương thích
- Thư viện actions: `google-generativeai`, `pandas`, `unidecode`

Cài đặt gói cho action server (ví dụ):

```bash
pip install rasa rasa-sdk google-generativeai pandas unidecode
```

## Biến môi trường

1. Sao chép `.env.example` thành `.env` (hoặc export trực tiếp trong shell).
2. Điền `GEMINI_API_KEY` lấy từ [Google AI Studio](https://aistudio.google.com/apikey).

Khi chạy action server, đảm bảo process nhận được biến này (ví dụ `export GEMINI_API_KEY=...` trước khi `rasa run actions`).

## Huấn luyện mô hình

Trong thư mục gốc dự án:

```bash
rasa train
```

Sau khi train, model nằm trong `models/` (tên file dạng `*.tar.gz`).

## Chạy bot

Cần **hai** tiến trình: **action server** (port 5055) và **Rasa server** (port 5005).

**Linux / macOS** (hai terminal):

```bash
# Terminal 1 — action server (đặt GEMINI_API_KEY nếu dùng Gemini)
rasa run actions

# Terminal 2 — Rasa API + CORS cho widget
rasa run --enable-api --cors "*" --debug
```

**Windows:** có thể tham khảo `start_servers.bat` (kích hoạt `venv`, mở action server, Rasa, và HTTP server). Điều chỉnh đường dẫn `venv` và URL mở widget cho khớp (`Chatbot-Widget/` thay cho `web/` nếu cần).

**Widget:** phục vụ tĩnh thư mục chứa `index.html`, ví dụ:

```bash
cd Chatbot-Widget
python -m http.server 8000
```

Mở trình duyệt tại `http://localhost:8000` (hoặc đường dẫn tới `index.html`). CORS đã gợi ý trong `credentials.yml` cho `localhost:8000`.

## Kiểm thử

```bash
rasa test
rasa shell
```

## Lưu ý

- **Không** commit API key hay file `.env` vào git.
- Nếu clone repo mới: chạy `rasa train` nếu chưa có file model trong `models/`.
- Dữ liệu tuyển sinh có thể cần cập nhật theo năm; xem `convert/` để tái tạo DB nếu bạn thay CSV nguồn.

## Giấy phép

- Mã widget trong `Chatbot-Widget/` tuân theo giấy phép kèm theo thư mục đó (LICENSE).
- Phần Rasa/actions/domain do dự án quản lý — ghi rõ giấy phép nếu bạn phát hành công khai.
