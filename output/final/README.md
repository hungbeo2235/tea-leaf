# Hướng dẫn đặt tệp trọng số mô hình

Tệp trọng số đã huấn luyện `best_swin_tea_leaf.pth` (~105 MB) vượt quá giới hạn **100 MB/tệp** của GitHub nên **không được lưu trực tiếp trong repository**.

## Cách cài đặt

1. Tải tệp `best_swin_tea_leaf.pth` từ mục **GitHub Releases**: `[Trang tải trọng số Swin-Tiny v1.0.0](https://github.com/hungbeo2235/tea-leaf/releases/tag/v1.0.0)`
2. Đặt tệp vào đúng thư mục này:

```text
output/final/best_swin_tea_leaf.pth
```

3. Kiểm tra lại cùng thư mục phải có sẵn:
   - `output/final/best_swin_tea_leaf.pth`
   - `output/final/class_indices.json` (đã có sẵn trong Git)

Sau đó có thể chạy ngay ứng dụng Web (`python web_app/server.py`) hoặc ứng dụng Desktop (`python app_demo.py`).
