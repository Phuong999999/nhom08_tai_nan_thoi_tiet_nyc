# Phan tich su chenh lech ve ty le va cham gay thuong vong giua thoi tiet bat loi va quang rao va su chenh lech theo nhom phuong tien tai Thanh pho New York nam 2022

## Cau hoi phan tich
Trong năm 2022 tại Thành phố New York, tỷ lệ vụ va chạm giao thông gây thương vong trong điều kiện thời tiết bất lợi thay đổi thế nào so với khi trời quang ráo, và ở nhóm phương tiện nào tỷ lệ này chênh lệch nhiều nhất giữa hai trạng thái thời tiết? 

## Nguon du lieu
- **Nguồn dữ liệu tai nạn giao thông:** *Kaggle* (https://www.kaggle.com/datasets/tush32/motor-vehicle-collisions-crashes)
- **Nguồn dữ liệu thời tiết:** *National Centers for Environmental Information* (https://www.ncei.noaa.gov/access/search/datasets/local-climatological-data-v2/?esriMagicKey=dHA9MCN0dj04OGM1YWQyMCNsb2M9MTUxOTIzMjIjbG5nPTQxI3BsPTEyNTQwMTc2I2xicz0xNDoxODc3NTE2NDs2OjU2MjgwOTk1I2xuPVdvcmxk&endDate=2022-12-31T23:59:59&p=1&startDate=2022-01-01T00:00:00)
- **Giấy phép:** U.S. Government Works (dữ liệu mở của cơ quan chính phủ Hoa Kỳ)
## Cach chay

## Cau truc thu muc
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

## Danh sach lop

## Quyet dinh lam sach du lieu
- **Dữ liệu tai nạn giao thông:** 'Motor_Vehicle_Collisions_-_Crashes.csv'
  - "CRASH DATE": Chuyển về định dạng dd/mm/yyyy
  - "CRASH TIME": Làm tròn thành giờ chẵn HH:00 (VD: 16:05 -> 16:00)
  - "NUMBER OF PERSONS INJURED", "NUMBER OF PERSONS KILLED": Chuyển về kiểu 'int', các giá trị không hợp lệ trở thành NA
  - "VEHICLE TYPE CODE 1", "VEHICLE TYPE CODE 2", "VEHICLE TYPE CODE 3", "VEHICLE TYPE CODE 4", "VEHICLE TYPE CODE 5": Xóa khoảng trắng thừa, chuyển thành chữ thường
  - Nhóm chuẩn hóa cho "VEHICLE TYPE CODE":
    - xe con ca nhan: ("SEDAN", "4 DR SEDAN", "PASSENGER VEHICLE", "STATION WAGON/SPORT UTILITY VEHICLE", "SPORT UTILITY / STATION WAGON")
    - xe dich vu: ("TAXI", "LIVERY VEHICLE")
    - xe ban tai van: ("PICK-UP TRUCK, VAN")
    - xe tai dau keo: ("BOX TRUCK", "TRACTOR TRUCK DIESEL", "LARGE COM VEH6 OR MORE TIRES", "SMALL COM VEH4 TIRES")
    - xe buyt: ("BUS")
    - xe hai banh: ("BIKE")
    - con lai: ("UNKNOWN", "OTHER")

- **Dữ liệu thời tiết:** 'LCD_USW00094728_2022.csv'
  - DATE: Tách thành 2 cột riêng "DATE": Chuyển về định dạng dd/mm/yyyy, "TIME": Làm tròn thành giờ chẵn HH:00 (VD: 16:05 -> 16:00)
  - HourlyPrecipitation: Ép thành kiểu 'float'. Chuyển đổi các giá trị 'T' (Trace) -> 0.0, giá trị < 0 -> NA
  - HourlyVisibility: Ép thành kiểu 'float'. Bỏ kí tự 'V' phía sau số, giá trị < 0 -> NA
  - HourlyWindSpeed: Ép thành kiểu 'float'. Chuyển đổi các giá trị giá trị < 0 -> NA
  - HourlyPresentWeatherType: Các ô có nan -> "khong hien tuong", các ô có hiện tượng -> "co hien tuong"


## Ket qua chinh
- Tỷ lệ thương vong trong trạng thái thời tiết bất lợi: 37.7%
- Tỷ lệ thương vong trong trạng thái thời tiết uang ráo: 37.86%
- Chênh lệch của tỷ lệ thương vong khi bất lợi so với khi quang ráo: -0.16, 
- Nhóm phương tiện có chênh lệch tỷ lệ thương vong giữa hai trạng thái thời tiết cao nhất: Xe bán tải van
- Chênh lệch giữa hai trạng thái thời tiết cao nhất: 3.08

## Moi truong
