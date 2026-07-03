# YouTube Trending Scanner: Product Overview

## Goal
Tự động hóa quá trình thu thập, phân tích và đánh giá các video đang thịnh hành (trending) trên YouTube theo nhiều chủ đề khác nhau, sử dụng AI để khai thác thông tin và tìm kiếm các video tương tự có hiệu suất cao.

## Core Objectives
- **Thu thập tự động:** Định kỳ quét danh sách video trending trên YouTube theo các danh mục/chủ đề.
- **Phân tích bằng AI:** Sử dụng AI để đánh giá, chấm điểm video và trích xuất từ khóa quan trọng.
- **Mở rộng quy mô (Deep Scan):** Dựa trên từ khóa trích xuất, tự động tìm kiếm và quét thêm hàng loạt video liên quan đáp ứng tiêu chí khắt khe (> 100k view, trong 1-3 tuần gần đây).
- **Lưu trữ dữ liệu:** Xây dựng cơ sở dữ liệu chi tiết về video, kênh và các chỉ số liên quan.

## Technology Stack
- **Ngôn ngữ lập trình:** Python
- **Thu thập dữ liệu:** YouTube Data API v3
- **AI Engine:** Gemini API (default choice) cho chấm điểm và lấy keyword.
- **Cơ sở dữ liệu:** PostgreSQL (cho dữ liệu cấu trúc) và MongoDB (cho dữ liệu phi cấu trúc).
- **Lên lịch tác vụ:** APScheduler / Celery.
