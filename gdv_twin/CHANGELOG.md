## 6.1.2
- Đọc supported_color_modes của HA để hiện dimmer dù đèn đang tắt.
- Nút độ sáng 10/25/50/75/100%, ±5%; bảng màu RGB, chọn màu tùy ý; nhiệt độ màu theo dải hỗ trợ; hiệu ứng theo effect_list.
- Kiểm tra khả năng và giá trị của entity trước khi gọi light.turn_on. Không thay đổi dữ liệu bố trí/quyền truy cập.

## 6.1.1
- Gán hoặc đổi entity từ popup; lọc theo loại thiết bị, nút lưu liên kết riêng và lưu toàn bộ mạch cùng phòng.
- Giữ lựa chọn ổn định khi cập nhật HA, hiển thị số entity và lỗi kết nối; không gửi lệnh trong demo.
- Sửa URL API Ingress với query/hash; tăng giới hạn đọc dữ liệu Core API và báo mã lỗi.

# 6.1.0 — Room Touch Controls
- Chạm vào vùng sàn hoặc nhãn phòng để mở popup, có nút phòng lớn dự phòng ở cột bên.
- Gộp vật thể chung entity hoặc mạch chưa gán thành một nhóm điều khiển; nút BẬT/TẮT, MỞ/DỪNG/ĐÓNG, preset và +/- thay cho thanh gạt.
- Tách chế độ chỉnh sửa khỏi giao diện sử dụng thường ngày; không ghi đè bố trí đã lưu.
- Giữ nguyên backend và mô hình V6.0, không mở thêm quyền.
 
# 6.0.0
- Tái sử dụng mô hình và góc nhìn V5.1.
- 64 thiết bị dựng sẵn theo hồ sơ KT-05, KT-06, KT-09 và nội thất V5.1.
- Biên tập 3D, gán entity theo nhóm mạch, lưu bố trí, điều khiển HA và cập nhật trạng thái.
- Ingress chỉ dành cho quản trị viên đã xác minh; cài riêng, không sửa HA Core.
- Chưa kiểm thử trên HA thật; chưa có camera trực tiếp và tổng quan hai nhà.
