# Từ điển dữ liệu
Mô tả ý nghĩa, đơn vị, miền giá trị của từng cột

## Dữ liệu tai nạn giao thông: 'Motor_Vehicle_Collisions_-_Crashes.csv'

Tên cột                          | Kiểu dữ liệu | Đơn vị   | Miền giá trị                   | Ý nghĩa                           |
---------------------------------|--------------|----------|--------------------------------|-----------------------------------|
"CRASH DATE"                     | 'str'        | Không có | "dd/mm/yyyy"                   | Ngày xảy ra tai nạn.              |
"CRASH TIME"                     | 'str'        | Không có | "H:M"                          | Giờ xảy ra tai nạn.               |
"NUMBER OF PERSONS INJURED"      | 'int'        | Người    | số nguyên (>= 0)               | Tổng số người bị thương.          |
"NUMBER OF PERSONS KILLED"       | 'int'        | Người    | số nguyên (>= 0)               | Tổng số người tử vong.            |
"VEHICLE TYPE CODE 1"            | 'str'        | Không có | Thuộc 1 trong 7 nhóm chuẩn hóa | Loại phương tiện thứ 1            |
"VEHICLE TYPE CODE 2"            | 'str'        | Không có | Thuộc 1 trong 7 nhóm chuẩn hóa | Loại phương tiện thứ 2            |
"VEHICLE TYPE CODE 3"            | 'str'        | Không có | Thuộc 1 trong 7 nhóm chuẩn hóa | Loại phương tiện thứ 3            |
"VEHICLE TYPE CODE 4"            | 'str'        | Không có | Thuộc 1 trong 7 nhóm chuẩn hóa | Loại phương tiện thứ 4            |
"VEHICLE TYPE CODE 5"            | 'str'        | Không có | Thuộc 1 trong 7 nhóm chuẩn hóa | Loại phương tiện thứ 5            |

Quy tắc làm sạch:
  - "CRASH DATE": Chuyển về định dạng dd/mm/yyyy
  - "CRASH TIME": Làm tròn thành giờ chẵn HH:00 (VD: 16:05 -> 16:00)
  - "NUMBER OF PERSONS INJURED", "NUMBER OF PERSONS KILLED": Chuyển về kiểu 'int', các giá trị không hợp lệ trở thành NA
  - "VEHICLE TYPE CODE 1", "VEHICLE TYPE CODE 2", "VEHICLE TYPE CODE 3", "VEHICLE TYPE CODE 4", "VEHICLE TYPE CODE 5": Xóa khoảng trắng thừa, chuyển thành chữ thường

Nhóm chuẩn hóa cho "VEHICLE TYPE CODE":
    - XE_CON_CA_NHAN: ("SEDAN", "4 DR SEDAN", "PASSENGER VEHICLE", "STATION WAGON/SPORT UTILITY VEHICLE", "SPORT UTILITY / STATION WAGON")
    - XE_DICH_VU: ("TAXI", "LIVERY VEHICLE")
    - XE_BAN_TAI_VAN: ("PICK-UP TRUCK, VAN")
    - XE_TAI_DAU_KEO: ("BOX TRUCK", "TRACTOR TRUCK DIESEL", "LARGE COM VEH6 OR MORE TIRES", "SMALL COM VEH4 TIRES")
    - XE_BUYT: ("BUS")
    - XE_HAI_BANH: ("BIKE")
    - CON_LAI: ("UNKNOWN", "OTHER")

## Dữ liệu thời tiết: 'LCD_USW00094728_2022.csv'

Tên cột                    | Kiểu dữ liệu | Đơn vị   | Miền giá trị         | Ý nghĩa                                |
---------------------------|--------------|----------|----------------------|----------------------------------------|
"DATE"                     | 'str'        | Không có | "dd/mm/yyyyTHH:MM:SS"| Thời điểm quan trắc khí tượng.         |
"HourlyPrecipitation"      | 'float'      | mm/h     | số thực (>= 0)       | Lượng mưa theo giờ.                    |
"HourlyVisibility"         | 'float'      | km       | số thực (>= 0)       | Tầm nhìn xa theo giờ.                  |
"HourlyWindSpeed"          | 'float'      | m/s      | số thực (>= 0)       | Tốc độ gió theo giờ.                   |
"HourlyPresentWeatherType" | 'str'        | Không có | Mã hiện tượng NOAA   | Loại hình thời tiết hiện tại theo giờ. |
"DailySnowDepth"           | 'float'      | mm       | số thực (>= 0)       | Độ dày tuyết hàng ngày.                |

Quy tắc làm sạch:
  - DATE: Tách thành 2 cột riêng "DATE": Chuyển về định dạng dd/mm/yyyy, "TIME": Làm tròn thành giờ chẵn HH:00 (VD: 16:05 -> 16:00)
  - HourlyPrecipitation: Ép thành kiểu 'float'. Chuyển đổi các giá trị 'T' (Trace) -> 0.0, dưới ngưỡng -> 0.0, giá trị < 0 -> NA
  - HourlyVisibility: Ép thành kiểu 'float'. Bỏ kí tự 'V' phía sau số, dưới ngưỡng -> 0.0, giá trị < 0 -> NA
  - HourlyWindSpeed: Ép thành kiểu 'float'. Chuyển đổi các giá trị dưới ngưỡng -> 0.0, giá trị < 0 -> NA
  - DailySnowDepth: Ép thành kiểu 'float'. Chuyển đổi các giá trị 'T' (Trace) -> 0.0, dưới ngưỡng -> 0.0, giá trị < 0 -> NA
  - HourlyPresentWeatherType: Các ô có nan -> "quang rao", các ô có hiện tượng -> "bat loi"
  
