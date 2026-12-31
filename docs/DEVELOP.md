# Phát triển tiếp

## Cấu trúc

```
.claude-plugin/           khai báo để claude.ai và Claude Code cài thẳng từ repo
skills/
  tiktok-kich-ban/        bước 1
    SKILL.md              hướng dẫn cho Claude: cách viết lời, tag, từ khoá Pexels
    scripts/build_kit.py  kịch bản rút gọn -> file kit HTML
  tiktok-ghep-video/      bước 2
    SKILL.md              hướng dẫn cho Claude: chạy gì, đọc kết quả thế nào
    scripts/make_video.py kit + clip + nhạc -> MP4
examples/                 một kịch bản mẫu và kit của nó
tests/                    test, tự sinh clip bằng ffmpeg
tools/package.py          kiểm tra và đóng gói .skill
```

Hai skill độc lập, chỉ gặp nhau ở **file kit**. Viết lại một bên vẫn dùng được bên kia nếu giữ đúng định dạng bên dưới.

## Vì sao tốn ít token

- Claude chỉ viết kịch bản một lần, ở dạng rút gọn. HTML, link và bảng cảnh do script sinh ra.
- Bước 2 chỉ là một lệnh. Claude không mở kit, không xem clip.
- Kit mang theo toàn bộ ngữ cảnh, nên bước 2 chạy ở cuộc trò chuyện mới, ngắn hơn.
- Mỗi cảnh dựng xong được lưu lại trong `ghep_work/`, chạy lại lệnh cũ thì làm tiếp.

`SKILL.md` viết bằng tiếng Anh vì ngắn token hơn tiếng Việt. Mỗi dòng thêm vào đó đều tốn token ở mọi lần dùng.

## Muốn đổi gì thì sửa ở đâu

| Muốn | Sửa |
|---|---|
| Giọng văn, cấu trúc lời đọc, tag ElevenLabs | `tiktok-kich-ban/SKILL.md` |
| Tốc độ đọc ước tính, giới hạn độ dài | `RATE`, `seconds`, `check` trong `build_kit.py`. Đổi độ dài thì sửa cả số từ trong `SKILL.md` |
| Giao diện kit, thêm nguồn clip hoặc nhạc | `CSS`, `page` trong `build_kit.py` |
| Khung hình, fps, trần 60 giây | `W, H, FPS, CAP` trong `make_video.py` |
| Tông màu | `fit_filter` trong `make_video.py` |
| Kiểu chuyển cảnh | `transition=fade` trong `make_video.py`, theo [danh sách của xfade](https://ffmpeg.org/ffmpeg-filters.html#xfade) |
| Âm lượng nhạc, giọng | `--music-lufs`, số `-15` ở phần giọng trong `make_video.py` |
| Dung lượng file | `-maxrate` trong `ENC` |
| Thêm phụ đề | Chưa có. Lời từng cảnh nằm ở `scenes[].text`, mốc cắt ở `ends` |
| Tên repo hoặc tài khoản | Tìm và thay `tuananh511/tiktok-podcast-kit`, sửa `.claude-plugin/` |

Tên skill phải trùng tên thư mục, và không được chứa "claude" hay "anthropic".

## Định dạng kit

File HTML có một khối `<script type="application/json" id="plan">`. Bước 2 chỉ đọc khối này:

```json
{
  "v": 1,
  "slug": "vi-sao-ta-hay-thuc-khuya",
  "meta": { "title": "…", "lang": "vi", "voice": "…", "music": "…", "caption": "…" },
  "total": 44.8,
  "scenes": [{ "text": "[softly] …", "q": ["từ khoá chính", "dự phòng"], "sec": 4.1 }]
}
```

`slug` đặt tên file video. `sec` là thời lượng ước tính, dùng để chia tỉ lệ các cảnh; có file giọng thì mốc cắt được kéo về khoảng nghỉ gần nhất. Thay đổi làm hỏng kit cũ thì tăng `v`.

## Dòng cuối của make_video.py

`SKILL.md` dựa vào chữ đầu của dòng cuối: `DONE`, `PARTIAL`, `ORDER`, `STOP`. Đổi hoặc thêm chữ thì sửa cả hai nơi và test.

## Chạy và thử

Cần Python 3.10 trở lên. Không phải cài thư viện nào; ffmpeg được tải tự động nếu máy chưa có.

```sh
python -m unittest discover -s tests -v
python skills/tiktok-kich-ban/scripts/build_kit.py --plan examples/plan.txt --out .
python skills/tiktok-ghep-video/scripts/make_video.py --in thu-muc-chua-kit-va-clip
```

Hai script chạy được không cần Claude.

## Phát hành

GitHub Actions chạy test và đóng gói mỗi lần push lên `main`. Khi đẩy tag `v*`, nó tạo Releases kèm hai file `.skill`:

```sh
git tag v1.0.0
git push origin v1.0.0
```

Trước đó cập nhật `CHANGELOG.md` và `PROGRESS.md`.

`plugin.json` cố ý không có `version`: khi đó mỗi commit trên `main` được coi là một bản mới, người cài bằng marketplace nhận được ngay. Thêm `version` thì phải nhớ tăng số, không thì họ không thấy cập nhật.
