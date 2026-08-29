# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 3/5

**Evidence:**  
[Section 4.1, Table 1, Table 2, Table 3] The study evaluates parsing, end-to-end autofill, and ranking across 300 multi-format documents and 50 user profiles. However, all evaluation relies exclusively on synthetic datasets and simulated profiles without human-in-the-loop trials, variance reporting, or statistical significance tests.

**Explanation:**  
The experimental design is sound for an applied system architecture, but the reliance on purely synthetic user data and lack of statistical error bounds limit the empirical rigor of the claims.

### Originality — 3/5

**Evidence:**  
[Section 1, Section 3, Figure 1] The core algorithms (RAG, Sentence-BERT embeddings, LLM inference, rule-based fallbacks) are standard existing techniques. The novelty lies in the engineering integration and application to multi-format offline form workflows.

**Explanation:**  
The originality is moderate/incremental from an algorithmic perspective, representing an engineering synthesis of document parsing and RAG rather than a fundamental theoretical or model breakthrough.

### Quality of writing — 4/5

**Evidence:**  
[Section 1 - Section 5, Figure 1] The paper is clearly structured, uses formal scientific English, provides well-organized tables, and clearly defines the mathematical formulations for evaluation metrics (Eq. 1-5).

**Explanation:**  
The presentation is well organized and technically accessible. The system workflow diagram (Figure 1) and metric formulations are clear and easy to follow.

### Topical suitability — 5/5

**Evidence:**  
[Section 1, Section 3] The paper addresses document AI, applied natural language processing, information retrieval, and human-computer interaction workflows.

**Explanation:**  
The topic directly aligns with applied AI, document intelligence, and enterprise software engineering venues.

### Completeness of References — 4/5

**Evidence:**  
[References 1-23, Pages 11-13] Cites foundational document intelligence models (LayoutLMv1-v3, DocFormer, DocStruct, BROS, DONUT), RAG foundations (Lewis et al., Dense Passage Retrieval), and IR literature.

**Explanation:**  
The literature review is balanced and relevant across both document processing and dense retrieval domains, though citations of modern specialized form-filling benchmarks are somewhat sparse.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The manuscript presents a promising conference-level engineering prototype, but it relies exclusively on synthetic profiles without a live human user study, statistical significance tests, or deep architectural ablation of the LLM/embedding backbones required for archival journal depth.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
[Section 3, Section 5] The proposed framework provides a practical blueprint for integrating user memory and document parsers into administrative software and writing assistants.

**Explanation:**  
The concept has strong practical utility for digital government and enterprise paperwork automation, though its research extensibility relies heavily on standard RAG evolution.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
[Section 4.1, Table 1, Table 2] Implemented on commodity CPU hardware (AMD Ryzen 5 5500U, 8GB RAM, integrated graphics) using FastAPI and MySQL, achieving form latency of 41.86 ms/form.

**Explanation:**  
The system is lightweight, highly practical, and does not require expensive GPU infrastructure, making it realistic for immediate real-world deployment.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and assessment confidence rather than fabricated human professional experience.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
AutoFillAI provides a solid, end-to-end engineering solution for multi-format form autofill across DOCX, PDF, and XLSX documents. The evaluation demonstrates consistent accuracy (91.79%), high coverage (92.82%), fast CPU inference (41.86 ms), and substantial suggestion ranking gains (MRR 0.962). While the reliance on synthetic data and lack of statistical error bounds are notable limitations, the system design and practical deployment feasibility make it a valuable contribution for a conference presentation.

---

## Remarks to the Authors

### Brief Summary

This paper presents AutoFillAI, a multi-format form processing framework that automates field parsing and autofilling across DOCX, XLSX, and PDF documents. By combining format-specific parsers, ontology-based field normalization, RAG-based user memory retrieval, and feedback learning, the system achieves 91.79% accuracy, 92.82% coverage, and an MRR of 0.962 on Vietnamese administrative benchmarks while operating efficiently on commodity CPU hardware.

### Strong Aspects

