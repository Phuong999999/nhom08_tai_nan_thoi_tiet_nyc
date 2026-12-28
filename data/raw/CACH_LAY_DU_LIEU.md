# Cách lấy dữ liệu thô (`data/raw/`)

Do tổng dung lượng dữ liệu thô vượt quá **200 MB**, các tệp dữ liệu gốc không được đính kèm trực tiếp trong gói nộp bài.

## Danh sách tệp dữ liệu
### Dữ liệu tai nạn giao thông
- **Nguồn:** `https://www.kaggle.com/datasets/tush32/motor-vehicle-collisions-crashes`
- **Kích thước:** `431 MB (431.044.768 bytes)`
- **Mã băm SHA-256:** `15A05C1D6FF1EB6D8299D47D56241303B08197D8F434C4DD2C2B4C0ABA2FC72A`
### Dữ liệu thời tiết
- **Nguồn:** `https://www.ncei.noaa.gov/access/search/datasets/local-climatological-data-v2/?esriMagicKey=dHA9MCN0dj04OGM1YWQyMCNsb2M9MTUxOTIzMjIjbG5nPTQxI3BsPTEyNTQwMTc2I2xicz0xNDoxODc3NTE2NDs2OjU2MjgwOTk1I2xuPVdvcmxk&endDate=2022-12-31T23:59:59&p=1&startDate=2022-01-01T00:00:00`
- **Kích thước:** `8.5 MB (8.457.360 bytes)`
- **Mã băm SHA-256:** `ED5D23FE6E0C3FD5DD05FDA6A4F6DE960CB49120B93E6B92B8895CFB07157B72`
### Nguồn dự phòng
**Link:** `https://drive.google.com/drive/folders/1TepzVkldC4spcxtzpmJP3ZafUY-9iCXZ?usp=sharing`
## Cách lấy dữ liệu
### Dữ liệu tai nạn giao thông
  - ***Bước 1.*** Truy cập đường dẫn ở phần Nguồn, chọn `Download`
  - ***Bước 2.*** Giải nén thư mục đã tải về và đặt tệp dữ liệu vào thư mục `data/raw/`
  - ***Bước 3.*** Đặt tên tệp thành `Motor_Vehicle_Collisions_-_Crashes.csv` (nếu chưa đúng)
### Dữ liệu thời tiết
  - ***Bước 1.*** Truy cập đường dẫn ở phần Nguồn
  - ***Bước 2.*** Ở mục `Where` nhập `Central Park, New York`, nhấn `Enter` rồi chọn `Download`
  - ***Bước 3.*** Đặt tệp dữ liệu đã tải về vào thư mục `data/raw/`
  - ***Bước 4.*** Đặt tên tệp thành `LCD_USW00094728_2022.csv` (nếu chưa đúng)

*Nếu không tải được theo cách trên thì có thể tải theo link dự phòng.*
## Hướng dẫn kiểm tra tính toàn vẹn sau khi tải
Sau khi tải và đặt tệp vào `data/raw/`, có thể kiểm tra lại mã băm SHA-256 bằng PowerShell:
```bash
Get-FileHash -Path "data/raw/[ten_tep.csv]" -Algorithm SHA256
```