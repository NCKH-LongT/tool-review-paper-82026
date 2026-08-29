# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 4/5

**Evidence:**  
[Section 4.1, Table 2, Table 3] The study enforces a parameter budget parity (~338k parameters), evaluates across 7 run-to-failure test bearings over 5 independent runs with fixed random seeds, and implements a strict temporal split (5%-45% healthy for train/val calibration, 45%-failure for testing).

**Explanation:**  
The methodological framework is scientifically sound. The experimental design controls for model capacity confounders through parameter autoscaling and strictly prevents temporal data leakage during EVT/POT calibration. The primary scientific limitation is reliance on a single benchmark dataset (UPB) under constant speed/load conditions.

### Originality — 3/5

**Evidence:**  
[Section 3.1-3.4, Figure 1, Table 1] The paper integrates learnable EMA series decomposition, a Channel-Independent (CI) Mamba backbone, an 8-dimensional time-domain vibration statistical head, and EVT/POT thresholding.

**Explanation:**  
The individual building blocks (Mamba SSM, EMA decomposition, time-domain statistical indicators, EVT/POT) are established techniques in prior literature. The originality lies in their cohesive, lightweight architectural synthesis and leakage-free formulation tailored for edge-oriented bearing anomaly detection.

### Quality of writing — 4/5

**Evidence:**  
[Sections 1-6, Figures 1-5, Tables 1-5] The manuscript is logically structured, mathematical formulations are clearly defined (Eq. 1-26), and diagrams/tables effectively convey the architectural flow and empirical comparisons.

**Explanation:**  
The presentation is clear, technical terminology is used consistently, and the separation of concerns across sections is well maintained. Minor typographical and stylistic polishing can further enhance readability.

### Topical suitability — 5/5

**Evidence:**  
[Section 1, Section 2.4] The manuscript focuses on physics-informed deep sequence modeling, selective state space models, and unsupervised industrial anomaly detection.

**Explanation:**  
The topic is an excellent fit for venues covering Prognostics and Health Management (PHM), intelligent industrial IoT, applied machine learning, and time-series anomaly detection.

### Completeness of References — 4/5

**Evidence:**  
[Section 6, References 1-21] The paper includes 21 relevant references spanning foundation time-series models (Anomaly Transformer, TimesNet, PatchTST), Mamba architectures (FEMamba, TFG-Mamba, TimeMachine), EVT thresholding, and mechanical vibration diagnostics.

**Explanation:**  
The citation list adequately covers recent advancements in state space models (2024-2026) and classic vibration analysis literature. Coverage is well-balanced for a conference paper.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
While the manuscript is well-suited for conference acceptance, journal publication would require substantial extensions, including multi-dataset benchmarking (e.g., CWRU, IMS, or XJTU-SY datasets), evaluation under variable speed and dynamic load regimes, and empirical profiling on physical embedded edge hardware (e.g., Jetson Nano, Raspberry Pi).

### Innovation potential of the proposed concept — 4/5

**Evidence:**  
[Section 3.4, Section 5.6] Coupling structured state space models with explicit domain-specific statistical/physical feature heads opens avenues for interpretable, lightweight sequence modeling across other mechanical components (gearboxes, pumps, turbines).

**Explanation:**  
The combination of linear-time selective scan state space models and explicit physical priors offers high extensibility to diverse industrial condition-monitoring tasks facing severe memory constraints.

### Implementation viability of the proposed concept — 5/5

**Evidence:**  
[Section 4.3, Section 5.4, Table 5] PhyDecoMamba requires ~338k parameters, 215.9 MB peak inference VRAM at batch size 64, 1.01 ms inference latency at batch size 1024, 23.51 ms POT calibration time, and provides an open-source code repository.

**Explanation:**  
The framework demonstrates outstanding practical viability for industrial edge systems, exhibiting linear memory scaling that avoids out-of-memory crashes observed in attention-based baselines.

### Indicate your personal expertise on the subject matter of the paper — 5/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence rather than fabricated human professional experience.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The manuscript presents a well-motivated, technically sound, and computationally efficient framework (PhyDecoMamba) for unsupervised bearing anomaly detection. The experimental methodology is rigorous, featuring strict parameter parity (~338k parameters), a leakage-free EVT/POT calibration protocol, and comprehensive ablation and latency/VRAM profiling. The identified weaknesses (evaluation on a single dataset, stationary operational conditions) are typical conference-level limitations explicitly acknowledged by the authors.

---

## Remarks to the Authors

### Brief Summary

