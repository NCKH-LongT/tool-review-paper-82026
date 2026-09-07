# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 4/5

**Evidence:**  
[Section 3.1-3.5, Page 4-8; Section 4.1-4.3, Page 8-10; Section 5.2, Table 3, Page 11-12] The paper formulates an unsupervised forecasting-based anomaly detection problem, introduces an end-to-end learnable EMA decomposition (lambda ≈ 0.03), and enforces strict parameter parity (~338k parameters) across all baselines (LSTM, PatchTST, SimpleMamba). Threshold calibration strictly utilizes early-stage healthy data (5%-45% lifecycle) via EVT-POT, avoiding future test-set leakage. Results are averaged across 5 independent runs.

**Explanation:**  
The methodological and experimental design is scientifically rigorous. Parameter budgeting ensures fair baseline comparisons, and the leakage-free POT calibration is mathematically grounded. However, evaluation is restricted to a single experimental benchmark (Paderborn dataset) and bearings B08, B10, B17 overlap temporally between train and test splits, limiting validation to temporal online monitoring rather than cross-bearing generalization.

### Originality — 3/5

**Evidence:**  
[Section 1-2, Page 2-4; Section 3.2-3.4, Page 5-7] The work synthesizes existing building blocks: Mamba selective state space models (Gu & Dao, 2024), recursive EMA series decomposition, an 8-dimensional time-domain vibration statistical head (Liu et al., 2018), and POT-based EVT thresholding (Yu et al., 2022).

**Explanation:**  
While the core components (Mamba SSM, EMA decomposition, EVT-POT, 8 standard vibration features) are established techniques, their specific integration into an end-to-end physics-guided, linear-complexity forecasting and leakage-free calibration framework for bearing anomaly detection represents a solid, technically competent incremental synthesis.

### Quality of writing — 4/5

**Evidence:**  
[Section 1-6, Pages 1-16; Figures 1-5; Tables 1-5] The manuscript is logically structured, clearly written, and provides thorough mathematical formulations for the decomposition, Mamba scanning, statistical feature matrix, and POT derivations. Figures and tables are informative and well referenced.

**Explanation:**  
The presentation is clear and accessible. Minor improvements could include expanding the ablation table (Table 4) to explicitly isolate the statistical head's contribution alongside patching and CNN layers, rather than reporting its impact solely in the discussion text.

### Topical suitability — 5/5

**Evidence:**  
[Title, Abstract, Section 1, Page 1-3] The manuscript focuses on vibration signal processing, selective state space models, and edge-friendly anomaly detection for industrial equipment reliability.

**Explanation:**  
The topic is an excellent fit for AI, machine learning, PHM, IoT, and industrial informatics venues focusing on edge computing, time-series forecasting, and structural health monitoring.

### Completeness of References — 4/5

**Evidence:**  
[References 1-21, Pages 16-17] The paper cites 21 relevant and recent references spanning foundational Transformer/Mamba architectures (ICLR, COLM), PHM Mamba adaptations (2024-2026), classical reconstruction anomaly detection baselines (KDD, VLDB), and vibration statistical features (TIM).

**Explanation:**  
The literature review is relevant and well-curated. Coverage could be made even more comprehensive by citing additional industrial benchmark datasets (e.g., XJTU-SY, FEMTO/PRONOSTIA) and cross-domain industrial PHM validation literature.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
While the paper is well-executed for a conference presentation, journal publication requires extending empirical validation to multiple benchmark datasets (e.g., XJTU-SY, FEMTO), evaluating cross-bearing / variable operating condition transferability, conducting full ablation on the physical stats head, and performing physical on-device edge hardware profiling (e.g., Jetson, Raspberry Pi).

### Innovation potential of the proposed concept — 4/5

**Evidence:**  
[Section 3.1-3.4, Page 4-7; Section 5.4, Table 5, Page 13-14] Linear-time O(N) sequence modeling paired with explicit mechanical statistical features and dynamic EVT boundaries provides a practical blueprint for memory-bounded industrial edge deployments.

**Explanation:**  
The proposed fusion of selective state space representations with physical vibration descriptors has strong transferability to other rotary machinery monitoring tasks (e.g., wind turbines, gearboxes, pumps) where memory constraints and physical interpretability are paramount.

### Implementation viability of the proposed concept — 5/5

