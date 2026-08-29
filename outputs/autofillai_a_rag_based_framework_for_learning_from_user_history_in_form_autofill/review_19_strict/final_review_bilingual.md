# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 2/5

**Evidence:**  
[Section 4, Page 6] outlines six experimental aspects: form parsing, end-to-end autofill, suggestion quality, robustness under incomplete memory, feedback learning, and writing assistance. However, the manuscript jumps directly from Section 4.3 [Page 10] to Section 5 Conclusion [Page 11], completely omitting experimental sections, tables, and discussions for form parsing, robustness, feedback learning, and writing assistance.

**Explanation:**  
The experimental validation suffers from critical gaps in reporting. While the abstract and conclusion claim specific quantitative results (e.g., 93.89% parsing F1-score, robustness under memory ablation, writing assistance gains), the corresponding methodology, experimental subsections, and evidence tables are missing from Section 4. Furthermore, the core LLM and embedding model specifications are omitted from Section 4.1.

### Originality — 3/5

**Evidence:**  
[Section 3, Pages 4–6, Figure 1] describes the integration of format-specific document parsers, schema normalization, RAG retrieval over user history, and LLM candidate selection with feedback loops.

**Explanation:**  
The system novelty lies in the practical integration of existing building blocks (document parsing, sentence embeddings, RAG, and LLM prompting) into a multi-format document autofill workflow. The individual components are standard techniques rather than fundamentally new algorithms.

### Quality of writing — 3/5

**Evidence:**  
[Section 1, 2, 3, Pages 1–6] are clearly written and well-structured, but the structural integrity is compromised in [Section 4, Pages 6–11] where several promised experimental subsections are missing prior to Section 5.

**Explanation:**  
The prose, motivation, and conceptual explanations are clear and easy to follow. However, omitting major result sections mentioned in the roadmap creates a substantial presentation discrepancy.

### Topical suitability — 4/5

**Evidence:**  
[Section 1, Pages 1–2] and [Section 3, Pages 4–6] address intelligent document processing, applied NLP, and information retrieval workflows.

**Explanation:**  
The topic is well-suited for applied AI, natural language processing, document engineering, and human-centric software tools.

### Completeness of References — 4/5

**Evidence:**  
[References 1–23, Pages 11–13] cite 23 peer-reviewed sources covering foundational information retrieval, evaluation metrics, document understanding models (LayoutLM, DocFormer, DocStruct, BROS, TAPAS), and dense retrieval/RAG (Sentence-BERT, DPR, ColBERT, RAG).

**Explanation:**  
The reference list provides relevant coverage of visual document understanding, dense passage retrieval, and standard IR evaluation. Citations to recent multi-modal document LLMs (e.g., Nougat, Donut extensions) could further strengthen the related work.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The manuscript is incomplete in its current form because key experimental sections and tables described in the text (form parsing evaluation, robustness under memory degradation, feedback learning, and writing assistance) are missing.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
[Section 3, Pages 4–6] proposes unifying multi-format desktop document processing with personalized episodic memory and feedback-driven re-indexing.

**Explanation:**  
The concept has strong practical utility for automating enterprise and public administration paperwork. Expanding from synthetic datasets to live assistive desktop plugins represents high industrial applicability.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
[Section 4.1, Table 1, Page 7] describes local deployment on commodity hardware (AMD Ryzen 5 5500U, 8GB RAM, FastAPI, MySQL, Python 3.11) with reported sub-50ms latency per form in [Table 2, Page 9].

**Explanation:**  
The architecture relies on standard, lightweight tech stacks (FastAPI, relational DB, standard parsing libraries), making it feasible to deploy on consumer-grade hardware.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence rather than human professional experience.

### Overall recommendation — Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
Under strict review standards, the manuscript cannot be accepted in its present state due to missing experimental subsections (parsing metrics, memory ablation, feedback dynamics, writing assistance) that are claimed in the abstract and Section 4 roadmap. Additionally, model specifications (embedding and LLM identifiers) must be explicitly documented to ensure reproducibility.

---

## Remarks to the Authors

### Brief Summary

The paper presents AutoFillAI, a multi-format document autofill framework designed to populate non-web forms (DOCX, PDF, XLSX) by combining format parsers, ontology normalization, RAG retrieval over user history, and LLM candidate selection with feedback learning. While the conceptual system design and initial results on suggestion ranking and autofill accuracy are promising, the experimental section is missing several promised evaluation modules.

### Strong Aspects

1. Addresses a practical, real-world research problem by extending autofill capabilities beyond HTML web forms to office document formats (DOCX, XLSX, PDF).
2. Proposes an end-to-end pipeline integrating document parsing, ontology normalization, semantic vector retrieval, and user feedback loops.
3. Demonstrates low operational latency (sub-50 ms/form) on commodity consumer hardware without requiring dedicated GPU acceleration.

### Recommended Changes

