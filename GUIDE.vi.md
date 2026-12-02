# Scientific Research Loop

Bộ điều phối cho nghiên cứu thực nghiệm định lượng, từ chọn câu hỏi đến một bản thảo có thể kiểm tra từng con số. Ideator đề xuất câu hỏi, lead xếp hạng và giải trình lựa chọn, designer rà thiết kế, proposer sửa phương án, critic tìm phản chứng và writer viết từ kết quả đã lưu. Một lần chạy có thể kết thúc với bằng chứng chưa đủ.

**English abstract.** This software coordinates six research roles around a frozen evaluation protocol, with ideation available as a separate step for operator review. A bounded development loop can promote one candidate to a reserved confirmation run. Manuscript claims resolve against the run, candidate, condition, statistic, unit and source artifact. The release includes a reproducible offline signal-denoising case and a finite fault-injection challenge for the claim checker.

## Đọc hoặc chạy ngay

- **Đọc bài phương pháp** cùng các kết quả, phép thử phản chứng và giới hạn. [Bản PDF](paper/manuscript.pdf) · [Nguồn LaTeX](paper/manuscript.tex) · [Bảng truy nguyên các số liệu](paper/claim-map.json)
- **Đánh giá nghiên cứu mẫu** qua giao thức, quyết định chọn ứng viên và kết quả từng chuỗi. [Thiết kế](studies/denoising/design.md) · [Quyết định chọn](evidence/reference/selection.json) · [Dữ liệu từng đơn vị](evidence/reference/runs/confirm-001/per_series.csv)
- **Dùng dưới dạng skill** hoặc tích hợp từng bước vào dự án riêng. [Skill](skills/scientific-research-loop/SKILL.md) · [Workflow](skills/scientific-research-loop/references/workflow.md) · [Cách lead lập luận](skills/scientific-research-loop/references/lead-charter.md)

Từ thư mục gốc, dùng Python 3.10 trở lên. Ca tham chiếu chạy bằng Python 3.12.14. Tất cả vai trò mặc định trong ca này dùng chương trình cục bộ có kết quả xác định. Các lệnh tính toán, viết Markdown và LaTeX chỉ cần thư viện chuẩn Python.

```sh
python run.py verify --study studies/denoising --out evidence/reference
python run.py cycle --study studies/denoising --out runs/first
python run.py verify --study studies/denoising --out runs/first
python evaluation/challenge.py --run runs/first --output runs/first-faults.json
python paper/build.py --run runs/first --destination runs/manuscript
python -m unittest discover -s tests -v
```

Để biên dịch PDF, cài Tectonic hoặc XeLaTeX trên `PATH` rồi chạy `python paper/build.py --run runs/first --destination runs/manuscript --pdf`. Lần đầu dùng Tectonic có thể cần tải gói TeX. Mỗi lượt phát lại dùng một thư mục mới như `runs/second`. Nhật ký khóa giúp giữ nguyên lịch sử của lượt trước.

## Một quyết định có thể kiểm chứng

### Hình khoa học và biểu đồ

Bộ dựng hình nhận recipe JSON và dữ liệu CSV hoặc ảnh. Các hình xuất đi kèm chú thích, SHA-256, nguồn và số dòng dùng cho mỗi panel. Bộ mẫu có biểu đồ kết quả xác nhận, mẫu nhiều loại chart, sơ đồ quy trình, hình tóm tắt và ảnh raster mô phỏng. [Hình kết quả](figures/results/figure.pdf) · [Bộ mẫu biểu đồ](figures/atlas/figure.pdf) · [Sơ đồ nghiên cứu](figures/workflow/figure.pdf) · [Hình tóm tắt](figures/graphical-abstract/figure.pdf) · [Hướng dẫn dùng](skills/scientific-research-loop/references/figure-renderer.md)

Bản v0.3.0 bổ sung kiểm tra thang so sánh, giới hạn làm khuất dữ liệu, loại khoảng bất định và ảnh pixel giống hệt. Tùy chọn xuất từng bảng dữ liệu của panel giúp đối chiếu số trong hình. Người đọc có thể xác minh lại tệp ảnh, recipe và nguồn bằng lệnh `--verify`. [Bản đối chiếu sáu nghiên cứu gốc](skills/scientific-research-loop/references/figure-evidence-review.md) · [Ví dụ hai ECDF trên cùng thang](figures/comparable-ecdf/figure.pdf)

