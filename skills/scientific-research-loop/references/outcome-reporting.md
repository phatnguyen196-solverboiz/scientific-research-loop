# Đối chiếu chỉ tiêu đã đăng ký với bản thảo

Sau khi sinh `claim-map.json`, dùng `scripts/audit_outcomes.py` để đối chiếu từng chỉ tiêu với biên nhận xác nhận, số đo và vị trí trong bài. Một giá trị từ vòng phát triển hoặc một lần chạy khác sẽ không đáp ứng yêu cầu cho chỉ tiêu xác nhận. Kết quả âm được ghi cùng ngưỡng đã đăng ký và cờ đạt/trượt. Nếu tập xác nhận chưa mở hoặc hỏng kỹ thuật, hồ sơ ghi lý do và trạng thái chưa đo được.

~~~sh
python skills/scientific-research-loop/scripts/audit_outcomes.py \
  --study studies/denoising --run evidence/reference \
  --claim-map paper/claim-map.json --crosswalk paper/outcome-crosswalk.json \
  --out runs/outcome-review.json
~~~

- Chỉ tiêu chính lấy trực tiếp từ `gates` trong giao thức đã khóa. Đăng ký chỉ tiêu phụ mới trong `reporting_endpoints` trước khi khóa. Mỗi mục có `id`, `condition`, `metric`, `stat` và `unit`.
- Với giao thức cũ đã mô tả chỉ tiêu bằng văn bản, có thể đối chiếu bằng một tài liệu crosswalk gắn hash giao thức và vị trí câu khai báo. Ghi rõ thao tác ánh xạ diễn ra sau nghiên cứu. Ví dụ trong repo ánh xạ kiểm tra xung liền kề, chuỗi thiên văn và phép bỏ bước làm trơn. Các ngưỡng định lượng chính của nghiên cứu đã có sẵn trong giao thức gốc.
- Khi bỏ chỉ tiêu phụ đã đo vì một lý do thực tế, `--dispositions` nhận tệp JSON ánh xạ ID sang lý do cụ thể. Hồ sơ ghi việc bỏ cùng lý do. Chỉ tiêu chính đã đo cần có vị trí trong bài. Xử lý nguyên nhân khi không tìm thấy chỉ tiêu trong đầu ra của evaluator.
- Đọc `outcome-audit.json` cùng bài. Hồ sơ kỹ thuật xác minh thông số và số liệu. Người phản biện kiểm tra xem phần văn bản diễn giải đúng kết quả và các lựa chọn thống kê phù hợp thiết kế hay chưa.

Mẫu lập báo cáo giữ cả các kết quả phụ và các trường hợp chưa đo. [Nghiên cứu đối chiếu giao thức với bài công bố của Chan và cộng sự](https://jamanetwork.com/journals/jama/fullarticle/198809)
