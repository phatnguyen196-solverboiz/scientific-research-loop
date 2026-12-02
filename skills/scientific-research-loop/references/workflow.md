# Workflow từ ý tưởng đến bản thảo

| Chặng | Quyết định chuyên môn | Hồ sơ để nhóm khác kiểm tra |
|---|---|---|
| Khảo sát và chọn ý tưởng | So sánh các phương án bằng giá trị câu hỏi, bằng chứng gần nhất, tính khả thi và giá trị của kết quả âm | Câu hỏi tra cứu, thời điểm, nguồn, đoạn hoặc trang, lựa chọn và ý tưởng bị loại |
| Thiết kế | Nêu giả thuyết chính và đối nghịch, đơn vị độc lập, đối chứng mạnh, thước đo, ngưỡng có ý nghĩa, thất bại và ngân sách | Giao thức có phiên bản, nguồn dữ liệu, quyền sử dụng, quy tắc chia, mã đánh giá và kế hoạch kiểm định |
| Pilot | Dùng dữ liệu phát triển để thử đường chạy, độ tin cậy phép đo, lỗi biên, dữ liệu thiếu và cách đối chứng vận hành | Kiểm tra đầu vào, đầu ra mẫu, chi phí và quyết định sửa thiết kế trước khi khóa |
| Phát triển | Mỗi lần thử có một thay đổi, một dự đoán và một kết quả có thể khiến nhóm bỏ phương án | Nhật ký mọi nhánh, cấu hình, SHA-256, lỗi, dữ liệu từng đơn vị, phản biện và lý do dừng hoặc đi tiếp |
| Xác nhận | Khóa đúng phiên bản ứng viên đủ điều kiện. Chỉ đánh giá một lần trên tập xác nhận đã đăng ký | Quyết định chọn, mã phiên bản, biên nhận, các chỉ số chính và kiểm tra phụ |
| Phản biện và tái lập | So đối chứng, gỡ từng thành phần, đổi điều kiện và tìm một phản ví dụ. Kiểm tra bằng lần phát lại sạch, rồi đề xuất lặp trên mẫu độc lập | Bảng độ nhạy, sai số, bất đồng, kết quả âm và phạm vi suy luận |
| Viết và xuất | Đi từ bảng kết quả đã xác minh đến phương pháp, bàn luận, mở đầu và cuối cùng mới viết tóm tắt | Manuscript, bảng nối phát biểu với lần chạy, LaTeX, PDF, tài liệu tham khảo và khai báo liên quan |

Lập danh sách hình song song với bảng kết quả. Chọn hình theo mệnh đề, kiểm định và đơn vị độc lập. Dùng [hướng dẫn hình khoa học](scientific-figures.md) để kiểm tra từng panel trước khi đưa vào bài, kể cả hình kết quả âm và hình bổ sung. Lưu tệp chỉnh sửa được, ảnh đã xuất, chú thích và bảng truy nguyên cùng bản thảo. [Lệnh dựng hình và mẫu](figure-renderer.md)

## Quy tắc chọn phép thử tiếp theo

Trước pilot có thể sửa thiết kế và ghi rõ phiên bản. Khi bắt đầu vòng phát triển, khóa dữ liệu đánh giá, baseline, mã chấm điểm và tiêu chí chọn. Mục tiêu thực tiễn có thể là lợi ích tối thiểu hoặc không thua kém. Chọn phía và đơn vị của độ chênh trước khi quan sát kết quả. Với chuỗi thời gian chia theo thời gian hoặc đơn vị hợp lý. Với nhiều ảnh của cùng một bệnh nhân hay nhiều lần đo của một cá thể, chia theo cá thể và ước lượng sai số ở đúng cấp. Cỡ mẫu nên dựa trên công suất hoặc độ chính xác mong muốn, hoặc giải thích giới hạn tài nguyên của nghiên cứu thăm dò.

Tách score công cụ, độ lớn hiệu ứng, độ bất định và ý nghĩa thực tế. Khi có nhiều phép thử xác nhận, đăng ký cách xử lý bội kiểm định hoặc thứ tự các tiêu chí. Phép thử bổ sung sau khi xem kết quả mang nhãn thăm dò. Nếu không còn ngân sách hay thử nghiệm có giá trị thông tin, tóm tắt kết quả hiện có. Với thiết kế định tính, thay các ngưỡng số bằng tiêu chí mã hóa, kiểm tra đối chiếu và bằng chứng phủ định tương ứng. Bộ thực thi Python kèm theo dành cho thí nghiệm định lượng.

## Chạy bằng Python

Tại gốc repo mẫu, dùng Python 3.10 trở lên. Mỗi lần phát lại dùng thư mục đầu ra riêng. Từ bản skill cài riêng, thay `run.py` bằng đường dẫn đến `scripts/loop.py`. Dữ liệu riêng tư nên được giữ trên hạ tầng đã được phép sử dụng.

