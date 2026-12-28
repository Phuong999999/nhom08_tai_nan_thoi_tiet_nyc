# Phân tích chênh lệch tỷ lệ va chạm có thương vong giữa thời tiết bất lợi và thời tiết quang ráo, theo tổng thể và theo nhóm phương tiện  tại thành phố New York vào năm 2022

## Câu hỏi phân tích
Trong năm 2022 tại Thành phố New York, tỷ lệ vụ va chạm giao thông gây thương vong trong điều kiện thời tiết bất lợi thay đổi thế nào so với khi trời quang ráo, và ở nhóm phương tiện nào tỷ lệ này chênh lệch nhiều nhất giữa hai trạng thái thời tiết? 

## Nguồn dữ liệu
- **Nguồn dữ liệu tai nạn giao thông:** *Kaggle* (https://www.kaggle.com/datasets/tush32/motor-vehicle-collisions-crashes)
- **Nguồn dữ liệu thời tiết:** *National Centers for Environmental Information* (https://www.ncei.noaa.gov/access/search/datasets/local-climatological-data-v2/?esriMagicKey=dHA9MCN0dj04OGM1YWQyMCNsb2M9MTUxOTIzMjIjbG5nPTQxI3BsPTEyNTQwMTc2I2xicz0xNDoxODc3NTE2NDs2OjU2MjgwOTk1I2xuPVdvcmxk&endDate=2022-12-31T23:59:59&p=1&startDate=2022-01-01T00:00:00)
- **Giấy phép:** U.S. Government Works (dữ liệu mở của cơ quan chính phủ Hoa Kỳ)
## Cách chạy
### **Bước 1. Sao chép kho mã (nếu chưa có trên máy)**
```bash
git clone [https://github.com/Phuong999999/nhom08_tai_nan_thoi_tiet_nyc.git](https://github.com/Phuong999999/nhom08_tai_nan_thoi_tiet_nyc.git)
cd nhom08_tai_nan_thoi_tiet_nyc
```
### **Bước 2. Tạo và kích hoạt môi trường ảo**
```bash
python -m venv .venv
```
```bash
.venv\Scripts\Activate.ps1 # Windows PowerShell
.venv\Scripts\activate.bat # Windows Command Prompt
source .venv/bin/activate # macOS / Linux
```
*Lưu ý: Nếu PowerShell báo `running scripts is disabled on this system`*
Chạy một lần lệnh sau rồi kích hoạt lại:
```bash
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```
### **Bước 3. Cài đặt thư viện**
```bash
pip install -r requirements.txt
```
### **Bước 4. Đặt dữ liệu thô vào `data/raw/`**
Tải dữ liệu theo hướng dẫn trong `CACH_LAY_DU_LIEU.md` rồi đặt vào `data/raw/`.
Đặt lại tên thư mục nếu chưa đúng:
- Dữ liệu tai nạn giao thông: `Motor_Vehicle_Collisions_-_Crashes.csv`
- Dữ liệu thời tiết: `LCD_USW00094728_2022.csv`

*Lưu ý: Không sửa tệp thô bằng tay - kể cả mở bằng Excel rồi lưu lại vì có thể làm mất khả năng chạy.*
### **Bước 5. Chạy bộ kiểm thử**
```bash
pytest -q
```
Kết quả mong đợi:
```bash
................                                                                                                                         [100%]
16 passed in 5.66s
```
- Kiểm thử không cần kết nối mạng và không cần tệp nào trong `data/`. 
- Dữ liệu cho kiểm thử nằm trong `tests/du_lieu_mau/`, mỗi tệp dưới `100 KB`.
- Chỉ chuyển sang bước chạy toàn bộ chương trình khi kiểm thử không còn lỗi.
### **Bước 6. Chạy chương trình**
```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```
Nếu cần chạy riêng từng giai đoạn theo thứ tự:
```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```
Kết quả mong đợi:
```bash
[xong] nap
[xong] lam-sach
[xong] phan-tich
[xong] bieu-do
```
- Chạy thành công trả về mã thoát `0`, hoàn thành trong vòng `67.7` giây và không cần kết nối mạng. 
- Khi có lỗi sẽ in thông báo rõ tệp nào, cột nào và thoát với mã khác `0`.
### **Bước 7. Kiểm tra kết quả**
| Đường dẫn cần kiểm tra | Tệp / Nội dung bên trong | Cách kiểm tra đạt yêu cầu |
| --- | --- | --- |
| `ket_qua/tom_tat.json` | Tệp JSON chứa các chỉ số thống kê chính | Mã hóa UTF-8, đầy đủ các khóa bắt buộc (13 khóa). |
| `ket_qua/nhat_ky.log` | Nhật ký thực thi (ghi bằng `logging`) | Có ghi rõ thời điểm bắt đầu/kết thúc, số dòng vào, số dòng ra, số dòng bị loại và lý do của từng giai đoạn. |
| `ket_qua/hinh/` | `h1_thuong_vong_theo_trang_thai_thoi_tiet.png` <br> `h2_thuong_vong_theo_dieu_kien_thoi_tiet.png` <br> `h3_thuong_vong_theo_phuong_tien_va_trang_thai_tt.png` <br> `h4_co_cau_nhom_phuong_tien_gay_thuong_vong.png` | Hiển thị rõ nét (độ phân giải tối thiểu 150 dpi), có đầy đủ tiêu đề, nhãn trục, đơn vị và chú giải. |
| `ket_qua/bang/` | `b1_tong_hop_theo_trang_thai_thoi_tiet.csv` <br> `b2_tong_hop_theo_nhom_dieu_kien_thoi_tiet.csv` <br> `b3_tong_hop_theo_nhom_phuong_tien_va_trang_thai_thoi_tiet.csv` <br> `b4_tong_hop_co_cau_nhom_phuong_tien_bat_loi.csv` | Mở đọc bình thường. |
| `data/interim/` | Dữ liệu trung gian `tai_nan_sach.csv`, `thoi_tiet_sach.csv` | Được sinh tự động trong quá trình chạy; dữ liệu gốc trong `data/raw/` giữ nguyên không bị chỉnh sửa. |
| `data/processed/` | Dữ liệu sạch `du_lieu_gop.csv` | Được sinh tự động trong quá trình chạy; dữ liệu gốc trong `data/raw/` giữ nguyên không bị chỉnh sửa. |

## Cấu trúc thư mục
```text
nhom08_tai_nan_thoi_tiet_nyc/
|-- README.md           # ban mo ta du an, cac muc bat buoc o muc 6.1
|-- PHAN_CONG.md        # bang phan cong va so commit tung thanh vien
|-- requirements.txt    # phu thuoc, ghim phien ban chinh xac
|-- cau_hinh.yaml       # moi duong dan va tham so, khong ghi trong ma
|-- chay.py             # diem vao duy nhat cua chuong trinh
|-- .gitignore
|-- data/
|   |-- raw/              # du lieu goc, CHI DOC, khong bao gio sua
|   |-- external/         # bang tra cuu lay tu nguon ngoai
|   |-- interim/          # du lieu trung gian, sinh ra tu ma
|   `-- processed/        # du lieu sach, dung cho khau phan tich
|-- src/
|   `-- nyc_crash_weather/
|       |-- __init__.py       # xuat sau ham cong khai o muc 5.2
|       |-- cau_hinh.py       # doc cau_hinh.yaml, kiem tra gia tri
|       |-- lop_co_so.py      # lop truu tuong va lop dung chung
|       |-- nap.py            # lop va ham nap du lieu
|       |-- lam_sach.py       # lop va ham lam sach
|       |-- phan_tich.py      # lop va ham tong hop, tra loi cau hoi
|       `-- bieu_do.py        # lop va ham ve bieu do
|-- tests/
|   |-- du_lieu_mau/          # tep nho dung cho kiem thu, duoi 100 KB
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                 # bieu do xuat ra, dinh dang png
|   |-- bang/                 # bang ket qua, dinh dang csv
|   |-- tom_tat.json          # cac so lieu chinh, khuon o muc 5.4
|   `-- nhat_ky.log           # nhat ky lan chay gan nhat
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md    # y nghia, don vi, mien gia tri tung cot
```

## Danh sách lớp
| Tên lớp | Tệp chứa lớp | Trách nhiệm |
| :------ | :----------- | :---------- |
| CauHinhDuAn | `cau_hinh.py` | Đọc và kiểm tra cau_hinh.yaml |
| BoNapDuLieu | `lop_co_so.py` | Định nghĩa giao diện cho quá trình nạp dữ liệu |
| NapTuCsv | `nap.py` | Nhận đường dẫn file csv, lấy dữ liệu từ file và trả vê dataFrame |
| BoKiemTraDauVao | `lop_co_so.py` | Kiểm tra dữ liệu đầu vào bao gồm phát hiện bảng rỗng, thiếu cột và cột toàn giá trị thiếu |
| BoLamSachDuLieu | `lop_co_so.py` | Định nghĩa giao diện cho quá trình làm sạch dữ liệu |
| TaiNan | `lam_sach.py` | Làm sạch dữ liệu về tai nạn giao thông |
| ThoiTiet | `lam_sach.py` | Làm sạch bộ dữ liệu thời tiết và gán cột trạng thái thời tiết |
| ThongKe | `lam_sach.py` | Thống kê và phân loại các dòng đã xử lý sau khi làm sạch |
| BoPhanTich | `lop_co_so.py` | Định nghĩa giao diện phân tích dữ liệu để trả lời câu hỏi thứ nhất |
| PhanTichThuongVong | `phan_tich.py` | Phân tích thông tin để trả lời vế 1 của câu hỏi phân tích: tỷ lệ thương vong của thời tiết bất lợi và quang ráo |
| PhanTichPhuongTien | `phan_tich.py` | Phân tích thông tin để trả lời vế 2 của câu hỏi phân tích: tìm nhóm phương tiện có tỷ lệ gây thương vong cao nhất khi thời tiết bất lợi |
| BoTraLoi | `phan_tich.py` | Chạy PhanTichThuongVong và PhanTichPhuongTien sau đó tổng hợp câu trả lời |
| BoTongHop | `phan_tich.py` | Tạo bảng thống kê từ cột đã gộp |
| BoVeBieuDo | `lop_co_so.py` | Định nghĩa giao diện cho quá trình vẽ biểu đồ |
| TrinhVeBieuDo | `bieu_do.py` | Vẽ và lưu 4 biểu đồ |

## Quyết định làm sạch dữ liệu
- **Dữ liệu tai nạn giao thông:** `Motor_Vehicle_Collisions_-_Crashes.csv`
  - `CRASH DATE`: Chuyển về định dạng `dd/mm/yyyy`
  - `CRASH TIME`: Làm tròn thành giờ chẵn `HH:00` (VD: 16:05 -> 16:00)
  - `NUMBER OF PERSONS INJURED`, `NUMBER OF PERSONS KILLED`: Chuyển về kiểu `int`, các giá trị không hợp lệ trở thành `NA`
  - `VEHICLE TYPE CODE 1`, `VEHICLE TYPE CODE 2`, `VEHICLE TYPE CODE 3`, `VEHICLE TYPE CODE 4`, `VEHICLE TYPE CODE 5`: Xóa khoảng trắng thừa, chuyển thành chữ thường
  - Nhóm chuẩn hóa cho `VEHICLE TYPE CODE`:
    - xe con ca nhan: (`sedan`, `4 dr sedan`, `passenger vehicle`, `station wagon/sport utility vehicle`, `sport utility / station wagon`)
    - xe dich vu: (`taxi`, `livery vehicle`)
    - xe ban tai van: (`pick-up truck`, `van`)
    - xe tai dau keo: (`box truck`, `tractor truck diesel`, `large com veh6 or more tires`, `small com veh4 tires`)
    - xe buyt: (`bus`)
    - xe hai banh: (`bike`)
    - con lai: (`unknown`, `other`)

- **Dữ liệu thời tiết:** `LCD_USW00094728_2022.csv`
  - `DATE`: Tách thành 2 cột riêng `DATE`: Chuyển về định dạng `dd/mm/yyyy`, `TIME`: Làm tròn thành giờ chẵn `HH:00` (VD: 16:05 -> 16:00)
  - `HourlyPrecipitation`: Ép thành kiểu `float`. Chuyển đổi các giá trị `T` (Trace) -> `0.0`, giá trị < 0 -> `NA`
  - `HourlyVisibility`: Ép thành kiểu `float`. Bỏ kí tự `V` phía sau số, giá trị < 0 -> `NA`
  - `HourlyWindSpeed`: Ép thành kiểu `float`. Chuyển đổi các giá trị giá trị < 0 -> `NA`
  - `HourlyPresentWeatherType`: Các ô có nan -> `khong hien tuong`, các ô có hiện tượng -> `co hien tuong`

## Kết quả chính
- Tỷ lệ thương vong trong trạng thái thời tiết bất lợi: 37.7%
- Tỷ lệ thương vong trong trạng thái thời tiết uang ráo: 37.86%
- Chênh lệch của tỷ lệ thương vong khi bất lợi so với khi quang ráo: -0.16, 
- Nhóm phương tiện có chênh lệch tỷ lệ thương vong giữa hai trạng thái thời tiết cao nhất: Xe bán tải van
- Chênh lệch giữa hai trạng thái thời tiết cao nhất: 3.08

## Môi trường
- **Ngôn ngữ:** Python 3.13.5
- **Thư viện chính:** cài đặt theo file `requirements.txt`
- **Hệ điều hành kiểm thử:** Windows 10/11