# 0001 Database Selection

Date: 2026-07-02

## Status

Proposed

## Context

Hệ thống cần lưu trữ cả dữ liệu có cấu trúc (thông tin kênh, số liệu view, like, thông tin video) và dữ liệu phi cấu trúc hoặc cấu trúc lỏng (transcript, tag list, nhận xét thô của AI).

## Decision

Sử dụng kết hợp PostgreSQL cho dữ liệu cấu trúc (Channels, Videos, Metrics) và MongoDB cho dữ liệu phi cấu trúc.
Giai đoạn MVP có thể chỉ dùng PostgreSQL hỗ trợ kiểu dữ liệu JSONB để giảm thiểu độ phức tạp hạ tầng.

## Alternatives Considered

1. Chỉ dùng MongoDB: Phù hợp dữ liệu lỏng lẻo nhưng khó query phức tạp và join.
2. Chỉ dùng PostgreSQL: Tận dụng JSONB cho các trường dữ liệu động. Sẽ cân nhắc cho MVP để dễ setup.

## Consequences

Positive:
- Rõ ràng về lưu trữ, dễ dàng mở rộng.

Tradeoffs:
- Phức tạp hơn trong việc cài đặt và duy trì 2 loại database.

## Follow-Up

- Thống nhất schema cho bảng Videos và Channels.