The paper addresses unsupervised bearing anomaly detection under industrial edge constraints by proposing PhyDecoMamba, a lightweight forecasting architecture that combines learnable Exponential Moving Average (EMA) series decomposition, a Channel-Independent Mamba selective scan backbone, and an 8-dimensional physical-statistical feature head. To prevent temporal data leakage, the authors introduce an Extreme Value Theory (EVT) threshold calibration procedure utilizing the Peak Over Threshold (POT) technique fitted strictly on early-stage healthy data. Benchmarking on the Paderborn University (UPB) dataset under strict parameter budget parity demonstrates competitive anomaly detection accuracy (F1-score 75.65% under POT), low false alarm rates (0.11%), and substantially reduced memory and latency footprints compared to PatchTST and LSTM baselines.

### Strong Aspects

1. Strict parameter budget parity protocol (~338k parameters) ensures a fair and unbiased comparison between Mamba, Transformer (PatchTST), and Recurrent (LSTM) architectures.
2. Leakage-free threshold calibration using EVT/POT fitted strictly on early-stage healthy data prevents future anomaly contamination during threshold selection.
3. Thorough computational and resource profiling demonstrating linear memory scaling (215.9 MB peak VRAM at batch size 64) and high throughput without OOM errors at large batch sizes.
4. Detailed quantitative ablation study isolating the specific contributions of series decomposition, patch embedding, and convolutional filtering.

### Recommended Changes

1. Evaluation across additional benchmark datasets: The experimental validation is restricted to the Paderborn University dataset; adding experiments on cross-condition or alternative bearing benchmarks (e.g., CWRU or IMS) would strengthen generalizability claims.
2. Physical edge device benchmarking: Latency and VRAM metrics were profiled on an NVIDIA Tesla T4 server GPU; reporting execution metrics on actual resource-constrained edge hardware (e.g., NVIDIA Jetson or ARM-based devices) would better validate edge readiness claims.
3. Exploration of inter-channel spatial correlations: The model adopts strict channel independence; discussing or testing lightweight cross-channel mixing strategies could improve multi-sensor spatial dependency modeling.

---

## Remarks for TPC Member

The paper addresses unsupervised vibration-based bearing anomaly detection by proposing PhyDecoMamba, combining learnable series decomposition, selective state space modeling, an 8-dimensional physical-statistical head, and a leakage-free EVT/POT thresholding strategy. The strongest aspect is its rigorous experimental methodology under strict parameter parity (~338k parameters) and comprehensive computational profiling demonstrating substantial VRAM and throughput advantages over PatchTST. The primary concern is empirical evaluation on a single benchmark dataset under stationary operating conditions, though the authors explicitly acknowledge this limitation. I consider this issue moderate and typical for a conference submission. Based on the solid technical soundness and strong edge implementation viability, I recommend Accept. Reviewer confidence: 5/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 4/5

**Bằng chứng:**  
[Mục 4.1, Bảng 2, Bảng 3] Nghiên cứu áp dụng quy chuẩn đồng nhất số lượng tham số (~338k tham số), đánh giá trên 7 ổ bi hỏng dần qua 5 lần chạy độc lập với random seed cố định, và phân chia chuỗi thời gian nghiêm ngặt (5%-45% giai đoạn khỏe mạnh cho huấn luyện/hiệu chuẩn, 45%-hỏng hoàn toàn cho kiểm thử).

**Giải thích:**  
Thiết kế phương pháp luận chặt chẽ và hợp lý. Thiết lập thực nghiệm kiểm soát tốt biến gây nhiễu về dung lượng mô hình thông qua tự động cân bằng tham số và ngăn chặn rò rỉ dữ liệu chuỗi thời gian khi hiệu chuẩn EVT/POT. Hạn chế khoa học chính là việc chỉ đánh giá trên một tập dữ liệu (UPB) ở điều kiện tải/tốc độ cố định.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
[Mục 3.1-3.4, Hình 1, Bảng 1] Bài báo tích hợp phân rã chuỗi thời gian EMA khả huấn, kiến trúc Mamba độc lập kênh (CI), đầu đặc trưng thống kê dao động 8 chiều và kỹ thuật ngưỡng EVT/POT.

**Giải thích:**  
Từng thành phần riêng lẻ (Mamba SSM, phân rã EMA, các chỉ số thống kê miền thời gian, EVT/POT) đều là kỹ thuật đã có trong y văn. Tính mới nằm ở sự kết hợp kiến trúc gọn nhẹ, mạch lạc và quy trình không rò rỉ dữ liệu được tối ưu cho bài toán phát hiện bất thường ổ bi tại biên.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
[Mục 1-6, Hình 1-5, Bảng 1-5] Bản thảo có cấu trúc mạch lạc, công thức toán học được định nghĩa rõ ràng (PT 1-26), sơ đồ và bảng biểu truyền tải hiệu quả luồng kiến trúc cùng kết quả so sánh thực nghiệm.

