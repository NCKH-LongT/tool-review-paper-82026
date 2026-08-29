# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 2/5

**Evidence:**  
[Section 3.1, Page 4; Section 5.1, Page 8; Table 1, Page 5; Table 3, Page 7]

**Explanation:**  
While the authors correctly identify and address window-overlap temporal leakage within a continuous time series, the scientific evaluation is fundamentally limited by utilizing only a single run (RUNS=1, 129 files) from a single bearing test. Furthermore, the three health stages are defined using fixed heuristic TTF percentage cutoffs (Healthy: [0, 60)%, Degrading: [0, 60, 90)%, Fault: [90, 100]%) rather than physical degradation criteria or vibration fault signatures. Training and testing on temporal slices of the exact same physical unit without multi-bearing or multi-run cross-validation severely restricts the scientific validity of the claimed generalization.

### Originality — 2/5

**Evidence:**  
[Section 2.1-2.2, Pages 3-4; Figure 1, Page 4; Section 1, Page 3]

**Explanation:**  
The proposed technical components represent standard engineering practices: computing 2D STFT spectrograms from vibration, extracting simple 6-D statistical features (mean, std, slope) from temperature, and combining them using a conventional late-fusion concatenation before a linear layer. The two-phase training scheme and temporal split are good empirical practices in prognostic time-series analysis but offer limited methodological or algorithmic novelty.

### Quality of writing — 4/5

**Evidence:**  
[Section 1-6, Pages 3-9; Figures 1-4; Tables 1-4]

**Explanation:**  
The manuscript is well structured, concise, and clearly written. Figures (especially the pipeline diagram in Figure 1 and protocol comparison in Figure 2) and tables effectively communicate the methodology and results. The authors are transparent about single-run limitations and empirical thresholding in the conclusion.

### Topical suitability — 4/5

**Evidence:**  
[Section 1, Pages 3; Section 2, Pages 3-4; Section 6, Page 9]

**Explanation:**  
Venue scope was not explicitly provided. Topical suitability is estimated from the apparent research domain. The paper is well aligned with conferences focusing on condition monitoring, predictive maintenance, industrial IoT, and applied deep learning for rotating machinery.

### Completeness of References — 3/5

**Evidence:**  
[References, Pages 9-10, items [1]-[16]]

**Explanation:**  
The reference list covers core deep learning fault diagnosis surveys and relevant multi-modal fusion works. However, it comprises only 16 references and omits well-established run-to-failure benchmark datasets (e.g., PRONOSTIA/FEMTO, IMS, XJTU-SY) and standard literature on physical health indicator (HI) construction in bearing prognostics.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The manuscript is not ready for journal publication because its empirical evaluation relies exclusively on a single bearing run (RUNS=1) with heuristic stage boundary definitions. A journal-grade manuscript requires extensive validation across multiple physical bearings, diverse load/speed conditions, public benchmark datasets (e.g., FEMTO/PRONOSTIA, XJTU-SY), and comparison with modern prognostic/diagnostic sequence models.

### Innovation potential of the proposed concept — 2/5

**Evidence:**  
[Section 2.1-2.2, Pages 3-4; Section 5.1, Pages 8-9]

**Explanation:**  
The combination of STFT and simple temperature statistics is practical but offers low long-term innovation potential, as late concatenation does not capture complex cross-modal temporal interactions. Future research directions would require foundational advances in cross-bearing domain adaptation, self-supervised representation learning, or physical-informed degradation modeling.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
[Section 2.2, Page 4; Section 3.1, Page 4; Section 5.1, Pages 8-9]

**Explanation:**  
The framework has high implementation viability. It operates on 1.0-s windows with STFT and a compact ResNet-style encoder, requiring minimal compute (trainable on an entry-level GPU like RTX 2060). The late-fusion design and 6-D temperature features introduce negligible computational overhead, making it well-suited for edge or near-sensor industrial deployment.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence in industrial signal processing, time-series evaluation protocols, multi-sensor fusion, and deep learning for condition-based maintenance, rather than human professional experience.

### Overall recommendation — Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
Under a strict scientific review standard, the paper's core experimental validation is insufficient. Evaluating a three-stage degradation classifier across temporal slices of a single run (RUNS=1) means the model is tested on the subsequent degradation of the same physical unit it was trained/selected on, making it impossible to ascertain whether the model learns generalizable degradation patterns or merely memorizes unit-specific trajectory characteristics. In addition, the health stage boundaries are defined heuristically based on arbitrary lifetime percentages rather than verified physical fault progression. Despite good writing and a sound leakage-aware protocol motivation, multi-bearing experimental evidence is essential before acceptance.

---

## Remarks to the Authors

### Brief Summary