1. Include the missing experimental subsections and result tables for form parsing (F1-score 93.89%), robustness under incomplete memory, feedback-based learning adaptation, and writing assistance, which are referenced in Section 4 and Section 5 but omitted from the text.
2. Specify the exact embedding model (e.g., Sentence-BERT model name/dimensions), vector indexing mechanism, and Large Language Model (local vs API, version, temperature, prompt template) used in Section 4.1.
3. Report variance across multiple runs or conduct statistical significance tests (e.g., paired t-test or Wilcoxon signed-rank test) to validate the performance differences between Rule-only, Semantic Retrieval, and Proposed configurations.
4. Discuss the limitations of synthetic user profiles and outlines plans for user studies or validation on real-world heterogeneous documents.

---

## Remarks for TPC Member

The paper introduces an interesting and practically relevant framework for multi-format form autofill using RAG and ontology normalization. However, the manuscript is currently incomplete: Section 4 introduces six evaluation dimensions, but subsections and evidence tables for four of them (parsing, robustness, feedback learning, writing assistance) are missing before Section 5. Furthermore, essential model hyperparameters and LLM identifiers are omitted. Therefore, under strict conference criteria, the paper requires major completion and is recommended for Reject.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 2/5

**Bằng chứng:**  
[Mục 4, Trang 6] nêu rõ đánh giá tập trung vào 6 khía cạnh: trích xuất biểu mẫu, autofill toàn trình, chất lượng gợi ý, tính bền vững khi thiếu bộ nhớ, học từ phản hồi và hỗ trợ viết. Tuy nhiên, văn bản chuyển thẳng từ Mục 4.3 [Trang 10] sang Mục 5 Kết luận [Trang 11], thiếu hoàn toàn các phần thực nghiệm, bảng số liệu và thảo luận chi tiết cho phần parsing, robustness, feedback learning và writing assistance.

**Giải thích:**  
Đánh giá thực nghiệm gặp thiếu sót nghiêm trọng trong khâu trình bày dữ liệu. Dù tóm tắt và kết luận khẳng định các kết quả định lượng cụ thể (như F1-score trích xuất 93.89%, độ bền vững khi cắt giảm bộ nhớ, cải thiện hỗ trợ viết), các tiểu mục thực nghiệm và bảng số liệu tương ứng lại không xuất hiện trong Mục 4. Ngoài ra, tên mô hình LLM và embedding cốt lõi cũng không được nêu rõ tại Mục 4.1.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
[Mục 3, Trang 4–6, Hình 1] mô tả kiến trúc tích hợp các bộ phân tích định dạng tài liệu, chuẩn hóa lược đồ, truy xuất RAG trên lịch sử người dùng và lựa chọn ứng viên bằng LLM kết hợp vòng lặp phản hồi.

**Giải thích:**  
Tính mới của hệ thống nằm ở việc tích hợp thực tế các thành phần sẵn có (phân tích tài liệu, sentence embeddings, RAG và LLM) vào luồng tự động điền biểu mẫu đa định dạng. Các thành phần riêng lẻ là kỹ thuật tiêu chuẩn chứ không phải thuật toán mới về mặt lý thuyết.

### Chất lượng trình bày — 3/5

**Bằng chứng:**  
[Mục 1, 2, 3, Trang 1–6] được viết rõ ràng và mạch lạc, nhưng cấu trúc bài báo bị đứt đoạn ở [Mục 4, Trang 6–11] khi nhiều tiểu mục thực nghiệm đã cam kết ở phần giới thiệu lại bị thiếu hoàn toàn trước Mục 5.

**Giải thích:**  
Văn phong, động lực nghiên cứu và giải thích khái niệm mạch lạc, dễ hiểu. Tuy nhiên, việc bỏ sót các phần kết quả chính đã được liệt kê trong phần mở đầu tạo ra sự không nhất quán lớn về mặt cấu trúc.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
[Mục 1, Trang 1–2] và [Mục 3, Trang 4–6] tập trung vào xử lý tài liệu thông minh, NLP ứng dụng và các luồng truy xuất thông tin.

**Giải thích:**  
Chủ đề rất phù hợp với các hội nghị/tạp chí về AI ứng dụng, xử lý ngôn ngữ tự nhiên, kỹ thuật tài liệu và công cụ phần mềm tương tác người dùng.

### Mức độ đầy đủ của tài liệu tham khảo — 4/5

**Bằng chứng:**  
[Tài liệu tham khảo 1–23, Trang 11–13] trích dẫn 23 công trình bao gồm lý thuyết truy xuất thông tin, độ đo đánh giá, mô hình hiểu tài liệu (LayoutLM, DocFormer, DocStruct, BROS, TAPAS) và truy xuất mật độ/RAG (Sentence-BERT, DPR, ColBERT, RAG).

**Giải thích:**  
Danh mục tài liệu tham khảo bao quát tốt các nghiên cứu về hiểu tài liệu đa phương thức, truy xuất thông tin và RAG. Bổ sung thêm các trích dẫn về mô hình LLM tài liệu đa phương thức gần đây sẽ giúp phần tổng quan hoàn thiện hơn.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bản thảo chưa hoàn thiện ở dạng hiện tại do thiếu các tiểu mục và bảng dữ liệu thực nghiệm quan trọng đã cam kết trong bài (đánh giá trích xuất cấu trúc, độ bền vững khi cắt giảm bộ nhớ, học từ phản hồi và hỗ trợ viết).

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
[Mục 3, Trang 4–6] đề xuất hợp nhất quy trình xử lý tài liệu văn phòng đa định dạng với bộ nhớ ngữ cảnh cá nhân hóa và tái lập chỉ mục theo phản hồi.

