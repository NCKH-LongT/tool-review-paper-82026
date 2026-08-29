# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 3/5

**Evidence:**  
Section 3.2 details the BFS flow propagation (Eq. 1) and PPR refinement (Eq. 2) formulation with additive accumulation for multi-seed convergence. Section 4.1 describes the 576-question evaluation across 5 categories. However, Section 3.1 and 4.1 omit exact LLM model identities used for extraction and generation, and Section 4.2 lacks statistical significance tests for rank improvements.

**Explanation:**  
The methodological formulation of BFS propagation and PPR score accumulation is technically sound and directly targets multi-hop reasoning. The experimental framework is well-structured; however, the scientific validity is partially constrained by exclusive reliance on an automated LLM judge without human calibration, missing exact model identifiers, and absence of statistical significance testing.

### Originality — 3/5

**Evidence:**  
Section 2 and Section 3.2 acknowledge the foundation in LightRAG [3] and HippoRAG [4], adapting BFS ego-walk with linear PPR accumulation for cross-course academic QA.

**Explanation:**  
The novelty is incremental to moderate. The work successfully combines existing graph propagation principles (BFS ego-walk and Personalized PageRank from HippoRAG) with the LightRAG framework and introduces an automated structural 2-hop benchmark creation technique, but does not introduce fundamentally new theoretical algorithms.

### Quality of writing — 4/5

**Evidence:**  
The manuscript is logically structured across Sections 1 to 5, featuring clear architectural and flow diagrams (Figures 1-4) and informative result tables (Tables 1-3).

**Explanation:**  
The paper is well-written, with concise technical descriptions, consistent terminology, and clear visual illustrations explaining the BFS propagation and PPR intuition. Minor improvements could include formal algorithmic pseudocode.

### Topical suitability — 5/5

**Evidence:**  
Section 1 and Section 3 situate the work in LLM-based Question Answering, Knowledge Graphs, and Retrieval-Augmented Generation.

**Explanation:**  
The topic is highly relevant for computer science, artificial intelligence, NLP, and information retrieval venues specializing in RAG architectures and applied knowledge graphs.

### Completeness of References — 3/5

**Evidence:**  
Section References lists 7 citations covering foundational RAG [1], GraphRAG [2], LightRAG [3], HippoRAG [4], PageRank [5], BM25 [6], and BGE-M3 [7].

**Explanation:**  
The cited references cover the immediate core literature directly used in the implementation. However, 7 citations is a relatively small set; related works in multi-hop QA benchmarks, graph neural retrieval, and recent RAG evaluation frameworks are omitted.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
While solid for a conference contribution, the manuscript requires human expert annotation/validation of the generated benchmark, ablation over hyperparameter sensitivity (alpha, theta, lambda), multi-university dataset evaluation, and statistical significance testing prior to journal publication.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
Section 4.2 and Section 5 discuss the polarization of graph retrieval and propose adaptive query-type routing as a practical system direction.

**Explanation:**  
The empirical findings regarding performance trade-offs (graph mode excelling at 2-hop bridging but having higher tail latency) provide valuable engineering insights for future hybrid RAG architectures and adaptive query routers in educational and domain-specific knowledge bases.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
Section 3.1 describes concrete tools (Docling, PostgreSQL/pgvector, NetworkX/GraphML, bge-m3) and structural identification (MD5 chunk hashes) for reproducible storage and retrieval.

**Explanation:**  
The system design uses standard open-source tools and modular storage architecture with an offline ingestion / online query separation. The technical implementation is highly viable for real-world academic institutions.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents the AI reviewer's high confidence and domain familiarity in Knowledge Graphs, Information Retrieval, and Retrieval-Augmented Generation systems.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The paper provides a clear and practically verified extension to LightRAG by integrating BFS flow propagation with Personalized PageRank for bridging reasoning across academic materials. The benchmark generation strategy for 2-hop questions and the candid reporting of latency-accuracy trade-offs make it a solid, scientifically sound conference paper despite minor limitations in LLM judge calibration and hyperparameter exploration.

---

## Remarks to the Authors