1. Practical Multi-Format Architecture: Successfully bridges the gap between web autofill and offline business/administrative document formats (Word, Excel, PDF).
2. High Operational Efficiency: Achieves sub-50 ms form processing latency (41.86 ms/form) on standard commodity CPU hardware without requiring dedicated GPUs.
3. Effective Retrieval and Ranking: Demonstrates significant improvements in cross-field (93.75% Hit@1) and same-field (96.88% Hit@1) suggestion accuracy over rule-based baselines.
4. Comprehensive Document Benchmark: Introduces the AdminVN dataset with 300 forms and 3,090 annotated fields across three common office document formats.

### Recommended Changes

1. Disclose Exact Underlying Models: The manuscript mentions embedding vectors and LLM selection [Section 3, Section 4] but omits the exact model names, parameter sizes, vector dimensions, and temperature settings used in the experiments. Please provide full architectural and model specifications.
2. Address Synthetic Data Limitations: All 50 user profiles and 300 forms rely on synthetic data [Section 4.1, Section 4.2]. Authors should include a discussion or pilot trial on real-world user interactions to evaluate behavior when dealing with noisy, unstandardized user inputs.
3. Explain Wrong-fill Trade-off: In Table 2, the Proposed method introduces a 1.03% wrong-fill rate compared to 0.00% in RAG-only, while achieving identical accuracy (91.79%). Please provide an error analysis explaining why candidate aggregation increased wrong-fills despite improving coverage.
4. Add Variance and Statistical Significance: All experimental metrics are reported as single scalar values without confidence intervals, standard deviations across random seeds, or significance tests.

---

## Remarks for TPC Member

The paper addresses automated form completion for semi-structured documents (DOCX, PDF, XLSX) by combining document parsing, ontology mapping, and RAG-based user memory retrieval. The main strength is its complete, deployable engineering architecture that runs efficiently on commodity CPUs (41.86 ms/form). The primary concern is the reliance on purely synthetic data and the omission of exact LLM/embedding model names and statistical variance. I consider these concerns major but fixable in camera-ready revisions. Given the solid engineering contribution, high practical utility, and clear evaluation, I recommend Accept. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 3/5

**Bằng chứng:**  
[Mục 4.1, Bảng 1, Bảng 2, Bảng 3] Nghiên cứu đánh giá trích xuất cấu trúc, tự động điền end-to-end và xếp hạng gợi ý trên 300 biểu mẫu đa định dạng và 50 hồ sơ người dùng. Tuy nhiên, toàn bộ thực nghiệm dựa trên dữ liệu tổng hợp và hồ sơ mô phỏng, thiếu thử nghiệm người dùng thực tế, độ lệch chuẩn và kiểm định ý nghĩa thống kê.

**Giải thích:**  
Thiết kế thực nghiệm hợp lý cho một kiến trúc hệ thống ứng dụng, nhưng việc phụ thuộc hoàn toàn vào dữ liệu người dùng tổng hợp và thiếu khoảng tin cậy thống kê làm giảm độ tin cậy thực nghiệm của các kết luận.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
[Mục 1, Mục 3, Hình 1] Các thuật toán cốt lõi (RAG, vector nhúng Sentence-BERT, suy luận LLM, quy tắc dự phòng) đều là kỹ thuật đã có. Tính mới chủ yếu nằm ở sự tích hợp kỹ thuật hệ thống và áp dụng cho quy trình xử lý biểu mẫu ngoại tuyến đa định dạng.

**Giải thích:**  
Tính nguyên bản ở mức độ vừa phải/tiệm tiến xét trên góc độ thuật toán, đại diện cho sự kết hợp kỹ thuật giữa phân tích tài liệu và RAG thay vì một đột phá mô hình hoặc lý thuyết mới.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
[Mục 1 - Mục 5, Hình 1] Bài báo có cấu trúc mạch lạc, sử dụng tiếng Anh học thuật chuẩn mực, trình bày bảng biểu rõ ràng và định nghĩa công thức toán học tường minh cho các thang đo đánh giá (Công thức 1-5).