Bản v0.4.0 kiểm tra thêm ảnh giữ nguyên pixel sau khi lật hoặc xoay vuông góc, và ghi vị trí công bố của từng chỉ tiêu xác nhận. Bộ mẫu lưu cả các kết quả đối chứng và độ nhạy. [Bảng đối chiếu kết quả trong bài](paper/outcome-audit.json) · [Đề cương thử nghiệm với người đọc](evaluation/reader-study-plan.md)

~~~sh
python -m pip install -r skills/scientific-research-loop/scripts/figure-requirements.txt
python evaluation/prepare_figure_demo.py
python skills/scientific-research-loop/scripts/render_figures.py --recipe skills/scientific-research-loop/assets/figure-example/results.json --out runs/figures
~~~

### Kết quả thí nghiệm tham chiếu

Câu hỏi của ca mẫu là liệu bộ lọc có làm giảm sai số tuyệt đối trung bình (MAE) khi xuất hiện xung nhiễu, đồng thời bảo toàn độ chính xác dưới nhiễu Gaussian. Lead phải chỉ ra một giải thích cạnh tranh, phép thử phân biệt và quan sát sẽ bác bỏ kết luận. Lượt phát triển đầu tiên dùng trung vị trượt, có lợi khi gặp xung nhưng trượt điều kiện Gaussian. Lượt tiếp theo chỉ thay những điểm cách xa trung vị cục bộ trước khi tính trung bình. Ứng viên này đạt cả hai điều kiện và được khóa trước lần xác nhận. [Giao thức](studies/denoising/protocol.json) · [Lượt trượt điều kiện](evidence/reference/runs/dev-001/receipt.json) · [Kết quả xác nhận](evidence/reference/runs/confirm-001/results.json)

Trên 96 chuỗi xác nhận, MAE dưới nhiễu xung giảm trung bình **0,08065** đơn vị biên độ so với trung bình trượt, với khoảng bootstrap 95% **[0,07607, 0,08490]**. Ở điều kiện cụm xung liền kề, mức giảm chỉ còn **0,00256**. Ví dụ thứ hai dùng hình dạng chuỗi vết đen Mặt Trời đã quan sát và nhiễu được thêm bằng mô phỏng. Kết quả ở đó chỉ áp dụng có điều kiện trên chuỗi lịch sử này. [Nguồn và xử lý dữ liệu](studies/denoising/DATA.md)

| Quyết định thiết kế | Bằng chứng thực thi |
|---|---|
| Gắn chỉ số với đúng phiên bản ứng viên, lần chạy, tập, điều kiện, đơn vị và thống kê | Trong bộ lỗi dựng có chủ đích, cả hai cách nhận đúng 2 mẫu hợp lệ. Kiểm tra đủ ngữ cảnh loại được 9/9 mẫu sai. Đối chứng chỉ tìm số trùng loại được 1/9. [Ca lỗi cụ thể](evaluation/faults.json) |
| Khóa điều kiện xác nhận và giữ phương án trượt | Cận dưới đã đăng ký cho từng chỉ số được đối chiếu với cùng giao thức ở vòng chọn và vòng xác nhận. [Mã bộ điều phối](skills/scientific-research-loop/scripts/researchloop/ledger.py) |
| Cho lead xem xét ý kiến phản biện và dừng khi thiếu bằng chứng | Trao đổi giữa các vai trò, quyết định chọn và biên bản kết thúc được lưu riêng. [Thông điệp của ca mẫu](evidence/reference/messages) · [Nhận xét cuối của lead](evidence/reference/lead-review.json) |

Quy trình tổng hợp từ việc đọc 11 tệp tại các commit cụ thể thuộc bảy repo. Bảng đối chiếu nêu ý tưởng kế thừa và phần triển khai mới. Thí nghiệm hiện tại đo cơ chế kiểm tra và quy trình lựa chọn trong một nhiệm vụ nhỏ. So sánh hiệu quả tổng quát giữa các agent, giữa các mô hình LLM hay giữa các ngành cần dữ liệu và thiết kế đánh giá riêng. [Tệp nguồn và quyết định thiết kế](skills/scientific-research-loop/references/repo-files.md)

