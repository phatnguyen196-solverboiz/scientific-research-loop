# Dựng hình có thể phát lại

Dùng Python 3.10 trở lên. Tại gốc thư mục skill, chạy:

~~~sh
python -m pip install -r scripts/figure-requirements.txt
python scripts/render_figures.py --recipe assets/figure-example/results.json --out figure-results
python scripts/render_figures.py --verify --recipe assets/figure-example/results.json --out figure-results
python scripts/render_figures.py --recipe assets/figure-example/atlas.json --out figure-atlas
python scripts/render_figures.py --recipe assets/figure-example/comparable-ecdf.json --out figure-ecdf
python scripts/render_figures.py --recipe assets/figure-example/workflow.json --out figure-workflow
python scripts/render_figures.py --recipe assets/figure-example/graphical-abstract.json --out figure-abstract
python scripts/render_figures.py --recipe assets/figure-example/raster.json --out figure-raster
~~~

Giữ các tệp đầu vào bên trong thư mục recipe. Mỗi lần xuất dùng một thư mục đầu ra mới. Sau khi kiểm tra ở kích thước in, giữ cùng nhau recipe, dữ liệu hoặc vị trí dữ liệu được phép công bố, chú thích và manifest. Mẫu sử dụng các số đo đã xác minh của ca khử nhiễu, chuỗi vết đen Mặt Trời công cộng và một ảnh raster mô phỏng được ghi nhãn. [Nguồn dữ liệu từng ví dụ](../assets/figure-example/data-provenance.json)

## Khai báo hình

Các trường cấp hình gồm `caption`, `panels`, `ncols`, `size_mm` theo thứ tự rộng rồi cao, `dpi` và `formats`. Kích thước mặc định là 178 × 115 mm. DPI mặc định cho phần raster là 300. Đặt các giá trị theo venue và độ phân giải gốc. Các định dạng hỗ trợ là `pdf`, `svg`, `png` và `tiff`.

Trong panel định lượng, chỉ định `kind`, `source`, `provenance` và `unit_of_analysis`. Các trường `title`, `caption`, `xlabel`, `ylabel` và các đơn vị cần viết theo dữ liệu ở panel. `where` so khớp chính xác cột CSV với chuỗi hoặc danh sách chuỗi. `expected_n` kiểm tra số dòng sau lọc. `xlim`, `ylim`, `reference_x` và `reference_y` dùng giá trị số. `category_labels` đặt nhãn hiển thị cho nhóm trong box, violin, bar, interval và hàng của heatmap. Có thể dùng xuống dòng để tránh nhãn chạm nhau. Khi cần giới hạn khung để phóng đại, mô tả phạm vi bị loại trong chú thích và cung cấp hình toàn miền. Trường `alt_text` cấp hình xuất văn bản thay thế thành tệp riêng.

| `kind` | Trường ánh xạ và tùy chọn |
|---|---|
| `line` | `x` và `y` là cột số. `group` và `order` chọn chuỗi. Mỗi chuỗi có x tăng nghiêm ngặt. `low` và `high` cung cấp dải bất định đã tính. `step` dùng bậc thang, `markers` đánh dấu điểm. |
| `scatter` | `x`, `y` và tùy chọn `group`, `order`. |
| `paired` | `id` định danh cá thể hoặc đơn vị độc lập. `left` và `right` tham chiếu hai cột đo trên cùng dòng. `labels` là hai nhãn điều kiện. |
| `histogram` | `y`, `group`, `order`. `bins` có thể là số, quy tắc như `auto`, hoặc danh sách cạnh dùng chung. `density` đổi trục y từ số đơn vị sang mật độ. |
| `ecdf` | `y`, `group`, `order`. Trục x là giá trị quan sát. Trục y là tỷ lệ đơn vị có giá trị nhỏ hơn hoặc bằng x. Tọa độ bước được tính từ chính dòng được chọn. |
| `box`, `violin` | `y` và tùy chọn `group`, `order`. `points` hiển thị độ phân tán bằng jitter vị trí ngang có seed cố định. |
| `bar` | `label`, `y` và danh mục duy nhất. Dùng cho số đếm hay đại lượng có mốc 0 ý nghĩa. |
| `interval` | `label`, `y`, `low`, `high` trỏ đến nhãn, ước lượng, cận dưới và cận trên đã thống kê. |
| `heatmap` | `label`, `columns`, `color_label`. Có thể đặt `column_labels`, `cmap`, `vmin`, `vmax` chung cho các panel có cùng đơn vị. |
| `image` | `source`, `image_status`, `provenance`, `processing` và `caption`. Ảnh mượn cần `rights`. Ảnh quan sát có thể có `scale_bar` gồm `units_per_pixel`, `length`, `unit` và `calibration`. Ghi mọi cắt ghép và phép biến đổi trước khi nhập. |
| `diagram` | `nodes` dùng `id`, `label`, `x`, `y`, `w`, `h` theo tỷ lệ panel. `edges` dùng `from`, `to`, `from_side`, `to_side`; có thể thêm `arc`, `label`, `label_at`. Chú thích xác định rõ đây là sơ đồ. |

