# Bàn giao cho người phản biện

## Theo một con số về nguồn

1. Mở bản thảo và chọn mức giảm MAE ở điều kiện xung thưa. Tìm `spike_gain` trong bảng truy nguyên của bài. Bản ghi cho biết lần chạy, tập, điều kiện, đại lượng, thống kê, đơn vị, hash dữ liệu nguồn và cách làm tròn. [Bảng truy nguyên](../paper/claim-map.json)
2. Đọc `results.json` của đúng lượt xác nhận. Tìm `impulse / mae_gain / mean / amplitude`. Tính lại bằng trung bình cột `gain` của các hàng `impulse` trong CSV cùng thư mục. So kết quả với giá trị đầy đủ trước khi làm tròn. [Dữ liệu từng chuỗi](../evidence/reference/runs/confirm-001/per_series.csv) · [Các chỉ số](../evidence/reference/runs/confirm-001/results.json)
3. Xem hash phương án trong `selection.json` và `confirmed.json`, rồi kiểm tra lượt phát triển bị loại. Thử lệnh `verify` cùng một bản sao cục bộ đã sửa tệp dữ liệu để quan sát cách bộ điều phối báo sai khác. [Quyết định chọn](../evidence/reference/selection.json) · [Biên nhận của lượt xác nhận](../evidence/reference/confirmed.json)
4. Phát lại nghiên cứu theo README. Phiên bản Python, nền tảng và thời gian thực thi có thể làm các biên nhận giữa hai máy có hash khác nhau. Đối chiếu thiết kế, phương án, số liệu từng đơn vị và kết luận ở độ chính xác thích hợp. Phát lại cùng seed kiểm tra khả năng tái lập bằng tính toán. Lặp độc lập cần nguồn quan sát hoặc mẫu mới. [Lệnh tái lập](../README.md)

## Giá trị và phạm vi của bằng chứng

Đối chứng trong bộ cài lỗi chỉ dò xem con số có xuất hiện trong kết quả đã lưu. Phương pháp được thử còn đối chiếu ngữ cảnh và hash. Các lỗi được dựng có chủ đích, gồm cả nhầm đơn vị, điều kiện, phiên bản ứng viên và giá trị lấy từ một điều kiện khác. Bộ kiểm thử này chứng minh hành vi trên chính những trường hợp đã công khai. Ước lượng tỷ lệ lỗi trong bản thảo tự nhiên cần một tập định chuẩn do người độc lập gán nhãn. Bằng chứng số có thể đúng trong khi diễn giải khoa học vẫn sai. [Mã và dữ liệu kiểm thử](../evaluation/challenge.py)

Để đánh giá bản thảo như một nghiên cứu phương pháp, hãy xem xét độ hợp lý của các ngưỡng, mức độ mô phỏng phản ánh bài toán thực, khả năng rò rỉ tập xác nhận, sự phụ thuộc giữa các quan sát và cách chọn đối chứng. Code chạy ở quyền của người dùng và các hash phục vụ kiểm tra tính nhất quán cục bộ. Nếu nghiên cứu cần bảo quản bằng chứng độc lập, lưu manifest đã ký hoặc có xác nhận thời điểm tại một kho do bên khác quản lý. Mô hình vai trò trong ca mẫu được cài bằng script. Chất lượng của các LLM làm lead hoặc phản biện là câu hỏi nghiên cứu tiếp theo.

## Hồ sơ cần người chịu trách nhiệm xác nhận trước khi nộp

Người đứng tên đối chiếu bản thảo với hướng dẫn hiện hành của hội nghị, ghi phần đóng góp cụ thể, việc sử dụng AI, các xung đột lợi ích và tài trợ thực tế. Kiểm tra quyền công khai dữ liệu, tác phẩm được trích và mã đi kèm. Nếu nghiên cứu tiếp nối có đối tượng người, dữ liệu cá nhân hoặc quy trình thuộc quản lý đạo đức, xác định cơ sở sử dụng và phê duyệt cần thiết. Gói mẫu hiện dùng mô phỏng và một chuỗi số liệu thiên văn công cộng. [Hồ sơ dữ liệu](../studies/denoising/DATA.md) · [Quy trình liêm chính](../skills/scientific-research-loop/references/integrity.md)
