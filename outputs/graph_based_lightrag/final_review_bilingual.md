# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 2/5

**Evidence:**  
The study compares five retrieval modes on 576 questions and reports both rank-1 wins and mean ranks [Section 4; Tables 1–2; S4-C1–S4-C2]. However, the two-hop questions are generated from the same graph structure used by the proposed method, the LLM-judge protocol is underspecified, and no ablation or statistical uncertainty analysis is provided.

**Explanation:**  
The results are promising, but these evaluation-design gaps materially limit confidence that the observed advantage comes from the proposed components and generalizes beyond this benchmark.

### Originality — 3/5

**Evidence:**  
The graph ego-walk combines BFS flow accumulation with PPR refinement and integrates it into LightRAG [Sections 2–3; S2-C1, S3-C2]. Both graph propagation and PPR-based retrieval are established ideas acknowledged by the paper.

**Explanation:**  
The system integration and application setting are meaningful, but the manuscript does not yet demonstrate a clearly new algorithmic principle or isolate its difference from related graph-RAG approaches.

### Quality of writing — 4/5

**Evidence:**  
The paper has a coherent structure, understandable equations, useful architecture figures, and a candid limitations paragraph [Sections 3–5]. The abstract nevertheless uses “significantly” without a reported statistical test [Page 1; S1-C1].

**Explanation:**  
Presentation is generally clear and technically readable, with only limited overstatement and missing procedural detail.

### Topical suitability — 4/5

**Evidence:**  
The manuscript directly addresses RAG, knowledge graphs, information retrieval, and question answering.

**Explanation:**  
Venue scope was not explicitly provided. Suitability is therefore estimated from the apparent NLP/IR/AI research domain, for which the topic is clearly relevant.

### Completeness of References — 3/5

**Evidence:**  
The references cover foundational RAG, GraphRAG, LightRAG, HippoRAG, PPR, BM25, and the selected embedding model [References; S6-C1].

**Explanation:**  
The central foundations are present, but the related-work discussion is too compact to establish precisely which elements of ego-walk are new and how the evaluation compares with a broader set of graph-retrieval methods.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The work needs stronger benchmark validation, component ablations, reproducibility details, and judge reliability analysis before reaching journal-level maturity.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
Graph-aware retrieval is strongest on the constructed two-hop category, and the authors identify query-type routing as a practical extension [Sections 4.2–5; S4-C2–S5-C1].

**Explanation:**  
The concept has reasonable potential, particularly for structure-aware routing, but its broader benefit remains unverified.

### Implementation viability of the proposed concept — 3/5

**Evidence:**  
The system is implemented with NetworkX/GraphML, PostgreSQL/pgvector, and bge-m3, but graph retrieval reaches 41.6 s p50 and 88.4 s p95 latency [Section 3.1; Table 3; S3-C1, S4-C3].

**Explanation:**  
Implementation is demonstrably feasible, although high latency and missing deployment/model details constrain practical readiness.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence in RAG, knowledge graphs, retrieval evaluation, and empirical AI methodology rather than fabricated human professional experience.

### Overall recommendation — Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The method and descriptive results are promising, but the graph-derived two-hop benchmark, unvalidated LLM judge, missing ablations, and absent uncertainty analysis are major issues affecting the central evidence. These issues are substantial but fixable rather than fatal to the research direction.

---

## Remarks to the Authors

### Brief Summary

The paper presents a LightRAG-based question-answering system for university course material and introduces graph ego-walk, which combines BFS-style flow propagation with Personalized PageRank refinement. The evaluation covers 576 questions and compares BM25, naive vector retrieval, hybrid, mix, and graph modes. Graph retrieval obtains the most rank-1 wins overall and performs best on the automatically generated two-hop subset. The work is clearly motivated and the implementation appears substantial. However, the current evaluation does not yet provide sufficiently independent and reproducible evidence for the strongest performance and mechanism claims.

### Strong Aspects

1. The paper addresses a meaningful retrieval problem: cross-document and cross-course questions that local lexical or vector similarity may miss.
2. The method is explained as a sequence of seed selection, bounded propagation, PPR refinement, and context collection, making the intended behavior understandable.
3. Comparisons use the same generation model and disable reranking, which helps isolate retrieval mode at a high level [Section 4.1].
4. Reporting both rank-1 wins and mean rank reveals the graph mode’s polarized behavior rather than presenting only its best metric.
5. The limitations section acknowledges judge bias, restricted corpus scope, and the reranker-disabled setting.

### Recommended Changes

