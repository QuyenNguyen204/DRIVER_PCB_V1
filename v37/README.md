# DRIVER V3.7 MCU · Khoảng cách linh kiện quanh U1

[Project EasyEDA Pro](DRIVER-V3.7-MCU.epro2) · [So sánh trước và sau](Clearance.pdf) · [Khoảng cách](device-gaps.csv) · [Nguồn và RC](Review.pdf)

So với V3.6, dịch D4 lên 0,21 mm, C2 lên 0,18 mm để chừa chỗ cho D4, P1 sang trái 0,15 mm và lên 0,65 mm. Đi lại các kết nối bị ảnh hưởng. Giữ nguyên CN1–CN13 vì có đủ khoảng trống tại U1. Tọa độ trong moves.csv tính từ góc trái trên, Y hướng xuống. Danh sách bao gồm các thay đổi từ V3.5.

Đo theo hộp bao pad, nét in và biên linh kiện Top. D4–RA2 tăng từ 0,004 lên 0,214 mm. P1–D1 tăng từ 0 lên 0,2538 mm. Cả ba linh kiện đã dịch đều cách các linh kiện Top khác trên 0,10 mm theo mô hình này.

Kiểm tra hình học trên 1.033 pad, 213 net, 4.985 track, 638 via và 39 FILL không phát hiện hở, chập, đồng rời hay khoảng cách đồng khác net dưới 0,18 mm. Giữ 10 cặp RC trên Top, tuyến U5.1 → C25.1 → C26.1 và bus +85 V rộng danh định 4 mm gồm track và FILL. Xem [giới hạn của V3.6](../v36/README.md). Cần chạy lại DRC trong EasyEDA Pro. Chưa duyệt sản xuất vì khe pad Q2–Q9 chỉ 0,54 mm so với 1,25 mm, còn vùng cao áp cần rà theo ngưỡng 0,8 mm và chưa kiểm chứng nhiệt.

## Tạo lại từ lời giải đã lưu

Chạy từ thư mục gốc với Python, Shapely 2, NumPy, ReportLab và DejaVu Sans.

```sh
export PYTHONPATH=v3
python v36/build.py --v37
for f in v3/audit.py v36/verify.py v37/clearance.py; do
  python "$f" v37/DRIVER-V3.7-MCU.epro2 v3/sync/MCU/nets.csv || exit 1
done
```

Nếu cần tìm lời giải mới, chạy các lệnh dưới đây trước khi tạo lại. Chỉ thay v37/solution bằng v37/best khi số lỗi và chi phí đều bằng 0. Giữ bản sao lời giải cũ cho tới khi kiểm tra lại thành công.

```sh
export PYTHONPATH=v3
python v37/prepare.py
g++ -std=c++20 -O3 v37/local.cpp -o /tmp/solver37
/tmp/solver37 < v37/pins
```