**Evidence:**  
[Section 4.3, Page 10; Section 5.4, Table 5, Page 13-14] The model uses ~338k parameters, achieves 215.9 MB peak inference VRAM at batch size 64 (1.01 ms latency at batch size 1024), and the authors provide a public GitHub repository link (https://github.com/sunbv56/mamba-forecast-ad).

**Explanation:**  
The low memory footprint, sub-millisecond per-sample execution times, and open-source implementation make the system immediately viable and practical for resource-constrained edge computing environments.

### Indicate your personal expertise on the subject matter of the paper — 5/5

**Explanation:**  
This score represents AI reviewer domain familiarity and assessment confidence rather than fabricated human professional experience.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
PhyDecoMamba presents a well-formulated, lightweight, linear-complexity forecasting architecture for unsupervised bearing anomaly detection. The combination of learnable EMA series decomposition, channel-independent Mamba backbone, physical statistical head, and leakage-free EVT-POT threshold calibration is sound and rigorously benchmarked under strict parameter budget parity (~338k parameters). The substantial VRAM reduction (83.8% vs. PatchTST at BS=64) and sub-millisecond latency demonstrate clear practical value for industrial edge monitoring. The remaining limitations (single dataset, temporal-only split) are acknowledged by the authors and do not undermine the paper's core contributions.

---

## Remarks to the Authors

### Brief Summary

The paper introduces PhyDecoMamba, a physics-informed, series-decomposed Mamba forecasting framework for unsupervised bearing anomaly detection. It tackles non-stationarity via learnable EMA decomposition, extracts temporal representations with linear complexity via channel-independent Mamba, grounds latent features with an 8-dimensional physical-statistical descriptor head, and establishes dynamic anomaly boundaries using Extreme Value Theory (POT) strictly calibrated on early healthy data. Evaluated on the Paderborn bearing dataset under strict parameter budget parity (~338k parameters), PhyDecoMamba achieves 75.65% F1-score and 4.2488 Test MSE while cutting peak inference VRAM by 83.8% compared to PatchTST at batch size 64.

### Strong Aspects

1. Rigorous parameter budget parity protocol (~338k parameters across LSTM, SimpleMamba, PatchTST, and PhyDecoMamba), ensuring fair baseline comparisons.
2. Mathematically grounded, leakage-free threshold calibration using Extreme Value Theory (POT) strictly fitted on early healthy data segments (5%-45% lifecycle).
3. Substantial computational efficiency gains: linear-time scaling O(N), 83.8% peak inference VRAM reduction vs. PatchTST at batch size 64, and 1.01 ms per-sample latency at batch size 1024.
4. Sound integration of domain knowledge via an 8-dimensional time-domain physical-statistical head coupled with learnable EMA series decomposition (lambda ≈ 0.03).
5. High reproducibility with documented hyperparameter settings, 5-run averaged metrics with standard deviations, and an accessible open-source GitHub repository.

### Recommended Changes

1. Validate on additional public benchmarks: The evaluation relies entirely on the Paderborn dataset. Adding experiments on benchmarks like XJTU-SY or FEMTO/PRONOSTIA would substantiate the generalizability of PhyDecoMamba across varying machine geometries and speeds.
2. Clarify cross-bearing generalization vs. temporal monitoring: Bearings B08, B10, B17 appear in both train and test splits (split temporally). The authors should explicitly separate cross-bearing evaluation (training strictly on a distinct set of bearings and testing on unseen bearing IDs) from temporal online monitoring.
3. Incorporate the physical stats head into quantitative ablation: In Table 4, the ablation explores decomposition, patching, and CNN filtering, but omits a standalone ablation variant without the 8-dimensional statistical head (which is only briefly addressed via sensitivity analysis in Section 5.6). Adding this to Table 4 will clearly isolate the statistical head's exact numerical contribution.
4. Physical edge hardware evaluation: While VRAM and latency are profiled on a Tesla T4 GPU, testing on actual embedded hardware (e.g., Raspberry Pi 4/5 or NVIDIA Jetson Nano/Orin) would directly confirm the edge-deployment claims.

---

## Remarks for TPC Member

The paper addresses unsupervised bearing anomaly detection using a physics-informed, series-decomposed Mamba forecasting model with leakage-free Extreme Value Theory (POT) threshold calibration. The strongest aspects are the strict parameter budget parity (~338k parameters), the rigorous leakage-free EVT calibration protocol on healthy data, and substantial memory/latency efficiency gains (83.8% VRAM reduction vs. PatchTST at BS=64). The primary concerns are the reliance on a single dataset (Paderborn) and the temporal overlap of bearing IDs across train/test splits. These limitations are transparently declared by the authors and do not constitute fatal scientific flaws. Given the solid methodology, clear edge relevance, and reproducibility, I recommend Accept. Reviewer domain confidence: 5/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 4/5

**Bằng chứng:**  
[Mục 3.1-3.5, Trang 4-8; Mục 4.1-4.3, Trang 8-10; Mục 5.2, Bảng 3, Trang 11-12] Bài báo xây dựng bài toán phát hiện bất thường không giám sát dựa trên dự báo, áp dụng phân rã chuỗi EMA khả học (lambda ≈ 0.03) và tuân thủ giao thức đồng nhất ngân sách tham số (~338k tham số) cho tất cả baseline (LSTM, PatchTST, SimpleMamba). Hiệu chuẩn ngưỡng được thực hiện chặt chẽ trên dữ liệu khỏe mạnh giai đoạn đầu (5%-45% vòng đời) bằng EVT-POT nhằm triệt tiêu rò rỉ dữ liệu tương lai. Kết quả được tính trung bình qua 5 lần chạy độc lập.

**Giải thích:**  
Thiết kế phương pháp luận và thực nghiệm rất chặt chẽ. Việc đồng nhất ngân sách tham số đảm bảo so sánh công bằng và quy trình hiệu chuẩn ngưỡng POT phi rò rỉ có cơ sở toán học vững chắc. Tuy nhiên, đánh giá chỉ giới hạn trên một tập dữ liệu (Paderborn) và các vòng bi B08, B10, B17 bị trùng lặp giữa tập huấn luyện và kiểm thử theo phân chia thời gian, chỉ đánh giá được giám sát trực tuyến theo thời gian thay vì khả năng tổng quát hóa trên vòng bi độc lập.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
[Mục 1-2, Trang 2-4; Mục 3.2-3.4, Trang 5-7] Công trình tổng hợp các khối thành phần kỹ thuật đã có: mô hình không gian trạng thái chọn lọc Mamba (Gu & Dao, 2024), phân rã chuỗi thời gian đệ quy EMA, đầu thống kê dao động 8 chiều miền thời gian (Liu et al., 2018), và hiệu chuẩn ngưỡng EVT dựa trên POT (Yu et al., 2022).

**Giải thích:**  
Mặc dù các khối thành phần cốt lõi (Mamba SSM, phân rã EMA, EVT-POT, 8 đặc trưng thống kê dao động tiêu chuẩn) là các kỹ thuật đã được công bố, việc tích hợp đồng bộ chúng thành một khung dự báo có hướng dẫn vật lý với độ phức tạp tuyến tính và quy trình hiệu chuẩn phi rò rỉ thể hiện sự đổi mới cải tiến vững chắc và có giá trị kỹ thuật rõ ràng.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
[Mục 1-6, Trang 1-16; Hình 1-5; Bảng 1-5] Bản thảo có cấu trúc mạch lạc, văn phong rõ ràng, cung cấp công thức toán học đầy đủ cho phân rã chuỗi, cơ chế quét Mamba, ma trận đặc trưng thống kê và suy diễn toán học của POT. Các hình vẽ và bảng biểu trực quan, rõ ràng và được trích dẫn nhất quán.

**Giải thích:**  
Chất lượng trình bày tốt và dễ theo dõi. Điểm có thể cải thiện là mở rộng bảng phân tích thành phần (Bảng 4) để định lượng rõ ràng đóng góp riêng lẻ của đầu thống kê vật lý thay vì chỉ đề cập tác động của nó trong phần thảo luận.

### Mức độ phù hợp chủ đề — 5/5

**Bằng chứng:**  
[Tiêu đề, Tóm tắt, Mục 1, Trang 1-3] Bài báo tập trung vào xử lý tín hiệu dao động, mô hình không gian trạng thái chọn lọc và phát hiện bất thường thời gian thực cho độ tin cậy thiết bị công nghiệp.

**Giải thích:**  
Chủ đề hoàn toàn phù hợp với các hội nghị/tạp chí về AI, máy học, PHM, IoT và tin học công nghiệp tập trung vào tính toán biên, dự báo chuỗi thời gian và giám sát sức khỏe kết cấu.

### Mức độ đầy đủ của tài liệu tham khảo — 4/5

**Bằng chứng:**  
[Tài liệu tham khảo 1-21, Trang 16-17] Bài báo trích dẫn 21 tài liệu cập nhật từ các kiến trúc Transformer/Mamba nền tảng (ICLR, COLM), các biến thể Mamba trong PHM (2024-2026), các mô hình phát hiện bất thường dựa trên tái tạo (KDD, VLDB), đến đặc trưng thống kê dao động (TIM).

**Giải thích:**  
Danh mục tài liệu tham khảo có chất lượng tốt và bám sát chủ đề. Có thể bổ sung thêm các trích dẫn liên quan đến các tập dữ liệu chuẩn công nghiệp khác (như XJTU-SY, FEMTO/PRONOSTIA) và các nghiên cứu tổng quát hóa liên miền trong PHM.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Mặc dù bài báo đạt chất lượng tốt cho cấp hội nghị, việc xuất bản tạp chí đòi hỏi mở rộng thực nghiệm trên nhiều bộ dữ liệu chuẩn (như XJTU-SY, FEMTO), đánh giá khả năng chuyển giao liên vòng bi dưới điều kiện tải/tốc độ biến thiên, phân tích ablation chi tiết hơn cho đầu thống kê vật lý và thử nghiệm trực tiếp trên phần cứng nhúng thực tế (như Jetson, Raspberry Pi).

### Tiềm năng đổi mới của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
[Mục 3.1-3.4, Trang 4-7; Mục 5.4, Bảng 5, Trang 13-14] Mô hình tuần tự thời gian tuyến tính O(N) kết hợp với các đặc trưng thống kê cơ khí tường minh và ngưỡng động EVT cung cấp giải pháp thiết thực cho triển khai trên thiết bị biên công nghiệp bị giới hạn bộ nhớ.

**Giải thích:**  
Ý tưởng kết hợp biểu diễn không gian trạng thái chọn lọc với các bộ mô tả dao động vật lý có tiềm năng ứng dụng cao cho nhiều bài toán giám sát máy móc quay khác (như tuabin gió, hộp số, máy bơm) vốn yêu cầu tối ưu bộ nhớ và tính diễn giải vật lý.

### Khả năng triển khai của ý tưởng đề xuất — 5/5

**Bằng chứng:**  
[Mục 4.3, Trang 10; Mục 5.4, Bảng 5, Trang 13-14] Mô hình chỉ sử dụng ~338k tham số, đạt mức tiêu thụ VRAM suy luận 215.9 MB ở batch size 64 (độ trễ 1.01 ms ở batch size 1024), và tác giả cung cấp mã nguồn công khai tại GitHub (https://github.com/sunbv56/mamba-forecast-ad).

**Giải thích:**  
Dung lượng bộ nhớ nhỏ, thời gian xử lý dưới mili-giây trên mỗi mẫu và mã nguồn mở giúp phương pháp có tính khả thi và sẵn sàng triển khai thực tế trên các môi trường biên giới hạn phần cứng.

### Mức độ am hiểu chủ đề của reviewer — 5/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
PhyDecoMamba đề xuất một kiến trúc dự báo gọn nhẹ, độ phức tạp tuyến tính vững chắc cho phát hiện bất thường vòng bi không giám sát. Sự kết hợp giữa phân rã chuỗi EMA khả học, backbone Mamba độc lập kênh, đầu thống kê vật lý và hiệu chuẩn ngưỡng EVT-POT phi rò rỉ là hoàn toàn hợp lý và được đánh giá thực nghiệm nghiêm túc dưới giao thức đồng nhất ngân sách tham số (~338k tham số). Mức giảm VRAM ấn tượng (83.8% so với PatchTST ở BS=64) và độ trễ dưới mili-giây chứng minh giá trị thực tiễn cao cho giám sát biên công nghiệp. Các hạn chế còn lại (một tập dữ liệu, phân chia theo thời gian) đã được tác giả thừa nhận thỏa đáng và không làm suy giảm đóng góp cốt lõi của bài báo.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo giới thiệu PhyDecoMamba, một khung dự báo Mamba phân rã chuỗi có hướng dẫn vật lý cho phát hiện bất thường vòng bi không giám sát. Mô hình xử lý tính phi dừng qua phân rã EMA khả học, trích xuất biểu diễn thời gian với độ phức tạp tuyến tính qua Mamba độc lập kênh, neo không gian ẩn vào 8 đặc trưng thống kê cơ khí và xác lập ngưỡng động bằng Lý thuyết Giá trị Cực hạn (POT) hiệu chuẩn trên dữ liệu khỏe mạnh ban đầu. Đánh giá trên tập dữ liệu vòng bi Paderborn dưới ngân sách tham số đồng nhất (~338k tham số), PhyDecoMamba đạt F1-score 75.65%, Test MSE 4.2488 và giảm 83.8% VRAM suy luận so với PatchTST ở batch size 64.

### Điểm mạnh

1. Giao thức đồng nhất ngân sách tham số nghiêm ngặt (~338k tham số cho LSTM, SimpleMamba, PatchTST và PhyDecoMamba), đảm bảo tính công bằng khi so sánh thực nghiệm.
2. Quy trình hiệu chuẩn ngưỡng EVT-POT phi rò rỉ có cơ sở toán học chặt chẽ, được khớp hoàn toàn trên đoạn dữ liệu khỏe mạnh ban đầu (5%-45% vòng đời).
3. Hiệu quả tính toán vượt trội: độ phức tạp tuyến tính O(N), giảm 83.8% VRAM suy luận so với PatchTST ở batch size 64, và độ trễ 1.01 ms/mẫu ở batch size 1024.
4. Kết hợp tri thức miền vật lý hiệu quả thông qua đầu thống kê 8 chiều miền thời gian cùng phân rã chuỗi EMA khả học (lambda ≈ 0.03).
5. Khả năng tái lập cao với đầy đủ cấu hình siêu tham số, báo cáo độ lệch chuẩn qua 5 lần chạy độc lập và mã nguồn công khai trên GitHub.

### Các nội dung cần chỉnh sửa

1. Đánh giá thêm trên các tập dữ liệu chuẩn khác: Thực nghiệm hiện chỉ dựa trên tập Paderborn. Việc bổ sung kết quả trên các tập như XJTU-SY hoặc FEMTO/PRONOSTIA sẽ củng cố tính tổng quát hóa của mô hình dưới các cấu hình máy và tốc độ khác nhau.
2. Làm rõ giữa đánh giá tổng quát hóa liên vòng bi và giám sát trực tuyến theo thời gian: Các vòng bi B08, B10, B17 xuất hiện ở cả tập huấn luyện và kiểm thử (chia theo thời gian). Tác giả nên tách bạch rõ ràng giữa kịch bản kiểm thử trên vòng bi hoàn toàn mới (cross-bearing) và kịch bản giám sát tiến triển theo thời gian.
3. Đưa đầu thống kê vật lý vào bảng phân tích thành phần định lượng: Trong Bảng 4, ablation chỉ khảo sát phân rã, patching và CNN, bỏ qua biến thể loại trừ đầu thống kê 8 chiều (vốn chỉ được nhắc qua phân tích độ nhạy ở Mục 5.6). Bổ sung biến thể này vào Bảng 4 sẽ định lượng chính xác đóng góp của đặc trưng vật lý.
4. Đánh giá trên phần cứng nhúng thực tế: Mặc dù VRAM và độ trễ đã được đo trên GPU Tesla T4, việc thử nghiệm trực tiếp trên phần cứng biên thực tế (như Raspberry Pi hoặc NVIDIA Jetson) sẽ khẳng định vững chắc khả năng triển khai biên.

---

## Nhận xét dành cho TPC Member

Bài báo giải quyết bài toán phát hiện bất thường vòng bi không giám sát bằng mô hình dự báo Mamba phân rã chuỗi kết hợp tri thức vật lý và hiệu chuẩn ngưỡng EVT-POT phi rò rỉ. Điểm mạnh nhất là giao thức đồng nhất ngân sách tham số (~338k tham số), quy trình hiệu chuẩn EVT chặt chẽ trên dữ liệu khỏe mạnh và hiệu quả tiết kiệm bộ nhớ/độ trễ vượt trội (giảm 83.8% VRAM so với PatchTST ở BS=64). Hạn chế chính là thực nghiệm trên một tập dữ liệu (Paderborn) và sự trùng lặp ID vòng bi giữa tập train/test theo thời gian. Các hạn chế này đã được tác giả công khai rõ ràng và không phải lỗi sai khoa học nghiêm trọng. Với phương pháp luận vững chắc, tính ứng dụng biên cao và khả năng tái lập tốt, tôi đề xuất Accept. Độ tự tin của reviewer: 5/5.
