# TikTok Podcast Kit

Hai skill cho Claude, biến một chủ đề thành video TikTok dọc dưới 1 phút kiểu podcast nhẹ nhàng: lời đọc thủ thỉ, clip nền từ Pexels, nhạc chill.

*Two Claude skills that turn a topic into a sub-60s vertical video: script, ElevenLabs prompt and Pexels shot list first, then automatic assembly. Built to use few tokens, so it works on the free plan.*

![File kit do skill 1 tạo ra](docs/images/kit.png)

**Trạng thái: dùng được, chưa thử với clip Pexels và giọng ElevenLabs thật.** Xem [PROGRESS.md](PROGRESS.md).

## Cách hoạt động

| Bước | Bạn đưa vào | Bạn nhận được |
|---|---|---|
| 1. `tiktok-kich-ban` | Chủ đề hoặc bài viết | File `kit_….html`: prompt giọng đọc, link tìm clip cho từng cảnh, link nhạc, caption |
| Bạn tự làm | Kit ở bước 1 | Clip `1.mp4`, `2.mp4`…, `music.mp3`, `voice.mp3` |
| 2. `tiktok-ghep-video` | Kit, clip, nhạc (và giọng đọc nếu có) | Video MP4 1080x1920, tối đa 60 giây |

Bạn phải tự tải clip vì gói Free của Claude không mở được Pexels.

## Cài vào claude.ai

Bật **Settings > Capabilities > Code execution and file creation** trước, rồi chọn một cách:

**Cách 1. Thêm repo làm nguồn plugin, tự cập nhật về sau.** Mở [claude.ai/plugins](https://claude.ai/plugins), chọn **Add > Add marketplace**, dán địa chỉ này, rồi cài `tiktok-podcast-kit`:

```
https://github.com/tuananh511/tiktok-podcast-kit
```

**Cách 2. Nhờ Claude cài.** Dán vào một cuộc trò chuyện mới, rồi bấm lưu trên hai file Claude gửi lại:

```
Clone https://github.com/tuananh511/tiktok-podcast-kit, chạy python3 tools/package.py,
rồi gửi tôi hai file .skill trong thư mục dist để tôi lưu thành skill. Không sửa nội dung.
```

**Cách 3. Tải file.** Lấy hai file `.skill` ở [Releases](../../releases), vào **Plugins > Add > Upload plugin**, tải lên từng file.

Chi tiết, cập nhật và gỡ lỗi: [docs/INSTALL.md](docs/INSTALL.md).

## Dùng

1. Gõ: *làm video TikTok về: vì sao ta hay thức khuya*. Claude gửi file kit.
2. Mở kit, làm theo từng mục để có clip, nhạc và giọng đọc.
3. Mở cuộc trò chuyện **mới**, đính kèm kit cùng các file, gõ *ghép video*.

Muốn tự lồng giọng thì viết thêm *không trộn giọng*. Hết lượt giữa chừng thì đợi rồi gõ *continue*.

Xem thử một kit: tải [file mẫu](examples/kit_vi-sao-ta-hay-thuc-khuya.html) về rồi mở bằng trình duyệt.

## Trước khi đăng video

- **Nhạc:** trên Pixabay, tránh bài có biểu tượng chiếc khiên (đã đăng ký Content ID). Giữ lại link bài nhạc. Không nguồn miễn phí nào bảo đảm tuyệt đối.
- **Giọng đọc:** gói miễn phí của ElevenLabs không cho dùng thương mại và yêu cầu ghi nguồn.
- **Clip:** không dùng người nhận ra được mặt trong nội dung tiêu cực, theo giấy phép Pexels.

## Skill làm gì khi chạy

Hai file Python, chạy trong môi trường tạo file của Claude. Chỉ đọc file bạn đính kèm, không gửi đi đâu. Lần duy nhất dùng mạng là cài `imageio-ffmpeg` từ PyPI khi môi trường không có sẵn ffmpeg.

## Fork và phát triển tiếp

Cứ tự nhiên fork. Giấy phép [MIT](LICENSE). Bắt đầu từ [docs/DEVELOP.md](docs/DEVELOP.md): muốn đổi gì thì sửa ở đâu, định dạng kit, cách thử và phát hành. Phiên làm việc AI đọc [AGENTS.md](AGENTS.md).