**Giải thích:**  
Cách trình bày rất mạch lạc và dễ tiếp cận về mặt kỹ thuật. Sơ đồ quy trình hệ thống (Hình 1) và các công thức toán học đo lường được mô tả tường minh.

### Mức độ phù hợp chủ đề — 5/5

**Bằng chứng:**  
[Mục 1, Mục 3] Bài báo giải quyết bài toán AI xử lý tài liệu, xử lý ngôn ngữ tự nhiên ứng dụng, truy xuất thông tin và tối ưu hóa tương tác người - máy.

**Giải thích:**  
Chủ đề hoàn toàn phù hợp với các hội nghị về AI ứng dụng, xử lý tài liệu thông minh và công nghệ phần mềm doanh nghiệp.

### Mức độ đầy đủ của tài liệu tham khảo — 4/5

**Bằng chứng:**  
[Tài liệu tham khảo 1-23, Trang 11-13] Trích dẫn đầy đủ các mô hình trí tuệ tài liệu nền tảng (LayoutLMv1-v3, DocFormer, DocStruct, BROS, DONUT), các công trình RAG cốt lõi (Lewis et al., Dense Passage Retrieval) và tài liệu truy xuất thông tin.

**Giải thích:**  
Danh mục tài liệu tham khảo cân đối và bao quát cả hai lĩnh vực xử lý tài liệu và truy xuất dày đặc, dù các trích dẫn về benchmark điền biểu mẫu chuyên biệt hiện đại còn khá ít.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bản thảo trình bày một nguyên mẫu kỹ thuật hứa hẹn ở cấp độ hội nghị, nhưng phụ thuộc hoàn toàn vào hồ sơ tổng hợp mà thiếu thử nghiệm với người dùng thực tế, kiểm định thống kê và phân tích sâu các thành phần kiến trúc mô hình ngôn ngữ/nhúng cần thiết cho một bài báo tạp chí chuyên sâu.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
[Mục 3, Mục 5] Khung làm việc đề xuất cung cấp một thiết kế thực tế để tích hợp bộ nhớ người dùng và bộ phân tích tài liệu vào phần mềm hành chính và trợ lý soạn thảo.

**Giải thích:**  
Ý tưởng có giá trị thực tiễn cao cho chuyển đổi số hành chính công và tự động hóa giấy tờ doanh nghiệp, dù tiềm năng mở rộng nghiên cứu phụ thuộc nhiều vào sự phát triển chung của RAG.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
[Mục 4.1, Bảng 1, Bảng 2] Được triển khai trên phần cứng CPU phổ thông (AMD Ryzen 5 5500U, 8GB RAM, đồ họa tích hợp) sử dụng FastAPI và MySQL, đạt độ trễ xử lý 41.86 ms/biểu mẫu.

**Giải thích:**  
Hệ thống nhẹ, tính khả thi thực tế rất cao và không đòi hỏi hạ tầng GPU đắt tiền, phù hợp triển khai thực tế ngay trên máy tính văn phòng.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
AutoFillAI mang lại giải pháp kỹ thuật hoàn chỉnh và thiết thực cho bài toán tự động điền biểu mẫu đa định dạng trên DOCX, PDF và XLSX. Thực nghiệm chứng minh độ chính xác ổn định (91.79%), độ bao phủ cao (92.82%), tốc độ suy luận nhanh trên CPU (41.86 ms) và chất lượng xếp hạng vượt trội (MRR 0.962). Dù việc sử dụng dữ liệu tổng hợp và thiếu kiểm định thống kê là những hạn chế cần hoàn thiện, thiết kế hệ thống và tính khả thi triển khai thực tế của bài báo là đóng góp giá trị xứng đáng được chấp nhận tại hội nghị.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo giới thiệu AutoFillAI, một khung làm việc xử lý biểu mẫu đa định dạng nhằm tự động hóa việc trích xuất trường dữ liệu và tự động điền trên các tài liệu DOCX, XLSX và PDF. Bằng cách kết hợp các bộ phân tích định dạng, chuẩn hóa bản thể học, truy xuất bộ nhớ người dùng qua RAG và cơ chế học phản hồi, hệ thống đạt độ chính xác 91.79%, độ bao phủ 92.82% và MRR 0.962 trên bộ dữ liệu hành chính Việt Nam với hiệu năng xử lý nhanh trên phần cứng CPU thông thường.