~~~bash
python run.py cycle --study studies/denoising --out runs/first
python run.py verify --study studies/denoising --out runs/first
python paper/build.py --run runs/first --destination runs/manuscript --pdf
~~~

Khi bắt đầu từ một hướng nghiên cứu rộng, chạy `prepare --study <thư-mục-study> --out runs/ideas` để lưu hồ sơ `research-proposal.json` và dừng để rà tài liệu, quyền dữ liệu và đề cương. Khi giao thức đã khớp ý tưởng được duyệt, dùng `cycle --proposal runs/ideas/research-proposal.json` với thư mục đầu ra mới. Lệnh `cycle` lưu bản thảo Markdown và LaTeX trong `manuscript/`.

Để điều khiển thủ công, dùng `freeze`, `dev --method methods/name.json --reason "..."`, `select --run-id dev-001 --reason "..."` và `confirm` kèm `--study` và `--out` cho từng lệnh. `verify` kiểm tra digest, nguồn, liên kết ứng viên và bản thảo đã niêm phong. Một pilot lỗi cũng tiêu ngân sách. Khi xác nhận gặp lỗi sau khi đã giữ chỗ, thư mục `runs/confirm-001` giữ nguyên. Lập biên bản kỹ thuật, công bố nguyên nhân và quyết định có cần mẫu xác nhận mới. Sau sự cố tiến trình, kiểm tra nhật ký và tiến trình sở hữu `.active` trước khi gỡ dấu khóa bị bỏ lại. Giữ bản sao trạng thái ban đầu.

## Hợp đồng cho nghiên cứu mới

- `brief.json` lưu `ideas` gồm `id` và câu hỏi, lý do bằng chứng sẵn có, cùng tài nguyên được dùng. `protocol.json` lưu `study_id`, `idea_id`, `question`, `baseline`, `selection_rule`, `max_dev_runs`, `runner`, `frozen_files` và `gates`. Tất cả tệp dữ liệu, evaluator, mã được nó import, cấu hình tiền xử lý và bảng ánh xạ claim ảnh hưởng tới kết quả cần có trong danh mục khóa. Dữ liệu lớn có thể dùng manifest bất biến và kiểm tra hash từng phần ngay trong evaluator.
- `agents.json` chọn chương trình cho từng vai trò `lead`, `designer`, `proposer`, `critic`, `writer` và tùy chọn `ideator`. Mỗi chương trình nhận một JSON trên stdin gồm `role`, `instructions` và `input` rồi trả đúng một JSON trên stdout. Xem schema trong `scripts/researchloop/agents.py` và cấu hình mẫu của repo. Có thể dùng cùng một chương trình với các chế độ khác nhau. Khi muốn đánh giá bằng mô hình độc lập, cấu hình nhà cung cấp hoặc mô hình khác cho critic, lưu tên và phiên bản. Sự phân vai trong phần mềm chưa chứng minh tính độc lập chuyên môn.
- Adapter có thể đề xuất tệp phương án JSON mới trong thư mục study. Evaluator được tin cậy diễn giải cấu hình và xuất `results.json` kèm dữ liệu thô từng đơn vị. Mỗi quan sát có `condition`, `metric`, `stat`, `unit`, `value`. Dùng dataset ID hoặc biến điều kiện để phân biệt các nhóm có cùng đơn vị đo. Với phương án có mã thực thi thay đổi theo từng vòng, lưu artifact mã và toàn bộ dependency theo hash, đồng thời để evaluator kiểm tra trước khi chạy.
- Trong `claims.json` ánh xạ tên token đến `run_id`, `split` và đúng bốn chiều định danh quan sát. Dùng `[[claim_id]]` trong bản thảo. Giữ riêng kết quả phát triển và xác nhận. Bản thảo cuối cùng cần thêm kiểm tra về đúng chiều so sánh, diễn giải và sức hỗ trợ của nguồn.
- Chạy ngoại tuyến với các adapter mẫu. Khi cấu hình chương trình/LLM bên ngoài, runtime truyền đúng payload vai trò, nhưng chương trình chạy với quyền của tiến trình người dùng. Với dữ liệu nhạy cảm hoặc tập xác nhận bí mật, dùng tài khoản/quyền tệp tách biệt, kho giữ dữ liệu độc lập và chạy evaluator ở dịch vụ riêng.

## Phản biện nội bộ trước khi nộp

Người phản biện đọc thiết kế, đối chứng, kết quả âm và dữ liệu từng đơn vị trước khi đọc kết luận. Với mỗi ý kiến ghi bằng chứng, quyết định chấp nhận hay bác bỏ, sửa đổi và vị trí trong bài. Tách việc phát lại đúng hash khỏi kiểm chứng độc lập ở dữ liệu hoặc phòng thí nghiệm khác. Trước một hội nghị cụ thể, kiểm tra mẫu bài, giới hạn trang, chế độ ẩn danh và chính sách AI đang hiệu lực trên trang chính thức của hội nghị.
