# Hồ sơ nguồn dữ liệu

## Quan sát lịch sử

`data/sunspots.csv` chứa 309 quan sát hàng năm từ 1700 đến 2008. `YEAR` là năm và `SUNACTIVITY` là giá trị hoạt động vết đen Mặt Trời của chuỗi do statsmodels phân phối. Metadata ghi nguồn National Geophysical Data Center và xác định dữ liệu thuộc phạm vi công cộng. Bản sao trong repo giữ nguyên 2.944 byte của CSV tại commit `054a626210d919ebdd6296fa6b8d895f767bd544` trong statsmodels v0.14.4. [CSV phiên bản gốc](https://github.com/statsmodels/statsmodels/blob/054a626210d919ebdd6296fa6b8d895f767bd544/statsmodels/datasets/sunspots/sunspots.csv) · [Nguồn và quyền sử dụng](https://github.com/statsmodels/statsmodels/blob/054a626210d919ebdd6296fa6b8d895f767bd544/statsmodels/datasets/sunspots/data.py)

SHA-256 của tệp gốc là `f67889b1d9002cd5227f0e0ef54e35b419cdd85a31279adef6f73fb41e5c0a9b`. Từ gốc repo, lệnh sau tính lại giá trị này.

```sh
python -c "import hashlib,pathlib; print(hashlib.sha256(pathlib.Path('studies/denoising/data/sunspots.csv').read_bytes()).hexdigest())"
```

Evaluator xác minh dãy năm liên tục, rồi chuẩn hóa cả chuỗi bằng trung bình và độ lệch chuẩn tổng thể của chuỗi cố định. Nó thêm một phiên nhiễu độc lập cho mỗi seed, áp dụng hai phương pháp trên cùng đầu vào và so với chính chuỗi quan sát ban đầu. Đơn vị của MAE ở điều kiện `sunspots` là độ lệch chuẩn của chuỗi gốc. Cách xử lý này phù hợp cho một phép đo khôi phục tín hiệu ngoại tuyến. Suy luận dự báo theo thời gian cần một thiết kế và một phép chuẩn hóa khác.

## Thành phần mô phỏng

Các điều kiện `gaussian`, `impulse` và `burst` dùng tín hiệu nền nhân tạo có chân trị. Mỗi seed sinh hai thành phần hình sin, nhiễu Gaussian và các xung theo thiết kế. `burst` đặt nhiễu có cùng dấu trên hai điểm liên tiếp. Chuỗi `sunspots` dùng hình dạng thực và lỗi được tạo nhân tạo. Duy nhất bộ chuỗi quan sát lịch sử là dữ liệu lấy từ bên ngoài. [Evaluator](simulate.py) · [Thông số đã khóa](protocol.json)

## Tệp sinh ra

Mỗi `per_series.csv` có một hàng cho mỗi cặp điều kiện–seed. `baseline_mae`, `candidate_mae` và `without_final_mean_mae` dùng cùng đơn vị trong một điều kiện. `gain` bằng `baseline_mae − candidate_mae`. Giá trị dương biểu thị giảm sai số. Ở điều kiện Gaussian và nhiễu xung, các giá trị theo đơn vị biên độ của tín hiệu. SHA-256 cho các tệp đầu ra nằm trong `receipt.json` cạnh tệp CSV.
