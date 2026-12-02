# Thiết kế thí nghiệm khử nhiễu

## Câu hỏi và đơn vị suy luận

Thí nghiệm hỏi một bộ lọc khử xung có giảm MAE theo cặp so với trung bình trượt năm điểm, đồng thời duy trì độ chính xác dưới nhiễu Gaussian đến mức đã định, hay không. Mỗi seed là một lần sinh chuỗi và nhiễu, hoặc một lần thêm nhiễu vào chuỗi lịch sử cố định. Mỗi phương pháp xử lý chính xác cùng đầu vào. Phân tích tính MAE sau khi bỏ ba vị trí ở mỗi đầu. Các điểm thời gian trong cùng một chuỗi không được coi là các mẫu độc lập. [Giao thức thực thi](protocol.json) · [Mã tạo số và đánh giá](simulate.py)

## Lựa chọn trước khi xem kết quả xác nhận

- **Đối chứng.** Trung bình trượt năm điểm có tâm, lặp lại giá trị tại biên. Ứng viên phát triển ban đầu là trung vị trượt năm điểm. Giải thích cạnh tranh là tác dụng làm trơn nói chung có thể tạo ra phần lớn lợi ích.
- **Nguồn biến thiên.** Chuỗi tổng hợp dài 160 điểm, gồm hai hình sin có chu kỳ và pha thay đổi theo seed. Độ lệch chuẩn nhiễu Gaussian là 0,18. Mỗi điểm có xác suất 0,07 khởi phát một xung, với độ lớn đều từ 1,5 đến 2,5 và dấu ngẫu nhiên.
- **Chọn và dừng.** 32 seed từ 2000 đến 2031 dành cho phát triển, 96 seed từ 8000 đến 8095 dành cho xác nhận. Tối đa ba lượt phát triển. Đóng băng ứng viên đầu tiên đạt cả hai điều kiện và được critic cùng lead chấp thuận. Chỉ dành một lượt cho xác nhận.
- **Đại lượng và khoảng sai số.** Với mỗi chuỗi, hiệu ứng bằng MAE đối chứng trừ MAE ứng viên. Ước lượng là trung bình các hiệu ứng ghép cặp. Lấy mẫu bootstrap với hoàn lại 2.000 lần ở cấp seed. Dùng hai phân vị 2,5% và 97,5%, nội suy tuyến tính, để lập khoảng phần trăm. Các điều kiện có seed bootstrap cố định riêng.
- **Quyết định.** Cận dưới khoảng 95% phải đạt ít nhất 0,035 đơn vị biên độ dưới xung và ít nhất −0,002 dưới Gaussian. Cả hai điều kiện phải đạt. Đây là ngưỡng kỹ thuật minh họa đã khai báo tại chỗ. Độ phù hợp của chúng cho một ứng dụng thật cần bằng chứng về chi phí của sai số trong ứng dụng đó. Không có tuyên bố về khoảng bao phủ đồng thời.
- **Kiểm tra phụ.** Thử các cặp xung liền kề, bỏ bước trung bình cuối của ứng viên được chọn và lặp trên hình dạng của chuỗi vết đen lịch sử. Dùng các quan sát phụ để đánh giá phạm vi áp dụng. [Nguồn chuỗi lịch sử](DATA.md)

## Diễn giải lần chạy đi kèm

Trung vị trượt giảm sai số ở điều kiện xung riêng lẻ, nhưng cận dưới ở điều kiện Gaussian là −0,01980, dưới ngưỡng −0,002. Lượt tiếp theo dùng trung vị cục bộ ba điểm để thay các mẫu lệch hơn 0,8, rồi đi qua đối chứng trung bình năm điểm ban đầu. Sau bước chọn, bộ điều phối dùng đúng tệp ứng viên đã lưu trong lượt phát triển cho xác nhận. Đối với cặp xung liền kề, mức cải thiện nhỏ hơn nhiều. Đây là một phản ví dụ thực nghiệm cho cách diễn giải rằng bộ lọc mạnh với mọi kiểu nhiễu xung. [Lượt phát triển đầu](../../evidence/reference/runs/dev-001/receipt.json) · [Ứng viên được chọn](methods/screen-mean5.json) · [Kết quả xác nhận](../../evidence/reference/runs/confirm-001/results.json)

Các seed được phân bổ riêng nhưng công khai trong giao thức để có thể tái lập. Ghi khóa cục bộ cung cấp bằng chứng về nội dung được dùng trong một lần vận hành. Đăng ký trước có xác nhận thời điểm bên ngoài, đánh giá độc lập ở phòng thí nghiệm khác hoặc tính toán công suất cho một đề tài thực cần hồ sơ riêng. Đây là trường hợp khả thi về phương pháp. Cỡ mẫu và ngưỡng có tính minh họa.
