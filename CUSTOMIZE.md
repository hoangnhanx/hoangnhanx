# Customize the animated pixel dashboard

Chỉnh nội dung trong `profile.config.json`, sau đó chạy:

```powershell
python scripts/make_pixel_dashboard.py
```

## Thêm nội dung

- `identity`: tên, vai trò, chuyên môn, motto và GitHub.
- `heroSignals.items`: các tín hiệu/focus hiện ở hero.
- `overview.items`: các thẻ tổng quan. Mỗi thẻ có `label`, `value`, `status`.
- `domains.items`: các domain bảo mật.
- `arsenal.items`: công cụ theo dạng `{ "label": "PYTHON", "level": 75 }`.
- `projects.items`: các project/lab.
- `projects.journey`: các hoạt động học tập.

Generator tự giới hạn số item theo kích thước dashboard hiện tại để layout không bị vỡ. Khi cần thêm loại section mới, chỉ cần thêm renderer mới trong `scripts/make_pixel_dashboard.py`; nội dung vẫn nằm trong `profile.config.json`.
