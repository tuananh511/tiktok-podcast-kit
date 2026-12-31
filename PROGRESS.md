# Tiến độ

Cập nhật: 2026-12-31. Phiên bản: 1.0.0, chưa phát hành.

**Bước tiếp theo:** làm trọn một video thật trên claude.ai gói Free.

## Đã kiểm chứng

| Điều | Bằng cách nào |
|---|---|
| Kịch bản mẫu ra kit, nút chép hoạt động, vừa màn hình điện thoại | Chromium, rộng 390 px |
| Ghép video, dừng giữa chừng rồi làm tiếp, thiếu clip, clip quá ngắn, clip ngang, clip không đánh số | `tests/` và chạy tay, với clip **do ffmpeg sinh ra** |
| Cắt cảnh theo khoảng nghỉ trong giọng đọc | Âm thanh giả lập, **không phải giọng người** |
| Video 60 giây nặng 28,5 MB | Chạy tay với hình nhiều chi tiết |
| Dựng 47 giây mất khoảng 1 phút | Máy 2 nhân |
| Cài bằng marketplace | Claude Code 2.1.358, từ thư mục trên máy |

## Chưa kiểm chứng

- [ ] Clip Pexels thật, giọng ElevenLabs thật, nhạc thật.
- [ ] Tốc độ đọc 3,9 âm tiết mỗi giây dùng để ước tính thời lượng.
- [ ] Cả ba cách cài trên claude.ai, nhất là **Add marketplace** ở gói Free.
- [ ] Đính kèm nhiều file MP4 ở gói Free.
- [ ] GitHub Actions chưa chạy lần nào.
- [ ] Chạy script trên Windows và macOS.

## Ý tưởng

- Phụ đề chữ to khớp lời đọc.
- Lấy nhịp nhạc để chỉnh mốc cắt.