### Brief Summary

The paper presents the design, implementation, and evaluation of a graph-based question answering system built on LightRAG for university course materials. The authors propose a custom retrieval mode ('graph ego-walk') combining BFS flow propagation and Personalized PageRank (PPR) score accumulation. Evaluating across 576 questions in 5 categories, the results show that graph-based retrieval achieves the highest rank-1 wins and significantly outperforms lexical and vector baselines on 2-hop cross-course bridging reasoning questions, while exhibiting a trade-off in tail latency.

### Strong Aspects

1. Well-motivated formulation combining BFS flow propagation with additive Personalized PageRank score accumulation to capture multi-path intermediate bridge entities [Section 3.2].
2. Novel automated generation of 2-hop bridging benchmark questions directly from disconnected graph entity pairs connected via intermediate nodes [Section 4.1].
3. Thorough and transparent analysis of behavioral trade-offs, documenting both the polarization of graph mode and the increased tail latency (p95 = 88.4s) [Section 4.2].
4. Clean system modularity with unified MD5 chunk identification linking text chunks, vectors, and graph source IDs [Section 3.1].

### Recommended Changes

1. Specify exact model versions, quantization levels, and execution environments for the cloud extraction LLM and local generation LLM referenced in Section 3.1.
2. Validate the LLM-as-a-judge pairwise comparison on a representative subset using human annotators to quantify agreement rate and position bias [Section 4.1].
3. Provide an ablation study or sensitivity analysis over key propagation hyperparameters (damping factor alpha, pruning threshold theta, edge weight cap N, score balance lambda) [Section 3.2].
4. Add statistical significance testing (e.g., Wilcoxon signed-rank test or bootstrap confidence intervals) for the mean rank and win-rate comparisons in Tables 1 and 2.
5. Expand the related work section with recent literature on multi-hop graph RAG and path-based graph retrieval [Section 2].

---

## Remarks for TPC Member

The paper addresses multi-hop question answering over academic course materials using an extended LightRAG architecture with BFS ego-walk and Personalized PageRank. The strongest contribution is the structural formulation for 2-hop bridging reasoning and the automatic benchmark generation technique from disconnected graph paths. The main limitations are the reliance on an automated LLM judge without human ground-truth calibration and the omission of specific LLM model identifiers and statistical significance tests. These weaknesses are non-fatal and typical of applied system papers. I recommend Accept. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 3/5

**Bằng chứng:**  
Mục 3.2 mô tả chi tiết công thức lan truyền luồng BFS (PT 1) và tinh chỉnh PPR (PT 2) với cơ chế cộng dồn điểm cho nhiều nút mầm. Mục 4.1 mô tả đánh giá 576 câu hỏi qua 5 phân loại. Tuy nhiên, Mục 3.1 và 4.1 không nêu rõ danh tính mô hình LLM dùng cho trích xuất và sinh câu trả lời, và Mục 4.2 thiếu kiểm định ý nghĩa thống kê cho các cải thiện thứ hạng.

**Giải thích:**  
Thiết kế phương pháp lan truyền BFS kết hợp tinh chỉnh PPR là hợp lý về mặt kỹ thuật và giải quyết trực tiếp bài toán suy luận đa chặng. Khung thử nghiệm được tổ chức tốt; tuy nhiên, tính giá trị khoa học bị giới hạn một phần do phụ thuộc hoàn toàn vào mô hình ngôn ngữ làm giám khảo mà không có đối chuẩn chuyên gia, thiếu tên mô hình cụ thể và thiếu kiểm định ý nghĩa thống kê.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
Mục 2 và Mục 3.2 ghi nhận nền tảng kế thừa từ LightRAG [3] và HippoRAG [4], cải biên cơ chế BFS ego-walk kết hợp tích lũy tuyến tính PPR cho bài toán hỏi đáp dữ liệu học thuật liên môn.

