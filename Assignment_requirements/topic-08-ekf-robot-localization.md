# TOPIC-08: Kết hợp Cảm biến IMU và Wheel Encoders Bằng Bộ lọc Kalman Mở rộng (EKF) Định vị Robot Di động

**Đối tượng nghiên cứu:** Hệ thống định vị vị trí và hướng xe tự hành
AGV trong nhà xưởng.

## 1. Bối cảnh Kỹ thuật

Định vị chính xác là điều kiện bắt buộc để xe tự hành hoạt động an toàn.
Nếu chỉ tích phân số đo từ encoder bánh xe (*dead-reckoning*), sai số do
trượt bánh và độ mòn lốp sẽ tích lũy theo thời gian khiến vị trí ước
lượng bị sai lệch nghiêm trọng (*drift*). Bộ lọc Kalman Mở rộng
(Extended Kalman Filter - EKF) cho phép kết hợp tối ưu giữa mô hình động
học xe, cảm biến đo góc quay bánh xe và cảm biến quán tính IMU (con quay
hồi chuyển Gyroscope và gia tốc kế Accelerometer).

## 2. Nhiệm vụ Thực hiện

### 2.1. Xây dựng mô hình không gian trạng thái phi tuyến rời rạc

$$
\mathbf{x}_k = f(\mathbf{x}_{k-1}, \mathbf{u}_k) + \mathbf{w}_k
$$

với trạng thái:

$$
\mathbf{x} = [x, y, \theta]^T
$$

và vector điều khiển vận tốc:

$$
\mathbf{u} = [v, \omega]^T
$$

### 2.2. Thiết lập phương trình đo lường cảm biến

$$
\mathbf{z}_k = h(\mathbf{x}_k) + \mathbf{v}_k
$$

với $\mathbf{z}_k$ gồm tốc độ góc từ IMU và tọa độ GPS giả lập/mốc thị
giác (Beacon).

### 2.3. Tuyến tính hóa mô hình bằng ma trận Jacobian

$$
\mathbf{F}_k =
\left.
\frac{\partial f}{\partial \mathbf{x}}
\right|_{\mathbf{x}_{k-1}}
$$

và

$$
\mathbf{H}_k =
\left.
\frac{\partial h}{\partial \mathbf{x}}
\right|_{\mathbf{x}_{k|k-1}}
$$

### 2.4. Cài đặt chu trình lặp EKF 2 bước

- Bước Dự đoán (Predict).
- Bước Cập nhật (Update) với ma trận hiệp phương sai sai số $P_k$.

## 3. Yêu cầu Mô phỏng & So sánh Đối chứng

- **Công cụ:** MATLAB hoặc Python.
- **Đối chứng (Baseline):** So sánh quỹ đạo thực tế (*Ground Truth*)
  với:
  1.  Phương pháp tích phân Odometry thuần túy.
  2.  Phương pháp lọc EKF kết hợp cảm biến.
- **Kịch bản thử nghiệm:** Robot chạy theo quỹ đạo hình số 8 trong thời
  gian 60 giây, bổ sung nhiễu trượt bánh xe ngẫu nhiên 5%. Vẽ elip độ
  tin cậy $2\\sigma$ (95% confidence ellipse) và biểu đồ sai số vị trí
  theo thời gian.

## 4. Tài liệu Tham khảo Chính

1.  S. Thrun, W. Burgard, and D. Fox, *Probabilistic Robotics*, MIT
    Press, 2005 (Ch. 3).
2.  R. Siegwart, I. R. Nourbakhsh, and D. Scaramuzza, *Introduction to
    Autonomous Mobile Robots*, MIT Press, 2011.