**Giải thích:**  
Văn phong rõ ràng, thuật ngữ kỹ thuật được sử dụng nhất quán, bố cục giữa các phần rành mạch. Một số chỉnh sửa nhỏ về định dạng và văn phong sẽ giúp tăng tính hoàn thiện của bài viết.

### Mức độ phù hợp chủ đề — 5/5

**Bằng chứng:**  
[Mục 1, Mục 2.4] Bài báo tập trung vào mô hình hóa chuỗi sâu kết hợp tri thức vật lý, mô hình không gian trạng thái chọn lọc và phát hiện bất thường công nghiệp không giám sát.

**Giải thích:**  
Chủ đề hoàn toàn phù hợp với các hội nghị/tạp chí về Quản lý sức khỏe và dự đoán hư hỏng (PHM), IoT công nghiệp thông minh, học máy ứng dụng và phát hiện bất thường chuỗi thời gian.

### Mức độ đầy đủ của tài liệu tham khảo — 4/5

**Bằng chứng:**  
[Mục 6, Tài liệu tham khảo 1-21] Bài báo trích dẫn 21 tài liệu liên quan bao gồm các mô hình chuỗi thời gian nền tảng (Anomaly Transformer, TimesNet, PatchTST), kiến trúc Mamba (FEMamba, TFG-Mamba, TimeMachine), ngưỡng EVT và chẩn đoán dao động cơ khí.

**Giải thích:**  
Danh mục trích dẫn bao quát tốt các nghiên cứu mới về mô hình không gian trạng thái (2024-2026) và y văn kinh điển về phân tích dao động. Mức độ bao phủ cân đối cho một bài báo hội nghị.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Mặc dù bài báo đáp ứng tốt tiêu chuẩn hội nghị, việc xuất bản tạp chí đòi hỏi các mở rộng đáng kể bao gồm: thử nghiệm trên nhiều bộ dữ liệu khác nhau (như CWRU, IMS, hoặc XJTU-SY), đánh giá trong điều kiện vận hành thay đổi tốc độ và tải trọng, cùng với việc đo đạc hiệu năng trực tiếp trên phần cứng nhúng thực tế (như Jetson Nano, Raspberry Pi).

### Tiềm năng đổi mới của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
[Mục 3.4, Mục 5.6] Việc kết hợp mô hình không gian trạng thái với đầu đặc trưng vật lý/thống kê chuyên biệt mở ra hướng nghiên cứu tiềm năng cho mô hình hóa chuỗi gọn nhẹ, có thể giải thích được trên nhiều chi tiết cơ khí khác (hộp số, bơm, tuabin).

**Giải thích:**  
Sự kết hợp giữa mô hình không gian trạng thái tuyến tính O(N) và tri thức vật lý tường minh có tiềm năng mở rộng cao cho nhiều tác vụ giám sát trạng thái công nghiệp chịu giới hạn bộ nhớ.

### Khả năng triển khai của ý tưởng đề xuất — 5/5

**Bằng chứng:**  
[Mục 4.3, Mục 5.4, Bảng 5] PhyDecoMamba chỉ cần ~338k tham số, 215.9 MB VRAM suy luận cực đại ở batch size 64, độ trễ suy luận 1.01 ms ở batch size 1024, thời gian hiệu chuẩn POT 23.51 ms và có mã nguồn mở công khai.

**Giải thích:**  
Mô hình thể hiện tính khả thi vượt trội trong triển khai thực tế trên các hệ thống biên công nghiệp nhờ mức tiêu thụ bộ nhớ tăng tuyến tính, tránh được lỗi tràn bộ nhớ như ở các mô hình chú ý.