### Điểm mạnh

1. Kiến trúc đa định dạng thực tế: Thu hẹp thành công khoảng cách giữa tự động điền trên web và các định dạng tài liệu văn phòng/hành chính ngoại tuyến (Word, Excel, PDF).
2. Hiệu quả vận hành cao: Đạt độ trễ xử lý biểu mẫu dưới 50 ms (41.86 ms/biểu mẫu) trên phần cứng CPU phổ thông mà không cần GPU chuyên dụng.
3. Truy xuất và xếp hạng hiệu quả: Thể hiện sự vượt trội rõ rệt trong độ chính xác gợi ý liên trường (Hit@1 đạt 93.75%) và cùng trường (Hit@1 đạt 96.88%) so với phương pháp dựa trên luật.
4. Bộ dữ liệu thử nghiệm phong phú: Xây dựng tập dữ liệu AdminVN với 300 biểu mẫu và 3.090 trường được gán nhãn trên ba định dạng tài liệu văn phòng phổ biến.

### Các nội dung cần chỉnh sửa

1. Công bố chi tiết các mô hình nền tảng: Bản thảo đề cập đến vector nhúng và LLM ra quyết định [Mục 3, Mục 4] nhưng chưa nêu rõ tên mô hình cụ thể, kích thước tham số, số chiều vector và tham số nhiệt độ. Tác giả cần bổ sung đầy đủ thông số kỹ thuật của các mô hình này.
2. Bổ sung đánh giá giới hạn của dữ liệu tổng hợp: Toàn bộ 50 hồ sơ người dùng và 300 biểu mẫu đều là dữ liệu tổng hợp [Mục 4.1, Mục 4.2]. Tác giả nên bổ sung thảo luận hoặc thử nghiệm thí điểm với người dùng thực tế để đánh giá hành vi hệ thống khi dữ liệu nhập vào bị nhiễu.
3. Phân tích sự đánh đổi ở tỷ lệ điền sai: Trong Bảng 2, phương pháp đề xuất có tỷ lệ điền sai 1.03% trong khi RAG-only đạt 0.00%, dù độ chính xác tương đương (91.79%). Cần bổ sung phân tích lỗi giải thích nguyên nhân việc tổng hợp ứng viên làm tăng tỷ lệ điền sai khi mở rộng độ bao phủ.
4. Bổ sung độ lệch chuẩn và kiểm định thống kê: Các kết quả thực nghiệm hiện tại chỉ báo cáo giá trị đơn lẻ, thiếu khoảng tin cậy, độ lệch chuẩn qua nhiều lượt chạy hoặc kiểm định ý nghĩa thống kê.

---

## Nhận xét dành cho TPC Member

Bài báo giải quyết bài toán tự động điền biểu mẫu bán cấu trúc (DOCX, PDF, XLSX) thông qua việc kết hợp phân tích cấu trúc, ánh xạ bản thể học và truy xuất bộ nhớ người dùng dựa trên RAG. Điểm mạnh chính là kiến trúc kỹ thuật hoàn chỉnh, có thể triển khai thực tế trên CPU phổ thông với độ trễ thấp (41.86 ms/biểu mẫu). Hạn chế chính là việc phụ thuộc hoàn toàn vào dữ liệu tổng hợp và chưa công bố chi tiết tên mô hình LLM/embedding cũng như độ lệch chuẩn thống kê. Tôi đánh giá hạn chế này ở mức đáng kể nhưng có thể khắc phục được trong bản hoàn thiện. Với đóng góp kỹ thuật vững chắc và tính ứng dụng cao, tôi khuyến nghị Chấp nhận (Accept). Độ tự tin của reviewer: 4/5.
