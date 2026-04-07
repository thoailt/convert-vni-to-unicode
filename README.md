# Chuyển VNI Windows sang Unicode cho file PPTX

Script này dùng để chuyển nội dung trong file PowerPoint `.pptx` từ mã VNI Windows sang Unicode.

Mục đích chính là xử lý các slide cũ bị lỗi kiểu:

- `Muïc tieâu`
- `Tìm kieám`
- `thieát bò`
- `ñòa phöông`

Sau khi chuyển xong, text trong slide sẽ đọc được bình thường bằng Unicode.

## File chính

- `convert_vni_pptx.py`: script Python để chuyển mã

## Yêu cầu

- Python 3.10 trở lên
- File đầu vào phải là `.pptx`

Lưu ý:

- Script này xử lý trực tiếp trên XML bên trong file `.pptx`
- Script giữ nguyên file gốc, mặc định sẽ tạo file mới có hậu tố `_unicode`

## Cách dùng

### 1. Chuyển một file

```bash
python tools/convert_vni_pptx.py "03_TimKiem_SapXep.pptx"
```

Sau khi chạy xong, script sẽ tạo file mới:

```text
03_TimKiem_SapXep_unicode.pptx
```

### 2. Ghi đè lên file gốc

```bash
python tools/convert_vni_pptx.py "03_TimKiem_SapXep.pptx" --overwrite
```

Nên backup trước khi dùng cách này.

### 3. Chuyển cả thư mục

```bash
python tools/convert_vni_pptx.py "."
```

Script sẽ tìm tất cả file `.pptx` bên trong thư mục hiện tại và thư mục con.

## Script đang làm gì

Script mở file `.pptx` như file zip, đọc các file XML trong thư mục `ppt/`, tìm các đoạn text trong thẻ `<a:t>...</a:t>`, rồi thay mã VNI Windows bằng Unicode.

Để tránh bị đổi lặp 2 lần, script dùng placeholder tạm trong quá trình thay thế.

Ngoài bảng mã chính, script có thêm một vài quy tắc phụ để sửa các cụm từ thực tế thường gặp trong slide cũ.

## Giới hạn

- Script này dành cho `.pptx`, không dùng trực tiếp cho `.ppt`
- VNI Windows có một vài trường hợp mơ hồ nếu text gốc bị lưu sai quá nhiều
- Đã xử lý tốt cho các slide thực tế trong bộ bài giảng này, nhưng vẫn nên mở file ra kiểm tra lại sau khi chuyển