### Mức độ am hiểu chủ đề của reviewer — 5/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Bản thảo trình bày một khung làm việc (PhyDecoMamba) có động lực rõ ràng, phương pháp kỹ thuật chuẩn xác và hiệu quả tính toán cao cho bài toán phát hiện bất thường ổ bi không giám sát. Thiết kế thực nghiệm chặt chẽ với việc cân bằng số lượng tham số (~338k), quy trình hiệu chuẩn EVT/POT không rò rỉ dữ liệu, cùng các phân tích triệt tiêu (ablation) và đo đạc VRAM/độ trễ chi tiết. Các hạn chế tồn tại (chỉ thử nghiệm trên một tập dữ liệu, điều kiện vận hành tĩnh) là những hạn chế phổ biến ở cấp độ hội nghị và đã được tác giả thừa nhận rõ ràng.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo giải quyết bài toán phát hiện bất thường ổ bi không giám sát trong điều kiện giới hạn tài nguyên tại biên bằng cách đề xuất PhyDecoMamba — một kiến trúc dự báo gọn nhẹ kết hợp phân rã chuỗi thời gian EMA khả huấn, mạng Mamba độc lập kênh và đầu đặc trưng thống kê - vật lý 8 chiều. Để ngăn chặn rò rỉ dữ liệu chuỗi thời gian, nhóm tác giả đưa ra quy trình hiệu chuẩn ngưỡng dựa trên Lý thuyết giá trị cực trị (EVT) bằng kỹ thuật Peak Over Threshold (POT) chỉ áp dụng trên dữ liệu khỏe mạnh giai đoạn đầu. Thử nghiệm trên tập dữ liệu Đại học Paderborn (UPB) với cùng dung lượng tham số cho thấy độ chính xác phát hiện bất thường cạnh tranh (F1 75.65% với POT), tỷ lệ báo động giả thấp (0.11%), cùng mức giảm vượt trội về tiêu thụ VRAM và độ trễ so với PatchTST và LSTM.

### Điểm mạnh

1. Quy chuẩn đồng nhất ngân sách tham số nghiêm ngặt (~338k tham số) đảm bảo so sánh công bằng và khách quan giữa Mamba, Transformer (PatchTST) và mạng hồi quy (LSTM).
2. Quy trình hiệu chuẩn ngưỡng không rò rỉ dữ liệu sử dụng EVT/POT chỉ áp dụng trên giai đoạn khỏe mạnh ban đầu, loại bỏ việc rò rỉ nhãn bất thường tương lai khi xác định ngưỡng.
3. Đánh giá toàn diện về tài nguyên tính toán chứng minh mức tăng bộ nhớ tuyến tính (215.9 MB VRAM cực đại ở batch size 64) và thông lượng cao mà không gặp lỗi tràn bộ nhớ ở batch size lớn.
4. Nghiên cứu triệt tiêu (ablation study) định lượng chi tiết, bóc tách rõ ràng đóng góp của từng thành phần: phân rã chuỗi, nhúng patch và lọc tích chập.

### Các nội dung cần chỉnh sửa

1. Đánh giá trên thêm các tập dữ liệu chuẩn khác: Thực nghiệm hiện chỉ giới hạn trên tập dữ liệu của Đại học Paderborn; việc bổ sung thử nghiệm trên các tập dữ liệu ổ bi khác (như CWRU hoặc IMS) sẽ củng cố vững chắc hơn khả năng tổng quát hóa.
2. Đo đạc trên thiết bị phần cứng nhúng thực tế: Các chỉ số độ trễ và VRAM hiện được đo trên GPU máy chủ NVIDIA Tesla T4; việc cung cấp số liệu thực thi trên phần cứng biên thực tế (như NVIDIA Jetson hoặc vi xử lý ARM) sẽ chứng minh thuyết phục hơn tính sẵn sàng triển khai tại biên.
3. Khảo sát mối tương quan không gian đa kênh: Mô hình hiện áp dụng tính độc lập kênh hoàn toàn; việc thảo luận hoặc thử nghiệm các chiến lược trộn kênh gọn nhẹ có thể cải thiện việc khai thác tương quan không gian giữa các cảm biến.

---

## Nhận xét dành cho TPC Member

Bài báo giải quyết bài toán phát hiện bất thường ổ bi không giám sát dựa trên tín hiệu dao động bằng mô hình PhyDecoMamba, kết hợp phân rã chuỗi khả huấn, mô hình không gian trạng thái chọn lọc, đầu đặc trưng vật lý 8 chiều và quy trình xác định ngưỡng EVT/POT không rò rỉ dữ liệu. Điểm mạnh nhất là phương pháp thực nghiệm chặt chẽ với ngân sách tham số tương đương (~338k tham số) cùng việc đo đạc tài nguyên chi tiết cho thấy ưu thế vượt trội về VRAM và thông lượng so với PatchTST. Quan ngại chính là việc thực nghiệm chỉ giới hạn trên một bộ dữ liệu ở điều kiện tải tĩnh, tuy nhiên tác giả đã chủ động thừa nhận hạn chế này. Tôi đánh giá hạn chế này ở mức vừa phải, phù hợp với tiêu chuẩn hội nghị. Dựa trên tính đúng đắn về kỹ thuật và tính khả thi triển khai thực tế cao, tôi khuyến nghị Accept. Độ tự tin của reviewer: 5/5.
