# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 3/5

**Evidence:**  
[Section 4.1, Page 8; Section 4.2, Pages 8-10; Section 5, Page 11]. The paper introduces a clear BFS+PPR formulation on subgraphs and evaluates on 576 questions. However, the exact model names for the LLM judge and generator are omitted, 2-hop questions are generated from the KG itself (posing construct validity risks), and no statistical significance testing is conducted.

**Explanation:**  
The methodology is mathematically grounded in Personalized PageRank and BFS flow accumulation. Nonetheless, using an undisclosed LLM judge without human validation or position-bias control, combined with circular benchmark generation for 2-hop questions, creates threats to internal and construct validity.

### Originality — 3/5

**Evidence:**  
[Section 2, Page 2; Section 3.2, Pages 4-6]. The work adapts Personalized PageRank ideas from HippoRAG and Jeh & Widom into the LightRAG architecture via BFS flow accumulation followed by PPR refinement.

**Explanation:**  
The novelty represents an engineering and algorithmic synthesis of existing ideas (PPR propagation and LightRAG indexing) applied to university lecture data rather than a fundamentally new theoretical paradigm.

### Quality of writing — 4/5

**Evidence:**  
[Figures 1-4, Pages 4-7; Tables 1-3, Pages 8-10]. The paper is clearly structured, logically organized, and supported by informative architectural and mathematical diagrams.

**Explanation:**  
The manuscript presents concepts and system flows clearly. Minor formatting inconsistencies exist (e.g., mixing Vietnamese labels 'Loại', 'Tổng', 'Chế độ' in Tables 1-3 within an English manuscript).

### Topical suitability — 5/5

**Evidence:**  
[Section 1, Pages 1-2]. The topic directly targets Graph-based Question Answering, Knowledge Graphs, and Retrieval-Augmented Generation.

**Explanation:**  
The paper fits conferences and workshops focused on natural language processing, information retrieval, knowledge engineering, and applied AI systems.

### Completeness of References — 3/5

**Evidence:**  
[Section 'References', Pages 11-12, Citations 1-7]. The reference list contains only 7 citations, covering core milestones (RAG, GraphRAG, LightRAG, HippoRAG, PPR, BM25, BGE-M3).

**Explanation:**  
While the cited papers are highly relevant, the bibliography is brief and lacks broader coverage of multi-hop QA benchmarks, LLM-as-a-judge evaluation frameworks, and educational question answering literature.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The paper presents promising preliminary conference-level results, but it lacks human baseline validation, statistical significance testing, hyperparameter sensitivity analysis, and evaluation across broader external benchmarks required for a journal publication.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
[Section 3.2, Pages 4-7; Section 5, Page 11]. The graph ego-walk propagation strategy can be extended with query-guided path scoring, reciprocal rank fusion, and conversational memory.

**Explanation:**  
The proposed bridge node reinforcement approach provides practical inspiration for domain-specific RAG applications requiring cross-document relational navigation.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
[Section 3.1, Pages 2-4; Table 3, Page 10]. Implementation uses open-source components (Docling, bge-m3, pgvector, NetworkX). Latency is measured at p50=41.6s and p95=88.4s.

**Explanation:**  
The system architecture is concrete, practical, and decoupled. However, high p95 latency indicates that query-type routing or caching is required for real-time production deployment.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score indicates AI domain familiarity and assessment confidence rather than human professional experience.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The paper provides a well-motivated and structurally sound graph retrieval adaptation (ego-walk with BFS+PPR) for cross-course university question answering. While the experimental setup has limitations (undisclosed LLM models, lack of significance tests, and high tail latency), the empirical comparison across 576 questions and 5 retrieval modes provides sufficient technical value for conference presentation.

---

## Remarks to the Authors

### Brief Summary

This paper addresses multi-hop question answering over university lecture notes and textbooks using a customized LightRAG framework. The authors propose 'graph ego-walk', a retrieval mode combining breadth-first search flow accumulation with Personalized PageRank refinement to prioritize structural bridge nodes. Evaluated on a 576-question benchmark across five categories, the proposed graph mode achieves the highest rank-1 wins overall and on 2-hop bridging reasoning queries.

### Strong Aspects

1. Clear problem formulation addressing the limitation of pure semantic/vector retrieval on multi-step cross-course reasoning tasks [Section 1, Page 1; Section 2, Page 2].
2. Sound mathematical adaptation of Personalized PageRank with degree-normalized BFS flow accumulation to reward multi-path bridge nodes [Section 3.2, Pages 4-6, Equations 1-3].
3. Systematic comparison across 5 distinct retrieval modes (BM25, Naive, Hybrid, Mix, Graph) over 576 queries [Section 4.1-4.2, Pages 8-10, Tables 1-2].
4. Honest reporting and insightful analysis of trade-offs, specifically regarding the polarization of graph mode and high p95 query latency [Section 4.2, Pages 9-10, Table 3].

### Recommended Changes