**Giải thích:**  
Tính mới ở mức độ gia tăng hợp lý. Nhóm tác giả kết hợp thành công các nguyên lý lan truyền đồ thị đã có (BFS ego-walk và Personalized PageRank từ HippoRAG) vào khung LightRAG và đề xuất kỹ thuật tạo benchmark 2-hop tự động từ cấu trúc đồ thị, dù chưa tạo ra thuật toán lý thuyết hoàn toàn mới.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
Bản thảo có cấu trúc mạch lạc từ Mục 1 đến Mục 5, có các sơ đồ kiến trúc và luồng lan truyền rõ ràng (Hình 1-4) cùng các bảng kết quả chi tiết (Bảng 1-3).

**Giải thích:**  
Bài báo được viết tốt, mô tả kỹ thuật súc tích, thuật ngữ nhất quán và có hình ảnh trực quan giải thích rõ cơ chế lan truyền BFS và PPR. Có thể bổ sung thêm mã giả thuật toán để tăng tính hoàn thiện.

### Mức độ phù hợp chủ đề — 5/5

**Bằng chứng:**  
Mục 1 và Mục 3 định vị nghiên cứu trong các lĩnh vực Hệ thống Hỏi đáp dựa trên LLM, Đồ thị Tri thức và Kỹ thuật Sinh tăng cường Truy xuất (RAG).

**Giải thích:**  
Chủ đề hoàn toàn phù hợp với các hội thảo/tạp chí chuyên ngành Khoa học Máy tính, Trí tuệ Nhân tạo, Xử lý Ngôn ngữ Tự nhiên và Truy xuất Thông tin tập trung vào kiến trúc RAG và đồ thị tri thức ứng dụng.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
Mục Tài liệu tham khảo liệt kê 7 trích dẫn bao gồm RAG nền tảng [1], GraphRAG [2], LightRAG [3], HippoRAG [4], PageRank [5], BM25 [6] và BGE-M3 [7].

**Giải thích:**  
Các tài liệu trích dẫn đã bao quát đúng các công trình trực tiếp liên quan đến hệ thống. Tuy nhiên số lượng 7 tài liệu tham khảo là tương đối ít; bài báo còn thiếu các trích dẫn mở rộng về benchmark hỏi đáp đa chặng, truy xuất đồ thị nơ-ron và các khung đánh giá RAG gần đây.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Mặc dù đạt chất lượng tốt cho một bài báo hội thảo, công trình cần bổ sung đánh giá đối chuẩn bởi chuyên gia con người trên tập benchmark, phân tích độ nhạy siêu tham số (alpha, theta, lambda), kiểm thử trên dữ liệu của nhiều trường đại học khác nhau và kiểm định ý nghĩa thống kê trước khi công bố trên tạp chí.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Mục 4.2 và Mục 5 thảo luận về tính phân cực của chế độ truy xuất đồ thị và đề xuất định tuyến truy vấn theo loại câu hỏi làm hướng phát triển thực tế.

**Giải thích:**  
Những phát hiện thực nghiệm về sự đánh đổi hiệu năng (chế độ đồ thị vượt trội ở câu hỏi bắc cầu 2-hop nhưng có độ trễ đuôi cao) mang lại giá trị thực tiễn tốt cho việc xây dựng các kiến trúc RAG lai và bộ định tuyến truy vấn thích ứng trên cơ sở tri thức chuyên ngành.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
Mục 3.1 mô tả chi tiết các công cụ thực thi (Docling, PostgreSQL/pgvector, NetworkX/GraphML, bge-m3) và định danh cấu trúc (mã băm MD5 cho chunk) để lưu trữ và truy xuất đồng bộ.