Renderer giữ nguyên ước lượng và cận từ dữ liệu đã tính. Dùng trình phân tích chuyên ngành để tính Kaplan–Meier, ROC/PR, phổ, chẩn đoán, đường đồng mức hoặc phân tích không gian. Tùy cấu trúc có thể đưa kết quả đã kiểm vào dạng điểm, đường, khoảng hoặc ảnh. Hình có quy ước riêng như bảng số còn nguy cơ bên dưới Kaplan–Meier cần script phù hợp với chuyên ngành. [Hướng dẫn chọn hình](scientific-figures.md)

## Kiểm tra dành cho bản nộp

Đặt `"audit_profile": "publication"` để báo lỗi khi thiếu mô tả bất định, có dữ liệu ngoài khung mà chưa giải thích, dùng bảng màu cầu vồng mà chưa có lý do, hoặc lặp ảnh giống hệt chưa khai báo. Các recipe cũ chạy ở chế độ mặc định. Khi bật `"export_panel_data": true`, đầu ra có `panel-*-data.csv` chứa đúng cột được ánh xạ hoặc lọc và số dòng nguồn. Chỉ bật với dữ liệu được phép chia sẻ. Giữ dữ liệu nhạy cảm và ID ghép cặp trong bản phục vụ kiểm tra nội bộ. Kết quả histogram và ECDF còn lưu các cạnh bin cùng chiều cao theo nhóm hoặc các tọa độ đã tính.

- Với khoảng hoặc dải, ghi `uncertainty` gồm `kind`, `method` và `level` khi thích hợp. Ví dụ `{"kind":"confidence","level":0.95,"method":"Paired bootstrap by independent trace"}`. Chú thích vẫn cần nêu loại khoảng và cách tính.
- Với panel cần so trực tiếp, gán cùng `x_group` và khai báo `xlim`, `x_unit`. Tương tự với `y_group`, `ylim` và `y_unit`. Đối với một thang màu dùng chung, khai báo `color_group`, `color_unit`, `vmin`, `vmax` và bảng màu giống nhau. Khi dùng màu phân kỳ, đặt thêm cùng `color_center`. Chỉ ghép nhóm các panel có đại lượng so được.
- Nếu một khung phóng đại hoặc thang màu cố ý che/cắt dữ liệu, đặt `clipping_reason` và mô tả trong chú thích. Manifest ghi dòng hoặc số pixel bị ảnh hưởng. Để kiểm tra nguồn theo hash đã khóa, thêm `source_sha256` vào panel.
- Trong cùng một hình, bộ dựng so hash của ma trận pixel đã giải mã, gồm kiểu và kích thước ảnh, qua các phép xoay 90° và lật. Nếu dùng lại ảnh có chủ đích, khai báo `reuse_reason` ở panel sau và ghi rõ trong chú thích. Với bản raster yêu cầu ngưỡng độ phân giải, đặt `min_effective_dpi` theo venue. DPI hữu hiệu được tính từ ảnh gốc và kích thước đặt. DPI của trang xuất giới hạn thêm ảnh PNG/TIFF. Ảnh cắt, đổi sáng hoặc nén mất dữ liệu cần được xem xét thêm. [Đối chiếu với nghiên cứu về ảnh trùng](figure-evidence-review.md)

## Kiểm tra đầu ra

- `figure-manifest.json` lưu SHA-256 của nguồn được dùng, số dòng, vị trí dòng tính từ bản ghi đầu tiên sau tiêu đề, lựa chọn panel, phiên bản dựng và hash các tệp xuất. Đối chiếu cả hash nguồn gốc trong hồ sơ nghiên cứu và giá trị hiển thị.
- Kiểm tra PDF và PNG ở chiều rộng nộp. Kiểm tra cặp đối chứng, giá trị cực trị, cận bất định, trục và bảng màu. Dùng SVG khi cần chỉnh đối tượng và PDF vector để nhúng LaTeX. Ghi mọi thay đổi hậu kỳ bằng recipe hoặc mã.
- Với dự án LaTeX đã có `graphicx`, lưu hình trong thư mục bài và dùng `\includegraphics[width=\linewidth]{figures/main/figure.pdf}`. Với Word dùng PNG ở kích thước nộp và đặt chú thích thật dưới hình. Thêm văn bản thay thế mô tả điều cần đọc trong hình.

Tham khảo khả năng xuất tệp và bảng màu của công cụ. [Matplotlib savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html) · [Matplotlib colormaps](https://matplotlib.org/stable/users/explain/colors/colormaps.html)
