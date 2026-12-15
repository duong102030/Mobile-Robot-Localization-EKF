# Định vị AGV bằng EKF trong Python

Mô phỏng [Topic 08](Assignment_requirements/topic-08-ekf-robot-localization.md) với robot hai bánh chủ động độc lập, nhìn từ trên xuống. Đơn vị là m, s và rad. Gốc tọa độ ở giao điểm số 8. Góc hướng đo từ trục x, chiều dương ngược chiều kim đồng hồ.

## Chạy thử

Đã thử trên Python 3.12. Khi cài lần đầu, chạy tại thư mục dự án.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
~~~

Mỗi lần mở terminal mới, kích hoạt môi trường rồi chạy các lệnh sau.

~~~bash
source .venv/bin/activate
python main.py --gif
python -m unittest -v
python benchmark.py
~~~

- Mở **outputs/robot.gif** để xem 60 giây mô phỏng phát nhanh 4 lần. Mũi tên trắng là hướng thật. Đường chấm là quỹ đạo chuẩn, nét cam đứt là odometry và nét xanh là EKF. Dùng **python main.py --live** để xem ở tốc độ gần thời gian thực khi máy có giao diện đồ họa và backend như TkAgg.
- **outputs/comparison.png** hiển thị ba quỹ đạo, beacon màu xám, elip 95% mỗi 3 s, hình phóng to lúc 45 s và sai số theo thời gian. Đường EKF có thể che đường thực khi chúng sát nhau.
- **outputs/run.csv** lưu cả 1.201 mẫu. Sau thời gian là ba bộ pose (thực, odometry, EKF), tốc độ góc hai bánh, gyro, tọa độ beacon và 9 phần tử P theo hàng. NaN chỉ mẫu không có phép đo.
- Chạy **python main.py** nếu chỉ cần PNG và CSV. Mỗi lần chạy ghi đè các tệp cùng tên. Dùng thư mục riêng cho mỗi thí nghiệm để tránh nhầm GIF cũ.

~~~bash
python main.py --seed 8 --slip 0 --out outputs/ideal
python main.py --no-beacon --out outputs/gyro
python main.py --no-gyro --out outputs/beacon
python main.py --seed 12 --slip 0.10 --gif --out outputs/slip10
~~~

## Đọc mã theo luồng dữ liệu

### 1. Tạo chuyển động thật trong localization.py

Hàm reference đặt $s=2\pi t/60$, $x_r=5\sin s$, $y_r=2\sin(2s)$. Lấy đạo hàm theo thời gian để tính vận tốc tiếp tuyến và tốc độ quay.

$$
v=\sqrt{\dot x_r^2+\dot y_r^2},\qquad
\omega=\frac{\dot x_r\ddot y_r-\dot y_r\ddot x_r}{v^2}.
$$

Hàm simulate lấy lệnh ở giữa mỗi khoảng 0,05 s, tích phân bằng motion. Kiểm tra xe về gần gốc lúc 30 và 60 s. Xe xuất phát với hướng $\mathrm{atan2}(4,5)$ đã biết, nên $P_0=0$. Đây là mô phỏng động học phẳng với lệnh lý tưởng. Chưa mô hình hóa mô-men động cơ, ma sát tiếp xúc hay bộ điều khiển bám đường.

### 2. Sinh dữ liệu cảm biến và chạy đối chứng

Khoảng cách hai bánh $L=0.48$ m, bán kính $r=0.09$ m. Tốc độ tiếp tuyến hai bánh là $v_L=v-L\omega/2$, $v_R=v+L\omega/2$. Mô hình hóa trượt bằng sai lệch giữa chuyển động thực và số đo encoder. Mỗi bánh tại mỗi bước cho số đo $\dot\phi_i=(v_i/r)(1+\epsilon_i)$, với $\epsilon_i$ Gaussian độc lập, trung bình 0, độ lệch chuẩn 0,05. Đây là quy ước cho “5%” trong đề, có thể có mẫu vượt 5%. Mô hình này chưa xét trượt kéo dài.

$$
B=\begin{bmatrix}1/2&1/2\\-1/L&1/L\end{bmatrix},\qquad
b=r[\dot\phi_L,\dot\phi_R]^T,\qquad u_e=Bb.
$$

Odometry tích phân trực tiếp $u_e$. Bộ lọc nhận cùng encoder, gyro 20 Hz với độ lệch chuẩn 0,025 rad/s và beacon 1 Hz với độ lệch chuẩn 0,15 m mỗi trục. Beacon giả lập cung cấp tọa độ tuyệt đối. Không truyền pose thật vào estimate. Gia tốc kế chỉ xuất hiện trong phần bối cảnh của đề nên chưa sử dụng.

