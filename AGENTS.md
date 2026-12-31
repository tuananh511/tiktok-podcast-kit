# Hướng dẫn cho người (hoặc AI) tiếp quản repo

Đọc file này, `PROGRESS.md`, rồi `docs/DEVELOP.md`. Đủ để bắt đầu.

## Mục tiêu, theo thứ tự

1. Ra được video hoàn chỉnh trên claude.ai gói Free, tốn ít token nhất có thể.
2. Bị giới hạn giữa chừng thì tiếp tục được, không mất việc đã làm.
3. Lời đọc nhẹ nhàng, cuốn hút như podcast, không giống quảng cáo.
4. Ai fork về cũng sửa được một phần mà không phải hiểu hết.

## Trước khi push

```sh
python -m unittest discover -s tests -v
python tools/package.py
```

## Nguyên tắc

- Script chỉ dùng thư viện chuẩn của Python và ffmpeg. Mỗi skill tự đủ trong thư mục của nó, không gọi file của skill kia, vì người dùng có thể cài riêng.
- Thêm chữ vào `SKILL.md` phải đáng số token nó tốn. Việc gì script làm được thì để script làm.
- Script in ra ít. Mọi dòng in ra đều vào ngữ cảnh của Claude.
- Giữ định dạng kit và các chữ `DONE`, `PARTIAL`, `ORDER`, `STOP` (xem `docs/DEVELOP.md`).
- File MP4 dưới 30 MB, vì đó có thể là giới hạn của gói Free.
- Không đưa clip, nhạc hay giọng đọc vào repo: giấy phép của chúng không cho phân phối lại rời.
- Chỉ ghi vào "Đã kiểm chứng" những gì đã thật sự chạy thử.