**Giải thích:**  
Ý tưởng có giá trị ứng dụng thực tế cao trong việc tự động hóa thủ tục hành chính và văn phòng doanh nghiệp. Việc mở rộng từ tập dữ liệu giả lập sang các plugin hỗ trợ thực tế mang lại tiềm năng ứng dụng lớn.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
[Mục 4.1, Bảng 1, Trang 7] mô tả việc triển khai cục bộ trên phần cứng phổ thông (AMD Ryzen 5 5500U, 8GB RAM, FastAPI, MySQL, Python 3.11) với độ trễ dưới 50ms mỗi biểu mẫu trong [Bảng 2, Trang 9].

**Giải thích:**  
Kiến trúc sử dụng ngăn xếp công nghệ phổ biến, gọn nhẹ (FastAPI, CSDL quan hệ, các thư viện phân tích chuẩn), giúp việc triển khai trên thiết bị phổ thông hoàn toàn khả thi.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm số này thể hiện mức độ am hiểu lĩnh vực và độ tự tin đánh giá của AI reviewer, không đại diện cho kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Theo tiêu chuẩn đánh giá nghiêm ngặt, bài báo chưa thể được chấp nhận ở trạng thái hiện tại do thiếu các phần thực nghiệm quan trọng (đánh giá parsing, ablation bộ nhớ, khả năng học thích ứng và hỗ trợ viết) dù đã được tuyên bố ở tóm tắt và lộ trình Mục 4. Ngoài ra, thông tin định danh mô hình LLM và embedding cần được nêu rõ để đảm bảo tính tái lập.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo đề xuất AutoFillAI, một khung làm việc tự động điền biểu mẫu đa định dạng phi web (DOCX, PDF, XLSX) kết hợp các bộ phân tích định dạng, chuẩn hóa ontology, truy xuất RAG từ lịch sử người dùng và lựa chọn ứng viên bằng LLM có vòng lặp phản hồi. Mặc dù thiết kế hệ thống và kết quả ban đầu về xếp hạng gợi ý và độ chính xác autofill có triển vọng, phần thực nghiệm lại bị khuyết nhiều mô-đun đánh giá đã nêu.

### Điểm mạnh

1. Giải quyết bài toán thực tế có tính ứng dụng cao bằng cách mở rộng khả năng autofill vượt ra ngoài biểu mẫu web sang các định dạng tài liệu văn phòng (DOCX, XLSX, PDF).
2. Đề xuất một kiến trúc toàn trình kết hợp phân tích tài liệu, chuẩn hóa ontology, truy xuất ngữ nghĩa và vòng lặp phản hồi người dùng.
3. Đạt độ trễ xử lý thấp (dưới 50 ms/biểu mẫu) trên phần cứng máy tính phổ thông mà không cần GPU chuyên dụng.

### Các nội dung cần chỉnh sửa

1. Bổ sung các tiểu mục thực nghiệm và bảng kết quả còn thiếu về trích xuất biểu mẫu (F1-score 93.89%), độ bền vững khi thiếu bộ nhớ, khả năng thích ứng học từ phản hồi và hỗ trợ viết như đã nêu ở Mục 4 và Mục 5.
2. Nêu rõ tên mô hình embedding cụ thể (phiên bản Sentence-BERT, số chiều vector), cơ chế lập chỉ mục vector và mô hình ngôn ngữ lớn LLM (cục bộ hay qua API, phiên bản, nhiệt độ, mẫu prompt) trong Mục 4.1.
3. Báo cáo độ lệch chuẩn qua nhiều lần chạy hoặc thực hiện kiểm định ý nghĩa thống kê để chứng minh sự cải thiện giữa các cấu hình Rule-only, Semantic Retrieval và Proposed.
4. Thảo luận rõ hơn về các hạn chế khi chỉ sử dụng hồ sơ người dùng giả lập và đề xuất kế hoạch thử nghiệm người dùng thực tế.

---

## Nhận xét dành cho TPC Member

Bài báo giới thiệu một khung làm việc thú vị và có tính ứng dụng cao về tự động điền biểu mẫu đa định dạng sử dụng RAG và chuẩn hóa ontology. Tuy nhiên, bản thảo hiện tại chưa hoàn chỉnh: Mục 4 giới thiệu 6 khía cạnh đánh giá nhưng lại thiếu các tiểu mục và bảng số liệu cho 4 khía cạnh (parsing, độ bền vững, học từ phản hồi, hỗ trợ viết) trước khi sang Mục 5. Thêm vào đó, thông tin chi tiết về mô hình LLM và siêu tham số chưa được cung cấp. Do đó, theo tiêu chuẩn đánh giá nghiêm ngặt, bài báo cần hoàn thiện lớn và được đề xuất Reject.
