# Gia Đình Vịt Smart Home 2.0 · Home Assistant App Repository
Phiên bản 3.0.0. Dành cho Home Assistant có Supervisor (HAOS). Bản công khai theo lựa chọn của chủ nhà. Chứa các ảnh floor plan V3 và tên entity; không chứa thông tin đăng nhập.

## Cài qua Repository
1. Repository: https://github.com/quocanhcgd/homeha
2. HA → Settings → Apps/Add-ons → Install app/Add-on Store → ⋮ → Repositories → thêm https://github.com/quocanhcgd/homeha.
3. Chọn Gia Đình Vịt Smart Home 2.0 → Install → Start. Xem Log.
4. Restart Home Assistant Core khi thuận tiện. Mở Central trên sidebar hoặc /gdv-v3-central/home.

## Local Add-on không cần Git hosting
Giải nén thư mục gdv_dashboard vào thư mục /addons/gdv_dashboard trên HA (Samba share hoặc phương tiện quản lý file). Refresh store → Local apps/add-ons → Install → Start.

## Điều cần biết
- Đây là bộ cài dashboard riêng, không phải cầu nối giữa hai server HA.
- Căn hộ mới chưa có entity thực; nhà Vòng dùng entity đã biết. Các custom card của nhà Vòng dựa trên HACS đã cài: Mushroom, WebRTC Camera, Sunsynk Power Flow.
- Giữ nguyên Overview và automation. Tự kiểm tra trước/sau qua Supervisor API; lưu bản sao configuration.yaml và hoàn tác nếu kiểm tra sau thất bại. Nếu phát hiện thay đổi đồng thời, dừng và không ghi đè.
- Không tự restart trừ khi bật tùy chọn restart_after_install. Không chạy khi khởi động HA.
- Không ghi đè bản V3 đã cài trước. Bản 3.0.0 chỉ hỗ trợ cài lần đầu; gỡ Add-on không xóa dashboard đã cài. Cần quy trình migration riêng cho bản nâng cấp.
- Quyền truy cập: ghi thư mục cấu hình HA và media; Supervisor API role homeassistant (kiểm tra/restart Core). Không cần tắt Protection Mode.
- Chưa thử trên HA thật hoặc build Docker thật; kiểm thử mô phỏng Python được cung cấp.