## Đưa một nghiên cứu khác vào bộ điều phối

1. Tạo thư mục riêng theo cấu trúc `studies/denoising`. Trong `brief.json`, ghi các ý tưởng, bằng chứng gần nhất, điều kiện loại và tài nguyên. Lead chọn một `idea_id` có câu hỏi kiểm định được. Designer và người chịu trách nhiệm hoàn thiện giao thức tương ứng trước khi khóa.
2. Trong `protocol.json`, khai báo baseline, đơn vị độc lập, tiêu chí chọn, điều kiện dừng và ngưỡng có ý nghĩa khoa học. `runner` trỏ tới chương trình đánh giá. `frozen_files` liệt kê các tệp ảnh hưởng tới đo lường, gồm dữ liệu, mã tiền xử lý, mã được import và danh mục claim. Dùng quy tắc chia phù hợp với người, thời gian, địa điểm hoặc đơn vị lấy mẫu trong ngành.
3. Evaluator nhận `--protocol`, `--method`, `--output`, `--split` và `--run-id`. Nó ghi kết quả từng đơn vị và `results.json` có `run_id`, `split`, `candidate_sha256` cùng danh sách `observations`. Mỗi quan sát mang `condition`, `metric`, `stat`, `unit` và `value`. Gắn mệnh đề định lượng trong `claims.json` với đúng lần chạy và bốn trường định danh.
4. Cấu hình các vai trò trong `agents.json`. Mỗi adapter đọc một JSON ở stdin và ghi một JSON ở stdout. Khi dùng dịch vụ chat tương thích, có thể sao chép cấu hình mẫu, rồi thay riêng mục `roles.critic` bằng đoạn bên dưới. Đặt `RESEARCH_CHAT_URL` thành URL đầy đủ của endpoint chat completions, `RESEARCH_MODEL` thành tên mô hình của máy chủ và cung cấp `RESEARCH_API_KEY` qua môi trường khi cần. Ví dụ giả định study nằm ở `studies/tên-nghiên-cứu`. [Hợp đồng từng vai trò](skills/scientific-research-loop/scripts/researchloop/agents.py) · [Adapter HTTP](adapters/chat_completions.py)

```json
{
  "argv": ["{python}", "{study}/../../adapters/chat_completions.py"],
  "timeout": 120
}
```

Cấu hình năm vai trò lõi và thêm `ideator` nếu muốn agent mở rộng các đề tài. Khi bắt đầu từ một câu hỏi rộng, dùng lệnh `prepare` để dừng sau khi lead ghi xếp hạng. Duyệt lựa chọn, hoàn thành giao thức và dùng `--proposal` để giữ nguyên đề xuất đã duyệt trong lượt thực nghiệm.

~~~sh
python run.py prepare --study studies/denoising --out runs/ideas
python run.py cycle --study studies/denoising --out runs/reviewed --proposal runs/ideas/research-proposal.json
~~~

Người triển khai quản lý ngân sách và quyền dữ liệu của dịch vụ ngoài. Adapter bên ngoài chạy với quyền của tiến trình Python. Với tập xác nhận cần giữ bí mật, bố trí evaluator và kho dữ liệu trên hạ tầng có phân quyền riêng. Các adapter mô hình trực tuyến chưa được đánh giá trong ca tham chiếu này.

## Công bố và tái sử dụng

Người đứng tên bài chịu trách nhiệm xác nhận đóng góp, thông tin tài trợ, xung đột lợi ích, quyền chia sẻ, đạo đức nghiên cứu và quy định AI của địa điểm nộp. Tài liệu kèm theo là bản thảo phương pháp và gói bằng chứng để phản biện. Mã gốc được phân phối theo MIT. Thông tin riêng về chuỗi dữ liệu công khai được ghi trong hồ sơ nguồn. [Bàn giao cho phản biện](docs/reviewer-handoff.md) · [Liêm chính khoa học](skills/scientific-research-loop/references/integrity.md) · [Giấy phép](LICENSE) · [Trích dẫn phần mềm](CITATION.cff)
