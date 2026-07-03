# Đặc tả hệ thống phân tích và khai thác video YouTube Trending bằng AI

## 1. Giới thiệu (Introduction)
Hệ thống là một giải pháp tự động hóa bằng Python, sử dụng trí tuệ nhân tạo (AI) để liên tục thu thập, phân tích và đánh giá các video đang thịnh hành (trending) trên YouTube theo nhiều chủ đề khác nhau. Mục tiêu của hệ thống là khám phá các video tiềm năng, trích xuất từ khóa cốt lõi và mở rộng tìm kiếm các video tương tự đạt tiêu chuẩn hiệu suất cao (lượt xem lớn, thời gian đăng gần đây).

## 2. Mục tiêu cốt lõi (Core Objectives)
- **Thu thập tự động:** Định kỳ quét danh sách video trending trên YouTube theo các danh mục/chủ đề.
- **Phân tích bằng AI:** Sử dụng AI để đánh giá, chấm điểm video và trích xuất từ khóa quan trọng.
- **Mở rộng quy mô (Deep Scan):** Dựa trên từ khóa trích xuất, tự động tìm kiếm và quét thêm hàng loạt video liên quan đáp ứng tiêu chí khắt khe.
- **Lưu trữ dữ liệu:** Xây dựng cơ sở dữ liệu chi tiết về video, kênh và các chỉ số liên quan để phục vụ mục đích khai thác sau này.

## 3. Kiến trúc và Công nghệ (Architecture & Technology Stack)
- **Ngôn ngữ lập trình:** Python
- **Thu thập dữ liệu (Data Ingestion):** YouTube Data API v3 (hoặc các thư viện scraping/API không chính thức nếu cần vượt giới hạn quota).
- **Trí tuệ nhân tạo (AI Engine):** Tích hợp với các LLM API (VD: OpenAI, Gemini, Claude) để phân tích metadata (tiêu đề, mô tả, transcript/phụ đề) nhằm chấm điểm và lấy keyword.
- **Cơ sở dữ liệu (Database):**
  - PostgreSQL / MySQL (cho dữ liệu cấu trúc: thông tin kênh, thông tin video, điểm số).
  - MongoDB (tùy chọn, cho dữ liệu phi cấu trúc như danh sách tags, transcript thô).
- **Lên lịch tác vụ (Task Scheduling):** Celery + Redis / RabbitMQ hoặc APScheduler / Cronjob để quét liên tục.

## 4. Luồng xử lý dữ liệu (Data Workflow)

### Bước 1: Quét Trending (Trending Scan)
- Kích hoạt định kỳ (ví dụ: mỗi 4 giờ, 12 giờ).
- Gọi API để lấy danh sách top trending video theo nhiều danh mục (Giải trí, Âm nhạc, Gaming, Tin tức, v.v.).
- Lấy metadata cơ bản: Lượt xem (views), lượt thích (likes), số lượng người đăng ký kênh (subscribers/followers), thời gian đăng (upload time).

### Bước 2: Phân tích bằng AI (AI Analysis)
- Đưa metadata của các video trending (Title, Description, Tags, và Transcript nếu có) qua model AI.
- **Nhiệm vụ của AI:**
  1. Đánh giá và chấm điểm (Scoring) video dựa trên độ hấp dẫn, xu hướng, và tiềm năng viral.
  2. Rút trích các từ khóa (Keywords) chính và xu hướng cốt lõi của video.

### Bước 3: Tìm kiếm và Lọc sâu (Deep Search & Filtering)
- Sử dụng các Keyword đã trích xuất ở Bước 2 để thực hiện gọi API tìm kiếm thêm video (càng nhiều càng tốt).
- **Tiêu chí lọc khắt khe:**
  - Lượt xem (Views): > 100.000.
  - Thời gian tải lên (Upload Time): Nằm trong khoảng 1 đến 3 tuần gần đây.

### Bước 4: Lưu trữ dữ liệu (Data Storage)
- Với mỗi video đạt tiêu chuẩn ở Bước 3, tiến hành thu thập thêm thông tin chi tiết và lưu vào Database.
- **Cấu trúc dữ liệu lưu trữ (Data Schema):**
  - **Video Info:** Video ID, Tiêu đề, Mô tả, URL.
  - **Metrics:** Lượt xem, lượt thích, bình luận.
  - **Channel Info:** Tên kênh, Channel ID, Lượng người theo dõi (Followers/Subscribers).
  - **Time:** Thời gian tải lên (Upload Time), Thời gian crawl.
  - **AI Data:** Điểm số AI đánh giá, Keywords đã dùng để tìm ra video này, Nhận xét tóm tắt của AI (nếu có).

## 5. Yêu cầu phi chức năng (Non-Functional Requirements)
- **Hoạt động liên tục (Continuous Scanning):** Hệ thống cần chạy ngầm 24/7 (Daemon process / Background job).
- **Quản lý Quota API:** Do YouTube API có giới hạn, hệ thống cần có cơ chế xoay vòng API Key (API Key Rotation) hoặc kết hợp kỹ thuật scraping an toàn.
- **Xử lý lỗi (Error Handling):** Có cơ chế retry khi gọi API thất bại, lưu log chi tiết để dễ dàng gỡ lỗi (debugging).
- **Tối ưu hóa (Optimization):** Cần xử lý bất đồng bộ (Asynchronous - `asyncio`, `aiohttp`) để tăng tốc độ tìm kiếm và đánh giá video hàng loạt.

## 6. Lộ trình phát triển đề xuất (Proposed Roadmap)
- **Giai đoạn 1:** Xây dựng module kết nối YouTube API, quét trending và lưu vào DB cục bộ.
- **Giai đoạn 2:** Tích hợp AI (OpenAI API / Gemini) để chấm điểm và lấy keyword.
- **Giai đoạn 3:** Xây dựng module Deep Search dựa trên keyword và các bộ lọc thời gian/views.
- **Giai đoạn 4:** Tối ưu hóa hệ thống để chạy liên tục, quản lý proxy/API keys và xây dựng Dashboard hiển thị (tùy chọn - sử dụng Streamlit hoặc FastAPI + Vue/React).
