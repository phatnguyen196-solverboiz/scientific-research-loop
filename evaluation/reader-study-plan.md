# Đề cương đánh giá hình với người đọc

Mục tiêu là ước lượng tác động của bộ hình kèm kiểm tra và bảng truy nguyên lên khả năng diễn giải hoặc kiểm chứng bằng chứng. Các kiểm thử phần mềm trong repo tạo lỗi đã biết và kiểm tra đầu ra. Đề cương này dành cho đánh giá trên người đọc thật.

## Giả thuyết và đối chứng

So sánh hình xuất theo quy trình v0.2.0 với hình và hồ sơ truy nguyên theo v0.4.0. Cùng dữ liệu, câu hỏi, độ rộng, loại hình và chất lượng trình bày cơ bản ở hai nhóm. Chốt bộ tài liệu trước khi tuyển người. Có hai câu hỏi riêng. Hình có sử dụng thang và chú thích đã rà có giúp diễn giải đúng hướng, độ lớn và loại bất định không? Hồ sơ theo panel có giúp truy về đúng lần chạy, điều kiện và dòng dữ liệu không? Phân tích hai câu hỏi theo cùng kế hoạch chia nhóm, với một chỉ tiêu chính và một chỉ tiêu phụ.

## Đối tượng, tài liệu và chỉ tiêu

- Đơn vị phân nhóm là từng người đọc. Phân ngẫu nhiên song song, phân tầng theo kinh nghiệm đọc bài hoặc theo ngành nếu quy mô cho phép. Mỗi người đọc nhiều hình nhưng chỉ xem một phiên bản của từng ca. Xáo thứ tự. Dùng câu hỏi và tài liệu từ các tình huống giữ riêng khi xây dựng phần mềm.
- **Chỉ tiêu chính** là tỷ lệ trả lời đúng câu hỏi kiểm chứng theo từng người. Đáp án phải xác định đúng lần chạy, điều kiện và thống kê khi ba trường đó xuất hiện trong câu hỏi. Hai người chấm sử dụng đáp án đã khóa và mã nhóm ẩn. Ghi cách hòa giải bất đồng.
- **Chỉ tiêu phụ** gồm hiểu đúng hướng hiệu ứng và loại khoảng, thời gian tìm bằng chứng, tỷ lệ cảnh báo sai ở ảnh được phép dùng lại và tỷ lệ lỗi bị bỏ sót. Tách lỗi số thật sai nguồn, sai đơn vị, thu hẹp miền hiển thị, ảnh lật/xoay và ảnh cắt hoặc đổi sáng. Giữ cả ca hợp lệ và ca khó phân định.

## Phân tích và liêm chính

Thực hiện pilot với hình khác để ước lượng độ biến thiên, thời gian và tỷ lệ bỏ dở. Dùng độ chính xác cần đạt của khoảng ước lượng, hoặc mức cải thiện tối thiểu có ý nghĩa, để chốt số người và số hình trước khi mở tập đánh giá. Phân tích ở cấp người đọc. Nếu dùng mô hình theo từng câu hỏi, xét cụm theo người và theo hình. Báo độ chênh tỷ lệ đúng và khoảng bất định, kết quả phụ, lỗi thiếu và mọi sai khác với đề cương. Khi đánh giá cả hình lẫn hồ sơ cùng lúc, diễn giải theo tác động của gói. Một thiết kế nhân tố có thể tách tác động từng phần trong nghiên cứu tiếp theo.

Hoàn tất các yêu cầu xem xét đạo đức, đồng thuận và lưu trữ dữ liệu trước khi tuyển người. Ghi phiên bản bộ tài liệu, randomization, tiêu chí loại, đáp án, cách xử lý bỏ dở, cỡ mẫu, dừng và cách phân tích vào hồ sơ có thời điểm độc lập trước đánh giá. Khi chia sẻ, dùng dữ liệu và đáp án có quyền chia sẻ.

Phương pháp đánh giá cách mã hóa biểu đồ có tiền lệ trong các thực nghiệm về nhận thức đồ họa và diễn giải bất định. [Heer và Bostock](https://idl.uw.edu/papers/crowdsourcing-graphical-perception) · [Correll và Gleicher](https://pmc.ncbi.nlm.nih.gov/articles/PMC6214189/)