1. Specify exact LLM model names, versions, and hyperparameter values (alpha, lambda, theta, K, N) used for extraction, generation, and LLM judge evaluation [Section 3.1, Page 3; Section 4.1, Page 8].
2. Mitigate construct validity threats in the 2-hop benchmark by incorporating human-authored questions or validating LLM judge decisions against human expert judgments [Section 4.1, Page 8; Section 5, Page 11].
3. Include statistical significance tests (e.g., Wilcoxon signed-rank test or bootstrap confidence intervals) for Table 1 and Table 2 comparisons [Section 4.2, Pages 8-9].
4. Fix table header language consistency by translating Vietnamese labels ('Loại', 'Tổng', 'Chế độ') in Tables 1, 2, and 3 into English [Section 4.2, Pages 8-10].
5. Expand the bibliography beyond 7 references to include standard multi-hop QA benchmarks and LLM evaluation studies [Section 'References', Pages 11-12].

---

## Remarks for TPC Member

The paper addresses cross-course question answering by proposing 'graph ego-walk' (BFS flow propagation + PPR refinement) within LightRAG. The main strength is the principled graph traversal formulation and clear empirical gains on 2-hop bridging queries. The main concerns are the lack of specified LLM model identities, reliance on an automated LLM judge without human calibration, circular synthetic benchmark creation for 2-hop queries, and absence of statistical significance tests. These issues represent major but fixable presentation and validation gaps. Given the solid engineering implementation and interesting empirical trade-off analysis, I recommend Accept. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 3/5

**Bằng chứng:**  
[Mục 4.1, Trang 8; Mục 4.2, Trang 8-10; Mục 5, Trang 11]. Bài báo xây dựng công thức kết hợp BFS và PPR hợp lý trên đồ thị con và đánh giá trên 576 câu hỏi. Tuy nhiên, tên mô hình LLM judge và generator không được công bố cụ thể, bộ dữ liệu 2-hop được sinh tự động từ chính KG (nguy cơ sai lệch tính hợp lệ cấu trúc), và thiếu kiểm định ý nghĩa thống kê.

**Giải thích:**  
Phương pháp luận có cơ sở toán học rõ ràng từ Personalized PageRank và cộng dồn luồng BFS. Tuy nhiên, việc sử dụng LLM judge không nêu rõ phiên bản, thiếu đối chứng chuyên gia con người, cùng cách sinh câu hỏi 2-hop phụ thuộc cấu trúc đồ thị tạo ra rủi ro về độ tin cậy thực nghiệm.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
[Mục 2, Trang 2; Mục 3.2, Trang 4-6]. Nghiên cứu kế thừa ý tưởng Personalized PageRank từ HippoRAG và Jeh & Widom vào khung LightRAG thông qua cơ chế tích lũy luồng BFS kết hợp tinh chỉnh PPR.

**Giải thích:**  
Tính mới chủ yếu mang tính kỹ thuật tổng hợp khi tích hợp cơ chế lan truyền đồ thị PPR vào kiến trúc LightRAG trên miền dữ liệu học liệu đại học, chưa tạo ra đột phá lý thuyết mới.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
[Hình 1-4, Trang 4-7; Bảng 1-3, Trang 8-10]. Bài báo được bố cục mạch lạc, văn phong kỹ thuật rõ ràng và có sơ đồ kiến trúc, minh họa luồng toán học trực quan.

**Giải thích:**  
Nội dung được trình bày dễ hiểu và mạch lạc. Điểm trừ nhỏ là các bảng 1, 2, 3 vẫn giữ tiêu đề cột tiếng Việt trong một bài báo viết bằng tiếng Anh.

### Mức độ phù hợp chủ đề — 5/5

**Bằng chứng:**  
[Mục 1, Trang 1-2]. Đề tài tập trung trực tiếp vào hỏi đáp dựa trên đồ thị tri thức và RAG.

**Giải thích:**  
Bài báo hoàn toàn phù hợp với các hội nghị về xử lý ngôn ngữ tự nhiên, thu nhận thông tin, kỹ nghệ tri thức và ứng dụng AI.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
[Phần Tài liệu tham khảo, Trang 11-12, Trích dẫn 1-7]. Danh mục chỉ gồm 7 trích dẫn, bao gồm các mốc chính nhưng còn khá mỏng.

**Giải thích:**  
Dù các tài liệu được trích dẫn đều phù hợp, số lượng 7 tài liệu là quá ít, thiếu các nghiên cứu về đánh giá đa bước (multi-hop QA), phương pháp LLM-as-a-judge và ứng dụng hỏi đáp trong giáo dục.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bài báo có kết quả bước đầu phù hợp cấp độ hội nghị, nhưng chưa đủ độ hoàn thiện cho tạp chí do thiếu đánh giá đối chứng chuyên gia người, kiểm định thống kê và thử nghiệm trên các bộ dữ liệu mở rộng bên ngoài.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
[Mục 3.2, Trang 4-7; Mục 5, Trang 11]. Cơ chế lan truyền ego-walk trên đồ thị có tiềm năng mở rộng kết hợp cùng tính điểm đường đi (path scoring), RRF và bộ nhớ hội thoại.