1. Validate the two-hop benchmark independently. Because these questions are generated from the same graph used by the proposed retriever, the benchmark may structurally favor graph traversal. Provide human checks of naturalness, answerability, required hops, and shortcut absence, and add a manually authored or external multi-hop set if possible.
2. Fully specify and validate the LLM judge. Report the model/version, prompt, answer-order randomization, tie policy, number of judging runs, and agreement with qualified human assessors. Add confidence intervals and a suitable paired analysis before using the word “significantly.”
3. Add component ablations. At minimum compare BFS-only, PPR-only, BFS+PPR, sum versus maximum aggregation, and shared versus graph-specific prompting. Without these controls, the reported results do not establish which proposed element causes the gain.
4. Report all retrieval and generation settings, including K, alpha, N, theta, lambda, PPR convergence, context budget, model versions, prompts, and tuning procedure. State whether the question set or test results influenced parameter selection.
5. Strengthen external validity through additional corpora or narrow the claims to the current eight-course, single-university setting. Release the benchmark, code, and document list or a reproducible substitute where licensing permits.

---

## Remarks for TPC Member

The paper proposes a graph ego-walk retrieval mode for LightRAG and evaluates it on university course material. Its strongest aspect is a clear engineering contribution accompanied by multiple retrieval baselines and informative rank/latency results. The primary concern is evaluation validity: the key two-hop set is generated from the graph structure exploited by the proposed method, while the LLM judge is not sufficiently specified or validated. The lack of component ablations further prevents attributing gains to BFS accumulation, PPR, or prompting. I consider these concerns major but fixable, not a fatal flaw in the research direction. Given the current evidence, I recommend Reject. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 2/5

**Bằng chứng:**  
Nghiên cứu so sánh năm chế độ truy hồi trên 576 câu hỏi và báo cáo cả số lần đứng hạng nhất lẫn thứ hạng trung bình [Mục 4; Bảng 1–2; S4-C1–S4-C2]. Tuy nhiên, tập câu hỏi hai bước được sinh từ chính cấu trúc đồ thị mà phương pháp đề xuất sử dụng; quy trình LLM judge chưa được mô tả đầy đủ; không có ablation hoặc phân tích độ bất định thống kê.

**Giải thích:**  
Kết quả có triển vọng nhưng các hạn chế thiết kế này làm giảm đáng kể độ tin cậy rằng ưu thế đến từ các thành phần đề xuất và có thể khái quát ngoài benchmark hiện tại.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
Graph ego-walk kết hợp tích lũy luồng BFS với tinh chỉnh PPR trong LightRAG [Mục 2–3; S2-C1, S3-C2]. Bài báo cũng thừa nhận propagation và PPR là các ý tưởng đã có.

**Giải thích:**  
Việc tích hợp hệ thống và bối cảnh ứng dụng có ý nghĩa, nhưng bài báo chưa chứng minh một nguyên lý thuật toán mới rõ ràng hoặc phân biệt đầy đủ với các hướng graph-RAG liên quan.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
Bài có cấu trúc mạch lạc, phương trình dễ theo dõi, hình kiến trúc hữu ích và phần hạn chế thẳng thắn [Mục 3–5]. Tuy vậy, abstract dùng từ “significantly” mà không có kiểm định thống kê [Trang 1; S1-C1].

**Giải thích:**  
Nhìn chung bài viết rõ ràng và dễ đọc về kỹ thuật, chỉ còn một số diễn đạt quá mạnh và thiếu chi tiết quy trình.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
Bài trực tiếp nghiên cứu RAG, knowledge graph, truy hồi thông tin và hỏi đáp.

**Giải thích:**  
Phạm vi venue chưa được cung cấp. Điểm phù hợp được ước lượng theo miền NLP/IR/AI thể hiện trong bài, nơi chủ đề này có độ liên quan rõ ràng.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
Tài liệu tham khảo bao phủ RAG, GraphRAG, LightRAG, HippoRAG, PPR, BM25 và mô hình embedding được dùng [Tài liệu tham khảo; S6-C1].

**Giải thích:**  
Các nền tảng chính đã có, nhưng phần related work còn ngắn nên chưa xác lập chính xác thành phần mới của ego-walk và vị trí so với các phương pháp graph retrieval rộng hơn.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Công trình cần benchmark độc lập hơn, ablation theo thành phần, thông tin tái lập đầy đủ và đánh giá độ tin cậy của judge trước khi đạt độ chín của bài tạp chí.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Truy hồi dựa trên đồ thị mạnh nhất trên tập hai bước được xây dựng và tác giả đề xuất định tuyến theo loại câu hỏi [Mục 4.2–5; S4-C2–S5-C1].

**Giải thích:**  
Ý tưởng có tiềm năng hợp lý cho truy hồi và định tuyến có xét cấu trúc, nhưng lợi ích rộng hơn chưa được kiểm chứng.

### Khả năng triển khai của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Hệ thống đã được triển khai với NetworkX/GraphML, PostgreSQL/pgvector và bge-m3, nhưng graph retrieval có độ trễ p50 41,6 giây và p95 88,4 giây [Mục 3.1; Bảng 3; S3-C1, S4-C3].

