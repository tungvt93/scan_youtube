# 0002 LLM Provider

Date: 2026-07-02

## Status

Proposed

## Context

Cần lựa chọn một LLM API để đánh giá video và trích xuất keyword. Tiêu chí lựa chọn dựa trên chi phí, khả năng xử lý ngữ cảnh dài (nếu có transcript) và tốc độ.

## Decision

Sử dụng Google Gemini API làm lựa chọn mặc định.

## Alternatives Considered

1. OpenAI (GPT-4o): Tốt nhất về chất lượng suy luận nhưng chi phí có thể cao hơn.
2. Claude 3: Tốt cho context dài.

## Consequences

Positive:
- Gemini có context window lớn và thường có free-tier hoặc chi phí rẻ cho các model flash. Phù hợp xử lý hàng loạt video.

Tradeoffs:
- Cần tuân thủ format prompt cụ thể của Gemini để đảm bảo kết quả JSON ổn định.

## Follow-Up

- Khởi tạo Gemini API Key và viết prompt mẫu thử nghiệm.