The paper presents a lightweight multi-modal framework for three-stage bearing health classification (Healthy, Degrading, Fault) using STFT log-spectrograms of two-axis vibration and a compact 6-D temperature descriptor. The authors introduce a contiguous, time-to-failure (TTF)-aligned temporal evaluation protocol to prevent window-overlap data leakage. While the conceptual framing of temporal evaluation is solid and the writing is clear, the experimental evaluation is severely constrained by relying on only a single bearing run (RUNS=1) and heuristic health stage definitions.

### Strong Aspects

1. Explicit recognition and methodological handling of window-overlap temporal leakage via a contiguous TTF-aligned split and file-wise aggregation.
2. Lightweight and practical architecture combining 2D STFT spectrograms with a minimal 6-D temperature descriptor suitable for resource-constrained edge devices.
3. Transparent reporting of limitations regarding single-run evaluation and transition-zone misclassifications in the conclusion.

### Recommended Changes

1. Evaluate on multi-bearing run-to-failure datasets: The authors must validate the method across multiple distinct bearing runs (e.g., using FEMTO/PRONOSTIA, XJTU-SY, or IEEE PHM 2012 datasets in a leave-one-bearing-out protocol) to prove true generalization across physical units.
2. Ground health stage definitions in physical metrics: Instead of assigning fixed lifetime percentage intervals (e.g., [0, 60)%, [60, 90)%), provide physical justification or thresholding based on vibration ISO standards, kurtosis/RMS trends, or established health indicator (HI) construction methods.
3. Investigate and report baseline stability across random seeds: Provide mean ± standard deviation across multiple random seeds for all baselines, and investigate why the vibration-only CNN severely collapsed (Acc=0.3333, Macro-F1=0.2500) under temporal testing.
4. Expand baseline comparisons: Compare against recent standard prognostic and diagnostic deep models (e.g., 1D-CNN, LSTM/GRU, Temporal Convolutional Networks, or Cross-Modal Transformers) under the same temporal protocol.

---

## Remarks for TPC Member

The paper addresses run-to-failure bearing degradation stage classification using STFT vibration spectrograms and compact temperature features under a contiguous temporal split. The main strength is the principled awareness and avoidance of window-overlap data leakage. However, the critical flaw is that the entire empirical evaluation is conducted on only a single bearing run (RUNS=1, 129 files) with arbitrarily defined stage boundaries. Testing later-life stages on the same physical unit used for earlier-life training does not provide sufficient evidence of cross-unit generalization. Under strict conference review criteria, this is a fatal experimental limitation. I recommend Reject. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 2/5

**Bằng chứng:**  
[Mục 3.1, Trang 4; Mục 5.1, Trang 8; Bảng 1, Trang 5; Bảng 3, Trang 7]

**Giải thích:**  
Mặc dù các tác giả đã nhận diện đúng và xử lý rủi ro rò rỉ dữ liệu theo thời gian (temporal leakage) do chồng lấn cửa sổ, việc đánh giá khoa học bị giới hạn nghiêm trọng do chỉ sử dụng một chu kỳ chạy hỏng duy nhất (RUNS=1, 129 tệp) từ một ổ bi. Thêm vào đó, ba trạng thái sức khỏe được phân định dựa trên các ngưỡng phần trăm TTF định tính cố định ([0, 60)%, [60, 90)%, [90, 100]%) thay vì dựa trên các tiêu chí suy giảm cơ học thực tế hay dấu hiệu lỗi rung động vật lý. Việc huấn luyện và kiểm thử trên các lát cắt thời gian của cùng một ổ bi mà không có kiểm định chéo trên nhiều ổ bi hoặc nhiều lần thử nghiệm khác nhau làm giảm tính hợp lệ khoa học của khả năng tổng quát hóa.

### Tính nguyên bản / tính mới — 2/5

**Bằng chứng:**  
[Mục 2.1-2.2, Trang 3-4; Hình 1, Trang 4; Mục 1, Trang 3]

**Giải thích:**  
Các thành phần kỹ thuật đề xuất chủ yếu là các kỹ thuật kỹ thuật phổ biến: trích xuất biểu đồ phổ thời gian - tần số 2D STFT từ rung động, trích xuất đặc trưng thống kê 6 chiều đơn giản (trung bình, độ lệch chuẩn, độ dốc) từ nhiệt độ và kết hợp chúng bằng cơ chế ghép nối muộn (late-fusion) thông thường trước lớp tuyến tính. Quy trình huấn luyện hai giai đoạn và phân chia theo thời gian là phương pháp thực nghiệm tốt trong phân tích chuỗi thời gian suy thoái nhưng có tính mới về mặt phương pháp luận hoặc thuật toán còn hạn chế.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
[Mục 1-6, Trang 3-9; Hình 1-4; Bảng 1-4]

