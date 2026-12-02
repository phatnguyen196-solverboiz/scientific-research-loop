---
name: scientific-research-loop
description: Điều phối nghiên cứu thực nghiệm từ chọn ý tưởng, thiết kế và kiểm định đến viết bài LaTeX/PDF. Chọn, dựng và kiểm tra biểu đồ từ dữ liệu, ảnh quan sát, sơ đồ và hình nhiều panel có thể truy nguyên.
---

# Điều phối nghiên cứu thực nghiệm

Bắt đầu từ câu hỏi của người nghiên cứu và loại bằng chứng có thể trả lời câu hỏi đó. Nếu còn thiếu dữ liệu thực, lập đề cương, hoặc chạy một mô phỏng được ghi nhãn khi phù hợp. Phân biệt rõ nghiên cứu tổng hợp tài liệu, mô phỏng có chân trị và đánh giá trên dữ liệu quan sát.

1. Đọc [cách lead đưa ra quyết định](references/lead-charter.md). Tạo hồ sơ ý tưởng có công trình gần nhất, khoảng trống có thể kiểm tra, giả thuyết cạnh tranh, phép thử bác bỏ, đối chứng và lý do chọn. Để người dùng giữ các ràng buộc ngành, dữ liệu, ngân sách và hội nghị họ đã nêu.
2. Theo [workflow vận hành](references/workflow.md). Khóa giao thức và dữ liệu đánh giá trước khi lựa chọn phương án. Lưu rõ giả định, đại lượng đo, cỡ hiệu ứng có ý nghĩa, độ bất định, phép kiểm tra phụ, đơn vị độc lập và ngân sách. Chạy thử trên dữ liệu phát triển. Giao nhiệm vụ có đầu vào và tiêu chí hoàn thành cho từng vai trò.
3. Sau mỗi lần thử, giữ mã, tham số, đầu vào, phiên bản, dữ liệu thô, kết quả và lý do chuyển vòng. Sửa một cơ chế có giả thuyết giải thích. Cho phép dừng vì thiếu bằng chứng, thất bại kỹ thuật, cạn ngân sách hay kết quả âm. Một lần xác nhận dành cho đúng phương án đã khóa. Tách lần phát lại cùng dữ liệu khỏi sự lặp lại độc lập.
4. Đọc [liêm chính và xuất bản](references/integrity.md) khi thiết kế và trước khi xuất bài. Viết từng kết quả từ phép đo có địa chỉ nguồn. Tách phần bàn luận khỏi dữ kiện, đối chiếu tài liệu với mệnh đề và ghi các phản chứng. Xuất bài theo định dạng người dùng hoặc địa điểm nộp yêu cầu và kiểm tra từng trang PDF.
   Dùng [đối chiếu chỉ tiêu với bản thảo](references/outcome-reporting.md) cho nghiên cứu có giao thức khóa. Kiểm tra bản nháp có cả các chỉ tiêu xác nhận đạt, trượt hoặc chưa đo và ghi lý do khi bỏ chỉ tiêu phụ.
5. Khi thiết kế hoặc sửa hình, đọc [chọn và kiểm tra hình khoa học](references/scientific-figures.md). Vẽ biểu đồ từ nguồn đã xác minh. Phân biệt ảnh quan sát, mô phỏng và minh họa trong chú thích. Dùng [bộ dựng hình](references/figure-renderer.md) và cấu hình kiểm tra dùng cho bản nộp. Với hình chuyên ngành, dùng thư viện phù hợp và giữ cùng yêu cầu về truy nguyên. Xem [đối chiếu các cải tiến với nghiên cứu gốc](references/figure-evidence-review.md) khi cần quyết định cách trình bày bất định hoặc so sánh nhiều panel.
6. Chạy vòng nghiên cứu bằng `python <đường-dẫn-skill>/scripts/loop.py --help`. Xuất bài bằng `python <đường-dẫn-skill>/scripts/export_paper.py --help`. Hai script dùng thư viện chuẩn Python. Bản PDF của bài cần Tectonic hoặc XeLaTeX. Bộ dựng hình có bộ phụ thuộc riêng.
7. Khi cần khảo sát xuất xứ thiết kế, xem [các tệp đã đọc ở 7 repo](references/repo-files.md). Ngưỡng, bộ lọc và số lần lặp của nghiên cứu mẫu áp dụng cho thí nghiệm đó.