### 3. Xử lý gyro trước khi dự đoán

Mục 2.2 có một điểm cần giải thích khi bảo vệ. Cùng một pose $X=[x,y,\theta]^T$ có thể ứng với nhiều tốc độ quay. Vì vậy không thể suy ra số đo gyro tức thời chỉ từ X. Giữ ba trạng thái như mục 2.1 và tách phép đo thành hai phần.

- $z_g=H_g u+n_g$, $H_g=[0,1]$. Hiệu chỉnh vận tốc tạm thời trước khi dự đoán pose. Nếu bắt buộc dùng một hàm đo chỉ phụ thuộc trạng thái cho cả hai cảm biến, cần thống nhất với giảng viên về việc thêm $\omega$ vào trạng thái.
- $z_b=H_b X+n_b$, $H_b=[I_2\;0]$. Cập nhật pose sau khi dự đoán.

Ước lượng hiệp phương sai vận tốc từ tốc độ bánh đo được, $M=B\,\mathrm{diag}((0.05b_L)^2,(0.05b_R)^2)B^T$ ở mức trượt mặc định. Hàm correct dùng $(u_e,M)$ với $H_g,R_g=0.025^2$ để thu được $(u,M_c)$. Giữ cả tương quan giữa v và tốc độ quay khi hai bánh có tốc độ khác nhau.

### 4. Dự đoán EKF và Jacobian

Đặt $a=\theta+\omega\Delta t/2$, $d_x=v\Delta t\cos a$, $d_y=v\Delta t\sin a$. Cộng $[d_x,d_y,\omega\Delta t]^T$ vào pose, chuẩn hóa góc về $[-\pi,\pi)$.

$$
F=\begin{bmatrix}1&0&-d_y\\0&1&d_x\\0&0&1\end{bmatrix},\qquad
G=\Delta t\begin{bmatrix}\cos a&-d_y/2\\\sin a&d_x/2\\0&1\end{bmatrix}.
$$

$$
P^-=FPF^T+GM_cG^T.
$$

### 5. Cập nhật khi có beacon

Hàm correct áp dụng chung cho cả hai phép đo tuyến tính. Với beacon, dùng $m=X^-$, $C=P^-$, $H=H_b$, $R=0.15^2 I_2$.

$$
K=CH^T(HCH^T+R)^{-1},\quad m^+=m+K(z-Hm).
$$

$$
A=I-KH,\qquad C^+=ACA^T+KRK^T.
$$

Dạng Joseph giúp duy trì tính bán xác định dương của hiệp phương sai. Khi thiếu beacon, giữ kết quả dự đoán. Beacon có thể chỉnh cả hướng thông qua tương quan giữa vị trí và góc trong P.

## Phân tích kết quả

Sai số tức thời là $e_k=\sqrt{(\hat x_k-x_k)^2+(\hat y_k-y_k)^2}$. Tính $\mathrm{RMSE}=\sqrt{\sum_k e_k^2/N}$ cho từng lần chạy. benchmark.py lấy trung bình RMSE của 30 lần chạy với seed từ 0 đến 29, giữ nguyên dữ liệu cảm biến giữa các cấu hình cùng seed.

| Cảm biến | RMSE trung bình (cm) |
|---|---:|
| Encoder | 39,96 |
| Encoder + gyro | 15,19 |
| Encoder + beacon | 8,09 |
| Encoder + gyro + beacon | 5,77 |

Gyro giúp giảm lỗi hướng do chênh lệch tốc độ bánh. Beacon giới hạn tích lũy sai số vị trí. Một lần cập nhật có thể làm sai số tức thời tăng vì beacon cũng nhiễu. Các con số chỉ áp dụng cho mô hình và thông số trên.

Với trị riêng $\lambda_i$ của khối vị trí $P_{xy}$, bán trục elip là $c\sqrt{\lambda_i}$, hướng theo vector riêng. Trong Gaussian hai chiều, xác suất bên trong là $1-\exp(-c^2/2)$. Vì thế $c=2$ bao phủ khoảng 86,5%. Mức 95% dùng $c=\sqrt{5.991}$ theo [bảng chi bình phương NIST, 2 bậc tự do](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3674.htm). Đây là mức lý thuyết theo mô hình hiệp phương sai.
