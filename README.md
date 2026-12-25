# Phan tich su chenh lech ve ty le va cham gay thuong vong giua thoi tiet bat loi va quang rao va su chenh lech theo nhom phuong tien tai Thanh pho New York nam 2022

## Cau hoi phan tich
Trong năm 2022 tại Thành phố New York, tỷ lệ vụ va chạm giao thông gây thương vong trong điều kiện thời tiết bất lợi thay đổi thế nào so với khi trời quang ráo, và ở nhóm phương tiện nào tỷ lệ này chênh lệch nhiều nhất giữa hai trạng thái thời tiết? 

## Nguon du lieu

## Cach chay

## Cau truc thu muc

## Danh sach lop

## Quyet dinh lam sach du lieu
- Dữ liệu tai nạn giao thông: 'Motor_Vehicle_Collisions_-_Crashes.csv'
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

- Dữ liệu thời tiết: 'LCD_USW00094728_2022.csv'
  - DATE: Tách thành 2 cột riêng "DATE": Chuyển về định dạng dd/mm/yyyy, "TIME": Làm tròn thành giờ chẵn HH:00 (VD: 16:05 -> 16:00)
  - HourlyPrecipitation: Ép thành kiểu 'float'. Chuyển đổi các giá trị 'T' (Trace) -> 0.0, giá trị < 0 -> NA
  - HourlyVisibility: Ép thành kiểu 'float'. Bỏ kí tự 'V' phía sau số, giá trị < 0 -> NA
  - HourlyWindSpeed: Ép thành kiểu 'float'. Chuyển đổi các giá trị giá trị < 0 -> NA
  - HourlyPresentWeatherType: Các ô có nan -> "khong hien tuong", các ô có hiện tượng -> "co hien tuong"


## Ket qua chinh
Tỷ lệ thương vong trong trạng thái thời tiết bất lợi: 37.7%
Tỷ lệ thương vong trong trạng thái thời tiết uang ráo: 37.86%
Chênh lệch của tỷ lệ thương vong khi bất lợi so với khi quang ráo: -0.16, 
Nhóm phương tiện có chênh lệch tỷ lệ thương vong giữa hai trạng thái thời tiết cao nhất: Xe bán tải van
Chênh lệch giữa hai trạng thái thời tiết cao nhất: 3.08

## Moi truong
