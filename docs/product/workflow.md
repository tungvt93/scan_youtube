# YouTube Trending Scanner: Workflow

## 1. Quét Trending (Trending Scan)
- Kích hoạt định kỳ bằng Scheduler.
- Gọi YouTube Data API để lấy danh sách top trending video theo nhiều danh mục (Giải trí, Âm nhạc, Gaming, Tin tức...).
- Lấy metadata cơ bản: Lượt xem (views), lượt thích (likes), số lượng subscribers, thời gian đăng.

## 2. Phân tích bằng AI (AI Analysis)
- Đưa metadata của các video trending qua model AI (Gemini).
- Nhiệm vụ:
  1. Đánh giá và chấm điểm video dựa trên độ hấp dẫn, xu hướng.
  2. Rút trích các từ khóa (Keywords) chính.

## 3. Tìm kiếm và Lọc sâu (Deep Search)
- Sử dụng Keyword đã trích xuất để thực hiện gọi API tìm kiếm thêm video.
- Tiêu chí lọc khắt khe:
  - Views: > 100.000.
  - Upload Time: Trong vòng 1 đến 3 tuần gần đây.

## 4. Lưu trữ dữ liệu (Data Storage)
- Với mỗi video đạt chuẩn, thu thập thêm thông tin chi tiết và lưu vào Database.
- Schema lưu trữ:
  - Video Info: ID, Title, Description, URL.
  - Metrics: Views, likes, comments.
  - Channel Info: Name, ID, Subscribers.
  - AI Data: AI Score, Keywords, AI Summary.