**Giải thích:**  
Bản thảo có cấu trúc mạch lạc, súc tích và diễn đạt rõ ràng. Các hình vẽ (đặc biệt là sơ đồ luồng xử lý ở Hình 1 và so sánh giao thức ở Hình 2) cùng các bảng biểu truyền tải hiệu quả phương pháp và kết quả. Các tác giả cũng thẳng thắn thừa nhận hạn chế về việc chỉ dùng một lần chạy thử nghiệm và cách chia ngưỡng định tính trong phần kết luận.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
[Mục 1, Trang 3; Mục 2, Trang 3-4; Mục 6, Trang 9]

**Giải thích:**  
Phạm vi hội nghị không được cung cấp rõ ràng. Mức độ phù hợp chủ đề được ước lượng dựa trên lĩnh vực nghiên cứu của bài báo. Nghiên cứu rất phù hợp với các hội nghị về giám sát tình trạng thiết bị, bảo trì dự đoán, IoT công nghiệp và học sâu ứng dụng cho máy móc quay.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
[Tài liệu tham khảo, Trang 9-10, các mục từ [1] đến [16]]

**Giải thích:**  
Danh mục tài liệu tham khảo bao quát được các khảo sát cốt lõi về chẩn đoán lỗi bằng học sâu và các công trình dung hợp đa phương thức liên quan. Tuy nhiên, danh mục chỉ có 16 tài liệu và còn thiếu các bộ dữ liệu đo kiểm chuẩn suy thoái run-to-failure phổ biến (như PRONOSTIA/FEMTO, IMS, XJTU-SY) cũng như các nghiên cứu tiêu chuẩn về xây dựng chỉ số sức khỏe vật lý (HI) trong chẩn đoán suy hao ổ bi.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bản thảo chưa đủ độ hoàn thiện để xuất bản tạp chí do phần đánh giá thực nghiệm hoàn toàn phụ thuộc vào một lần chạy thử nghiệm ổ bi duy nhất (RUNS=1) cùng các ngưỡng phân định giai đoạn mang tính kinh nghiệm chủ quan. Một bài báo tạp chí tiêu chuẩn đòi hỏi kiểm chứng sâu rộng trên nhiều ổ bi vật lý, điều kiện tải/tốc độ đa dạng, các tập chuẩn công khai (như FEMTO/PRONOSTIA, XJTU-SY) và so sánh với các mô hình chẩn đoán/dự báo chuỗi thời gian hiện đại.

### Tiềm năng đổi mới của ý tưởng đề xuất — 2/5

**Bằng chứng:**  
[Mục 2.1-2.2, Trang 3-4; Mục 5.1, Trang 8-9]

**Giải thích:**  
Việc kết hợp STFT với các đặc trưng thống kê nhiệt độ đơn giản tuy mang tính thực tế nhưng có tiềm năng đổi mới dài hạn không cao, do cơ chế ghép nối muộn không mô hình hóa được tương tác thời gian phức tạp giữa các phương thái. Hướng nghiên cứu tiếp theo sẽ cần các bước tiến nền tảng về thích ứng miền giữa các ổ bi, học biểu diễn tự giám sát hoặc mô hình suy thoái kết hợp vật lý.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
[Mục 2.2, Trang 4; Mục 3.1, Trang 4; Mục 5.1, Trang 8-9]

**Giải thích:**  
Khung đề xuất có tính khả thi triển khai thực tế cao. Hệ thống hoạt động trên các cửa sổ 1.0 giây với biến đổi STFT và bộ mã hóa ResNet 2D gọn nhẹ, yêu cầu tài nguyên tính toán thấp (huấn luyện trên GPU phổ thông RTX 2060). Thiết kế ghép nối muộn và đặc trưng nhiệt độ 6 chiều tạo ra chi phí tính toán không đáng kể, rất phù hợp triển khai tại biên hoặc gần cảm biến trong công nghiệp.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer đối với lĩnh vực xử lý tín hiệu công nghiệp, giao thức đánh giá chuỗi thời gian, dung hợp đa cảm biến và học sâu cho bảo trì dự đoán, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Theo tiêu chuẩn phản biện khoa học nghiêm ngặt, việc kiểm chứng thực nghiệm cốt lõi của bài báo là chưa đầy đủ. Việc đánh giá bộ phân loại suy thoái ba giai đoạn trên các lát cắt thời gian của một lần chạy duy nhất (RUNS=1) đồng nghĩa với việc mô hình được kiểm thử trên giai đoạn sau của chính ổ bi vật lý đã dùng để huấn luyện/chọn mô hình. Điều này khiến người đọc không thể xác định liệu mô hình học được quy luật suy thoái tổng quát hay chỉ ghi nhớ đặc tính quỹ đạo của riêng ổ bi đó. Hơn nữa, ranh giới các giai đoạn sức khỏe được gán định tính dựa trên tỷ lệ phần trăm tuổi thọ tùy ý thay vì có căn cứ cơ học xác thực. Dù văn phong tốt và động lực về giao thức tránh rò rỉ dữ liệu hợp lý, bằng chứng thực nghiệm trên nhiều ổ bi là điều kiện bắt buộc trước khi có thể chấp nhận công bố.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo trình bày một khung làm việc đa phương thái gọn nhẹ để phân loại ba giai đoạn sức khỏe của ổ bi (Bình thường, Suy giảm, Lỗi) sử dụng phổ STFT từ rung động 2 trục và bộ đặc trưng thống kê nhiệt độ 6 chiều. Các tác giả đưa ra giao thức đánh giá theo chuỗi thời gian căn theo thời gian hỏng (TTF) để ngăn chặn rò rỉ dữ liệu do chồng lấn cửa sổ. Mặc dù ý tưởng về giao thức đánh giá thời gian rất đúng đắn và bài viết rõ ràng, phần đánh giá thực nghiệm bị hạn chế nghiêm trọng do chỉ dựa trên một lần chạy thử nghiệm ổ bi duy nhất (RUNS=1) và các định nghĩa giai đoạn mang tính định tính.

