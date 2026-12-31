# Cài đặt và gỡ lỗi

Cài và tải file lên làm trên web hoặc ứng dụng máy tính. Cài xong thì dùng được cả trên điện thoại, vì skill lưu theo tài khoản.

## Chọn cách nào

| Cách | Cập nhật | Ghi chú |
|---|---|---|
| 1. Add marketplace | Tự động nếu bật **Sync automatically**, hoặc bấm **Check for updates** | Repo riêng tư thì phải kết nối GitHub với Claude trước |
| 2. Nhờ Claude cài | Làm lại khi có bản mới | Cần bật internet cho việc tạo file. Repo phải công khai |
| 3. Tải từ Releases | Tải lại khi có bản mới | Chắc chắn nhất, không cần mạng trong Claude |

Tài liệu của Anthropic không nói rõ cách 1 có đủ trên gói Free hay không. Không thấy nút **Add marketplace** thì dùng cách 2 hoặc 3.

Chỉ dùng **một** cách. Cài hai lần thì Claude thấy hai skill giống nhau. Đang có bản cài tay mà muốn chuyển sang cách 1 thì xoá bản cũ trước.

## Kiểm tra đã cài được

Mở cuộc trò chuyện mới, gõ `/` và tìm `tiktok-kich-ban`, `tiktok-ghep-video`.

## Claude Code

```sh
claude plugin marketplace add tuananh511/tiktok-podcast-kit
claude plugin install tiktok-podcast-kit@tuananh511-tiktok
```

## Gỡ lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| Không thấy mục skill, hoặc bị mờ | Bật **Code execution and file creation** trong Settings > Capabilities |
| Claude trả lời thường, không dùng skill | Gọi thẳng tên: *dùng skill tiktok-kich-ban…* |
| Cách 2: Claude không clone được | Bật internet cho việc tạo file trong Settings > Capabilities, hoặc dùng cách 3 |
| Không đính kèm được clip | Tải bản HD, không lấy 4K. Gói Free có thể giới hạn 30 MB mỗi file. Vẫn không được thì nén các clip thành file `.zip` |
| `STOP … ffmpeg is not available` | Bật internet cho việc tạo file để Claude tự cài ffmpeg |
| Gõ *continue* mà báo thiếu file | Môi trường đã bị xoá. Đính kèm lại kit, clip và nhạc |
| Cảnh cắt lệch lời đọc | Đính kèm `voice.mp3` khi ghép. Không có giọng thì thời lượng chỉ là ước tính |

## Gỡ

Trang **Plugins**, mở mục đã cài, menu ba chấm, chọn **Remove** hoặc **Delete**. Skill không để lại gì trên máy bạn.