**Giải thích:**  
Cách tiếp cận tăng cường nút cầu nối cung cấp hướng tham khảo thực tế cho các hệ thống RAG chuyên miền cần liên kết dữ liệu giữa nhiều tài liệu.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
[Mục 3.1, Trang 2-4; Bảng 3, Trang 10]. Hệ thống xây dựng trên các công cụ mã nguồn mở quen thuộc. Độ trễ thực nghiệm đạt p50=41.6s và p95=88.4s.

**Giải thích:**  
Kiến trúc hệ thống khả thi và dễ triển khai thực tế. Tuy nhiên độ trễ p95 tương đối cao đòi hỏi cần có cơ chế định tuyến câu hỏi để tối ưu vận hành.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin đánh giá của AI reviewer, không phải kinh nghiệm nghề nghiệp cá nhân.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Bài báo đề xuất giải pháp tìm kiếm theo đồ thị hợp lý (ego-walk kết hợp BFS và PPR) cho bài toán hỏi đáp tài liệu học tập đa môn học. Dù còn hạn chế về mặt công bố chi tiết mô hình LLM và thiếu kiểm định thống kê, kết quả thực nghiệm trên 576 câu hỏi và 5 chế độ truy xuất đem lại giá trị kỹ thuật đáng ghi nhận cho một hội nghị chuyên ngành.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo giải quyết bài toán hỏi đáp đa bước trên học liệu đại học bằng cách mở rộng khung LightRAG. Tác giả đề xuất chế độ truy xuất 'graph ego-walk' kết hợp tích lũy luồng BFS và tinh chỉnh Personalized PageRank để củng cố các thực thể cầu nối. Thử nghiệm trên bộ 576 câu hỏi thuộc 5 danh mục cho thấy phương pháp đạt số lần thắng hạng 1 cao nhất tổng thể và vượt trội ở nhóm câu hỏi suy luận 2-hop.

### Điểm mạnh

1. Xác định bài toán rõ ràng, giải quyết đúng điểm yếu của tìm kiếm vector thuần túy trên các câu hỏi suy luận liên kết giữa các môn học [Mục 1, Trang 1; Mục 2, Trang 2].
2. Cơ sở toán học chặt chẽ khi kết hợp chuẩn hóa bậc trong BFS với tính chất tuyến tính của Personalized PageRank để làm nổi bật các nút cầu nối [Mục 3.2, Trang 4-6, Công thức 1-3].
3. Thực nghiệm so sánh có hệ thống giữa 5 chế độ truy xuất trên 576 câu hỏi thuộc 5 nhóm chức năng [Mục 4.1-4.2, Trang 8-10, Bảng 1-2].
4. Phân tích thẳng thắn về tính phân cực chất lượng và sự gia tăng độ trễ truy vấn p95 ở chế độ đồ thị [Mục 4.2, Trang 9-10, Bảng 3].

### Các nội dung cần chỉnh sửa

1. Bổ sung tên mô hình, phiên bản cụ thể và các siêu tham số (alpha, lambda, theta, K, N) cho các bước trích xuất, sinh câu trả lời và LLM judge [Mục 3.1, Trang 3; Mục 4.1, Trang 8].
2. Giảm thiểu rủi ro tính hợp lệ cấu trúc ở tập 2-hop bằng cách bổ sung câu hỏi do chuyên gia biên soạn hoặc đối chứng đánh giá của LLM judge với con người [Mục 4.1, Trang 8; Mục 5, Trang 11].
3. Bổ sung kiểm định ý nghĩa thống kê (như Wilcoxon signed-rank test) cho các kết quả trong Bảng 1 và Bảng 2 [Mục 4.2, Trang 8-9].
4. Chuẩn hóa ngôn ngữ trong Bảng 1, 2, 3 từ tiếng Việt ('Loại', 'Tổng', 'Chế độ') sang tiếng Anh cho đồng nhất toàn bài [Mục 4.2, Trang 8-10].
5. Mở rộng danh mục tài liệu tham khảo để bao quát thêm các công trình về multi-hop QA và đánh giá RAG [Phần Tài liệu tham khảo, Trang 11-12].

---

## Nhận xét dành cho TPC Member

Bài báo đề xuất phương pháp 'graph ego-walk' (lan truyền BFS kết hợp tinh chỉnh PPR) trên nền LightRAG cho bài toán hỏi đáp dữ liệu đại học. Điểm mạnh là phương pháp luận đồ thị chặt chẽ và cải thiện rõ rệt trên nhóm câu hỏi suy luận 2-hop. Điểm yếu chính là chưa nêu rõ danh tính các mô hình LLM, phụ thuộc vào LLM judge chưa qua đối chứng chuyên gia, sinh tập 2-hop tự động từ đồ thị và thiếu kiểm định thống kê. Các hạn chế này có thể khắc phục được trong bản hoàn thiện. Đề xuất: Accept. Độ tự tin reviewer: 4/5.