### Điểm mạnh

1. Nhận diện rõ ràng và có giải pháp phương pháp luận xử lý vấn đề rò rỉ dữ liệu thời gian do chồng lấn cửa sổ thông qua phân chia TTF liên tục và tổng hợp theo tệp.
2. Kiến trúc gọn nhẹ và thực tế, kết hợp biểu đồ phổ STFT 2D với bộ đặc trưng nhiệt độ 6 chiều tối giản, phù hợp cho thiết bị biên hạn chế tài nguyên.
3. Báo cáo minh bạch về các hạn chế liên quan đến việc đánh giá trên một lần chạy duy nhất và các nhầm lẫn ở vùng chuyển tiếp trong phần kết luận.

### Các nội dung cần chỉnh sửa

1. Đánh giá trên các bộ dữ liệu suy thoái nhiều ổ bi: Tác giả cần kiểm chứng phương pháp trên nhiều lần chạy ổ bi độc lập (ví dụ sử dụng FEMTO/PRONOSTIA, XJTU-SY hoặc IEEE PHM 2012 theo giao thức leave-one-bearing-out) để chứng minh khả năng tổng quát hóa trên các thiết bị vật lý khác nhau.
2. Cơ sở hóa việc phân định giai đoạn sức khỏe bằng chỉ số vật lý: Thay vì gán các khoảng phần trăm tuổi thọ cố định định tính ([0, 60)%, [60, 90)%), cần cung cấp cơ sở vật lý hoặc phân ngưỡng dựa trên tiêu chuẩn rung động ISO, xu hướng Kurtosis/RMS, hoặc các phương pháp xây dựng chỉ số sức khỏe (HI) chuẩn.
3. Khảo sát và báo cáo độ ổn định của các baseline qua nhiều seed ngẫu nhiên: Cung cấp giá trị trung bình ± độ lệch chuẩn qua nhiều seed ngẫu nhiên cho tất cả các mô hình, đồng thời làm rõ nguyên nhân khiến mô hình CNN chỉ dùng rung động bị sụt giảm nghiêm trọng (Acc=0.3333, Macro-F1=0.2500) trong thử nghiệm thời gian.
4. Mở rộng so sánh với các mô hình cơ sở: Bổ sung so sánh với các mô hình học sâu chẩn đoán/dự báo chuỗi thời gian tiêu chuẩn gần đây (như 1D-CNN, LSTM/GRU, TCN, hoặc Cross-Modal Transformer) dưới cùng giao thức thời gian.

---

## Nhận xét dành cho TPC Member

Bài báo giải quyết bài toán phân loại giai đoạn suy thoái của ổ bi theo chuỗi thời gian sử dụng phổ STFT rung động và đặc trưng nhiệt độ gọn nhẹ dưới giao thức phân chia thời gian liên tục. Điểm mạnh chính là nhận thức đúng đắn và tránh được rò rỉ dữ liệu do chồng lấn cửa sổ. Tuy nhiên, điểm yếu chí mạng là toàn bộ đánh giá thực nghiệm chỉ được thực hiện trên một lần chạy ổ bi duy nhất (RUNS=1, 129 tệp) với các ranh giới giai đoạn được gán định tính. Việc kiểm thử giai đoạn cuối đời trên cùng một ổ bi vật lý dùng để huấn luyện giai đoạn đầu không đủ chứng minh khả năng tổng quát hóa trên các thiết bị khác nhau. Theo tiêu chuẩn phản biện nghiêm ngặt, đây là thiếu sót thực nghiệm mang tính then chốt. Tôi đề xuất Reject. Độ tự tin của reviewer: 4/5.