**Giải thích:**  
Thiết kế hệ thống sử dụng các công cụ mã nguồn mở phổ biến và kiến trúc lưu trữ dạng module tách biệt nạp ngoại tuyến và truy vấn trực tuyến. Khả năng triển khai thực tế tại các trường đại học là rất cao.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm số này thể hiện mức độ tự tin và sự am hiểu chuyên sâu của AI reviewer đối với các hệ thống Đồ thị Tri thức, Truy xuất Thông tin và RAG.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Bài báo trình bày một cải tiến rõ ràng và đã được kiểm chứng thực nghiệm trên khung LightRAG bằng cách kết hợp lan truyền BFS với Personalized PageRank cho suy luận bắc cầu trên dữ liệu học thuật. Phương pháp sinh benchmark 2-hop tự động và sự thẳng thắn trong việc phân tích đánh đổi giữa chất lượng và độ trễ tạo nên một bài báo hội thảo hoàn chỉnh và có giá trị khoa học thực tiễn.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo trình bày thiết kế, triển khai và đánh giá hệ thống hỏi đáp dựa trên đồ thị tri thức xây dựng trên nền LightRAG cho dữ liệu giáo trình đại học. Các tác giả đề xuất chế độ truy xuất 'graph ego-walk' kết hợp lan truyền luồng BFS và tích lũy điểm Personalized PageRank (PPR). Đánh giá trên 576 câu hỏi thuộc 5 nhóm cho thấy chế độ đồ thị đạt số lần thắng hạng 1 cao nhất và vượt trội so với các baseline từ khóa và vector trên các câu hỏi bắc cầu 2-hop liên môn, đi kèm với sự đánh đổi về độ trễ đuôi.

### Điểm mạnh

1. Mô hình hóa phương pháp hợp lý kết hợp lan truyền BFS với tích lũy cộng dồn điểm Personalized PageRank nhằm nhận diện các thực thể bắc cầu đa đường [Mục 3.2].
2. Phương pháp tạo tập dữ liệu benchmark 2-hop tự động trực tiếp từ các cặp thực thể không cùng tài liệu nhưng nối nhau qua nút trung gian rất sáng tạo và thực tế [Mục 4.1].
3. Phân tích thực nghiệm đa chiều và minh bạch, chỉ ra rõ cả tính phân cực hiệu năng của chế độ đồ thị lẫn độ trễ đuôi tăng cao (p95 = 88.4s) [Mục 4.2].
4. Kiến trúc hệ thống dạng module nhất quán với mã định danh băm MD5 đồng bộ giữa văn bản gốc, vector nhúng và đồ thị tri thức [Mục 3.1].

### Các nội dung cần chỉnh sửa

1. Bổ sung cụ thể tên phiên bản mô hình LLM, mức lượng tử hóa và môi trường phần cứng cho LLM trích xuất trên cloud và LLM sinh câu trả lời cục bộ ở Mục 3.1.
2. Thực hiện đối chuẩn kiểm tra chéo trên một tập mẫu đại diện bằng chuyên gia/con người để đo lường độ tin cậy và kiểm soát thiên lệch vị trí của LLM giám khảo [Mục 4.1].
3. Bổ sung thử nghiệm phân tích độ nhạy cho các siêu tham số lan truyền chính (hệ số tắt alpha, ngưỡng cắt tỉa theta, giới hạn bậc N, trọng số kết hợp lambda) [Mục 3.2].
4. Bổ sung kiểm định ý nghĩa thống kê (như Wilcoxon signed-rank hoặc bootstrap CI) cho các so sánh thứ hạng trung bình và số lần thắng ở Bảng 1 và 2.
5. Mở rộng phần tổng quan tài liệu với các công trình gần đây về RAG trên đồ thị đa chặng và truy xuất dựa trên đường đi [Mục 2].

---

## Nhận xét dành cho TPC Member

Bài báo giải quyết bài toán hỏi đáp suy luận đa chặng trên dữ liệu giáo trình đại học bằng việc mở rộng khung LightRAG với BFS ego-walk và Personalized PageRank. Đóng góp nổi bật là mô hình hóa cấu trúc đồ thị cho suy luận bắc cầu 2-hop và kỹ thuật sinh tập kiểm thử tự động. Hạn chế chính là việc đánh giá phụ thuộc hoàn toàn vào LLM giám khảo mà chưa có đối chuẩn con người, cùng việc thiếu tên cụ thể của các mô hình LLM và kiểm định thống kê. Các hạn chế này có thể khắc phục được và không làm mất đi giá trị ứng dụng của hệ thống. Tôi khuyến nghị Accept. Độ tự tin của reviewer: 4/5.
