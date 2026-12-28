# DRIVER V3.6 MCU · Kiểm tra bố trí và đường đồng

[Project](DRIVER-V3.6-MCU.epro2) · [Hình phóng to](Review.pdf) · [Cặp RC](RC.csv) · [Vị trí đã điều chỉnh](moves.csv)

Từ V3.5 MCU, giữ nguyên schematic, mã linh kiện, BOM, số chân và tên net. Tọa độ trong moves.csv tính theo mm từ góc trái trên, Y hướng xuống. U5 chuyển từ (10, 23) đến (12, 22). C24 chuyển sang (29, 29). C25 xoay 270°, tâm (7,1 mm, 37,64 mm), chân dương ở trên. C26 ở (18,6 mm, 34 mm).

- Bottom đi từ U5.1 qua C25.1 đến C26.1. Bốn via 0,35/0,70 mm quanh chân xuyên lỗ C26.1 ghép lên Top. Top đi dọc cạnh trái rồi cạnh trên tới Q2, Q4, Q6 và Q8. Hai tụ mắc song song với nguồn. Thứ tự chỉ đường đi của đồng. C26 không phân cực.
- Bề rộng danh định 4 mm dùng track 2,50 mm và FILL cố định cùng net, cùng lớp. Khi sửa phải dịch cả FILL. Kiểm tra vùng đồng phủ dải 3,99 mm liên tục quanh tim tuyến chính, chưa trừ lỗ khoan. Các nhánh chân Drain và C29 dùng track 2 mm. Nhánh đo R1 nhỏ hơn. Không lấy 4 mm làm định mức dòng cho hai cầu chạy đồng thời.
- 10 cặp R và C đặt trên Top. Kiểm tra được đường liên tục trên Top giữa pad ra điện trở, pad tín hiệu tụ và U1. C16 và C27 mỗi tụ phục vụ hai chân U1 theo sơ đồ. Tụ mắc xuống GND. RC.csv ghi khoảng cách thẳng giữa tâm pad tín hiệu tụ và chân MCU gần nhất, không phải chiều dài dây. Nhánh phụ tới diode và điểm đo có thể đổi lớp. Các tụ nguồn C9–C14, C17–C22 giữ ở Bottom.
- Hình học 1.033 pad, 213 net, 4.943 track, 642 via và 39 FILL. Kiểm tra không phát hiện chập, hở, đồng rời hoặc khoảng cách khác net dưới 0,18 mm. Không thay thế DRC, Import Changes, kiểm tra chữ in, cơ khí, cách điện, EMI và thử nhiệt. Cần rà khoảng hở thân D4/RA2 và D1/P1. Khe pad TO-220 vẫn 0,54 mm so với yêu cầu 1,25 mm. Các đoạn cao áp gần chân và nhánh C29 chưa đạt đầy đủ khoảng cách 0,8 mm. Chưa xác nhận khả năng chịu 6 A/pha, 12 A trong 100 ms lúc khởi động. Kiểm tra BOM C26 ghi 100 nF nhưng mã DE2E3KY472MA3BM02F có ký hiệu 472 thường là 4,7 nF.

## Tạo lại từ lời giải đã lưu

Dùng Python, Shapely 2, NumPy, ReportLab, DejaVu Sans và Poppler. Chạy tại gốc kho. fixed chứa các tuyến công suất và R–C, solution chứa nhánh đã đi dây trên lưới 0,1 mm. build.py loại đoạn thừa và tính lại độ rộng theo khoảng trống trước khi xuất. setup.py là dữ liệu chuẩn bị vị trí và tuyến cố định, không cần chạy để xuất từ mốc đã lưu.

```sh
export PYTHONPATH=v3
python v36/build.py
python v3/audit.py v36/DRIVER-V3.6-MCU.epro2 v3/sync/MCU/nets.csv
python v36/verify.py v36/DRIVER-V3.6-MCU.epro2 v3/sync/MCU/nets.csv
pdftoppm -scale-to 2100 -png -singlefile v36/Review.pdf v36/Review
```