**Giải thích:**  
Tính khả thi đã được minh họa, nhưng độ trễ cao và thiếu thông tin mô hình/triển khai làm giảm mức độ sẵn sàng thực tế.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer về RAG, knowledge graph, đánh giá truy hồi và phương pháp thực nghiệm AI, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Phương pháp và kết quả mô tả có triển vọng, nhưng benchmark hai bước sinh từ đồ thị, LLM judge chưa được kiểm chứng, thiếu ablation và thiếu phân tích độ bất định là các vấn đề lớn ảnh hưởng trực tiếp đến bằng chứng trung tâm. Đây là các vấn đề nghiêm trọng nhưng có thể khắc phục, không phủ định toàn bộ hướng nghiên cứu.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo trình bày hệ thống hỏi đáp dựa trên LightRAG cho tài liệu đại học và đề xuất graph ego-walk, kết hợp lan truyền luồng kiểu BFS với tinh chỉnh Personalized PageRank. Thực nghiệm gồm 576 câu hỏi, so sánh BM25, naive vector retrieval, hybrid, mix và graph. Graph có số lần hạng nhất cao nhất và mạnh nhất trên tập hai bước sinh tự động. Động lực nghiên cứu rõ ràng và khối lượng triển khai đáng kể. Tuy nhiên, đánh giá hiện tại chưa cung cấp bằng chứng đủ độc lập và đủ khả năng tái lập cho các tuyên bố mạnh nhất về hiệu năng và cơ chế.

### Điểm mạnh

1. Bài giải quyết bài toán có ý nghĩa: câu hỏi liên tài liệu và liên môn mà lexical/vector similarity cục bộ có thể bỏ sót.
2. Phương pháp được mô tả theo chuỗi seed selection, propagation có giới hạn, PPR refinement và context collection nên dễ hiểu về mặt ý tưởng.
3. Các chế độ dùng cùng mô hình sinh và tắt reranker, giúp kiểm soát biến retrieval ở mức tổng quát [Mục 4.1].
4. Việc báo cáo đồng thời rank-1 wins và mean rank cho thấy cả tính phân cực của graph mode thay vì chỉ chọn metric có lợi.
5. Phần hạn chế thừa nhận bias của judge, phạm vi corpus hẹp và thiết lập không reranker.

### Các nội dung cần chỉnh sửa

1. Cần kiểm chứng độc lập benchmark hai bước. Vì câu hỏi được sinh từ chính đồ thị mà retriever sử dụng, benchmark có thể ưu tiên graph traversal. Hãy đánh giá thủ công tính tự nhiên, khả năng trả lời, số bước cần thiết và shortcut; nếu có thể, bổ sung tập multi-hop do con người viết hoặc benchmark ngoài.
2. Mô tả và kiểm chứng đầy đủ LLM judge: model/version, prompt, random hóa thứ tự câu trả lời, xử lý hòa, số lần chấm và mức đồng thuận với chuyên gia. Cần confidence interval và phân tích paired phù hợp trước khi dùng “significantly”.
3. Bổ sung ablation gồm BFS-only, PPR-only, BFS+PPR, sum so với max aggregation, và prompt chung so với prompt riêng cho graph. Nếu thiếu, chưa thể quy kết mức tăng cho thành phần nào.
4. Báo cáo K, alpha, N, theta, lambda, điều kiện hội tụ PPR, context budget, phiên bản mô hình, prompt và quy trình tuning. Làm rõ liệu tập câu hỏi hoặc kết quả test có ảnh hưởng đến chọn tham số hay không.
5. Tăng external validity bằng corpus bổ sung hoặc thu hẹp tuyên bố vào tám môn của một trường. Nên công bố benchmark, mã nguồn và danh sách tài liệu hoặc bản thay thế có thể tái lập khi giấy phép cho phép.

---

## Nhận xét dành cho TPC Member

Bài đề xuất graph ego-walk cho LightRAG và đánh giá trên tài liệu môn học đại học. Điểm mạnh nhất là đóng góp triển khai rõ ràng, có nhiều baseline retrieval và kết quả về thứ hạng/độ trễ khá giàu thông tin. Quan ngại chính nằm ở tính hợp lệ của đánh giá: tập hai bước quan trọng được sinh từ cấu trúc đồ thị mà phương pháp khai thác, còn LLM judge chưa được mô tả và kiểm chứng đầy đủ. Thiếu ablation cũng khiến chưa thể quy kết mức tăng cho tích lũy BFS, PPR hay prompt. Tôi xem đây là vấn đề lớn nhưng có thể sửa, không phải lỗi chí tử của hướng nghiên cứu. Với bằng chứng hiện tại, tôi khuyến nghị Reject. Độ tự tin reviewer: 4/5.
