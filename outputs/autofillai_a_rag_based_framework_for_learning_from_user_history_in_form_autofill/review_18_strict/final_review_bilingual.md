# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 2/5

**Evidence:**  
[Section 4, Page 6-7], [Section 4.2-4.3, Page 8-11], and [Section 5, Page 11]. The manuscript promises evaluation across six aspects (parsing, end-to-end autofill, suggestion quality, robustness under incomplete memory, feedback learning, and writing assistance), but Section 4 only presents subsections and tables for End-to-End Autofill (4.2) and Suggestion Quality (4.3). No experimental tables, setups, or data are provided for parsing, robustness, feedback learning, or writing assistance, despite claiming specific F1-scores and improvements in the Abstract and Conclusion. Additionally, Section 5 claims the autofill module achieved 'perfect accuracy under complete-memory conditions', which contradicts Table 2 reporting 91.79% accuracy.

**Explanation:**  
The study exhibits major scientific rigor and validity issues. Promising six evaluation axes but omitting four from the experimental body leaves key claims unsubstantiated by empirical evidence. Internal factual contradictions (claiming perfect accuracy vs 91.79%) and the omission of fundamental model specifications (e.g., identity of the LLM, embedding models, vector index algorithms) severely undermine the credibility of the scientific evaluation.

### Originality — 2/5

**Evidence:**  
[Section 3, Page 4-6, Figure 1]. The architecture integrates existing open-source paradigms: heuristic document format parsers, standard dense semantic retrieval (RAG via Sentence-BERT / embeddings), SQL-based profile storage, and LLM candidate filtering with fallback rules.

**Explanation:**  
The originality is limited and incremental. The system combines established engineering components (document parsing + embedding retrieval + LLM reranking) to solve an applied workflow problem. While addressing multi-format offline files is practically useful, the paper does not introduce novel machine learning architectures, loss formulations, or theoretical contributions.

### Quality of writing — 3/5

**Evidence:**  
[Section 4, Page 6-11], [Section 5, Page 11]. The prose is grammatical and fluent, and the system design is clearly motivated. However, there is a structural gap between Section 4.3 and Section 5 where promised subsections (4.4 Robustness, 4.5 Feedback Learning, 4.6 Writing Assistance, and parsing breakdown) are missing, and text-to-table discrepancies exist (e.g., 'perfect accuracy' claim in Section 5 vs Table 2).

**Explanation:**  
While the high-level readability and language quality are good, the structural inconsistency of referencing experiments in the introduction/abstract/conclusion that do not appear in the experimental section impairs the overall quality and completeness of presentation.

### Topical suitability — 4/5

**Evidence:**  
[Section 1, Page 1-2] and [Section 3, Page 4-6]. The manuscript addresses applied artificial intelligence, document information extraction, retrieval-augmented generation, and human-in-the-loop assistance.

**Explanation:**  
Venue scope was not explicitly provided. Topical suitability is estimated from the apparent research domain. The work is well-aligned with conferences focusing on applied AI, document intelligence, intelligent user interfaces, and information systems.

### Completeness of References — 3/5

**Evidence:**  
[Section 2, Page 2-4] and [References, Page 11-13]. The paper includes 23 references covering foundational IR (Manning et al., DPR, ColBERT), visual document understanding (LayoutLM series, DocFormer, FUNSD, XFUND), and RAG frameworks (Lewis et al., Sentence-BERT).

**Explanation:**  
The references cover standard document AI and RAG literature appropriately. However, citations specific to Vietnamese document processing, field ontology alignment, and contemporary LLM agent architectures for form filling are underrepresented.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The manuscript is not ready for journal publication due to incomplete experimental sections (missing four of the six announced experimental studies), lack of statistical significance analysis, absence of exact LLM/embedding model specifications, and internal inconsistencies between textual claims and numerical tables.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
[Section 3, Page 4-6] and [Section 5, Page 11]. The concept of bridging offline office document parsers with a personalized RAG index and feedback memory has clear enterprise automation potential.

**Explanation:**  
The practical and commercial potential is reasonable for administrative and enterprise workflows. However, the scientific innovation potential is moderate because the underlying methodology is composed of standard retrieval and LLM prompting pipelines.

### Implementation viability of the proposed concept — 3/5

**Evidence:**  
[Section 4.1, Table 1, Page 7]. Deployed on commodity laptop hardware (AMD Ryzen 5 5500U CPU, 8GB RAM, integrated GPU) using FastAPI and MySQL.

**Explanation:**  
The system architecture is engineered for accessible hardware, making practical deployment straightforward. However, the lack of transparency regarding which LLM or embedding model runs locally (or via external API) on this 8GB RAM CPU setup creates ambiguity regarding real-world computational viability and throughput.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence rather than fabricated human professional experience.

### Overall recommendation — Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
While the framework addresses a relevant engineering problem and the proposed pipeline is conceptually sound, the manuscript suffers from major experimental deficiencies. Four of the six promised experimental evaluations (parsing breakdown, robustness under incomplete memory, feedback learning, and writing assistance) are entirely missing from Section 4, despite being cited with quantitative claims in the Abstract and Conclusion. Furthermore, claiming 'perfect accuracy' in the conclusion directly contradicts Table 2 (91.79%), and critical implementation parameters (specific LLM, embedding models, vector dimensions) are omitted. These issues prevent thorough scientific verification.

---

## Remarks to the Authors

### Brief Summary

The paper presents AutoFillAI, a framework designed to automate form completion across heterogeneous document formats (DOCX, PDF, XLSX, CSV, TXT). It integrates document parsing, ontology-based schema normalization, semantic retrieval (RAG) over user history, candidate ranking, and feedback-driven memory updates. Experiments conducted on synthetic Vietnamese administrative forms (AdminVN) evaluate end-to-end autofill accuracy and suggestion ranking.

### Strong Aspects

1. Addresses a practical challenge in document workflow automation by extending autofill capabilities beyond browser HTML forms to common office formats (DOCX, PDF, XLSX).
2. Proposes a well-structured end-to-end pipeline integrating schema normalization, memory retrieval, LLM-based selection, and human-in-the-loop feedback mechanisms.
3. Creates the AdminVN benchmark comprising 300 multi-format forms and 3,090 annotated fields across diverse real-world administrative domains.

### Recommended Changes

1. Complete the missing experimental subsections in Section 4. The manuscript explicitly lists form parsing breakdown, robustness under incomplete memory, feedback learning, and writing assistance in the introduction to Section 4 and claims quantitative achievements in the Abstract and Conclusion, but completely omits their experimental setups, data, and tables in the body.
2. Reconcile internal factual contradictions. Section 5 states that 'The autofill module maintained perfect accuracy under complete-memory conditions', whereas Table 2 reports an accuracy of 91.79% with a 1.03% wrong-fill rate.
3. Specify core model architectures and hyperparameters. Provide the exact names, configurations, embedding dimensions, and runtime parameters for the LLM and embedding models used (e.g., Sentence-BERT variant, local vs API-based LLM, prompt templates, vector similarity metrics).
4. Clarify latency measurement and hardware execution. Table 2 reports latencies between 21.84 ms and 41.86 ms per form on a commodity laptop CPU (AMD Ryzen 5 5500U) with 8GB RAM without GPU. Explain how LLM generation and embedding inference achieve this latency, or clarify if network API calls or mock endpoints were utilized.
5. Incorporate statistical validity reporting. Report variance, standard deviations, or confidence intervals across multiple seeds or profile folds instead of single aggregated point estimates.

---

## Remarks for TPC Member

The paper addresses an interesting and practical engineering problem: extending intelligent autofill to desktop document formats using RAG and LLMs. The strongest aspect is the practical pipeline design and the construction of the AdminVN synthetic dataset. However, the manuscript has a fatal structural and scientific flaw: Section 4 omits four promised evaluation sections (parsing evaluation, memory robustness, feedback learning, and writing assistance), yet the Abstract and Conclusion cite specific F1 and performance figures for these missing experiments. Furthermore, the conclusion incorrectly claims 'perfect accuracy' despite Table 2 showing 91.79%, and no specific LLM or embedding model details are documented. These omissions make the manuscript premature in its current form. Recommendation: Reject. Reviewer domain confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 2/5

**Bằng chứng:**  
[Mục 4, Trang 6-7], [Mục 4.2-4.3, Trang 8-11], và [Mục 5, Trang 11]. Bản thảo cam kết đánh giá 6 khía cạnh (trích xuất cấu trúc biểu mẫu, tự động điền end-to-end, chất lượng gợi ý, độ bền vững khi thiếu bộ nhớ, học tăng cường qua phản hồi, và hỗ trợ viết), nhưng Mục 4 chỉ trình bày kết quả cho Tự động điền End-to-End (4.2) và Đánh giá gợi ý (4.3). Hoàn toàn thiếu bảng biểu, thiết lập thực nghiệm hoặc dữ liệu cho phần trích xuất cấu trúc biểu mẫu, độ bền vững, học phản hồi và hỗ trợ viết, dù Tóm tắt và Kết luận vẫn khẳng định F1-score và các cải thiện cụ thể. Hơn nữa, Mục 5 tuyên bố mô-đun đạt 'độ chính xác hoàn hảo (perfect accuracy)', mâu thuẫn trực tiếp với Bảng 2 ghi nhận 91.79%.

**Giải thích:**  
Nghiên cứu tồn tại những thiếu sót nghiêm trọng về tính chặt chẽ và tính hợp lệ khoa học. Việc cam kết 6 khía cạnh đánh giá nhưng bỏ sót 4 khía cạnh trong nội dung thực nghiệm khiến các kết luận chính không có bằng chứng thực nghiệm kiểm chứng. Các mâu thuẫn nội tại giữa văn bản và bảng số liệu (tuyên bố độ chính xác hoàn hảo đối chiếu với số liệu 91.79% ở Bảng 2) cùng việc không công bố thông số mô hình cốt lõi (danh tính LLM, mô hình embedding) làm suy giảm đáng kể độ tin cậy của bài báo.

### Tính nguyên bản / tính mới — 2/5

**Bằng chứng:**  
[Mục 3, Trang 4-6, Hình 1]. Kiến trúc hệ thống là sự kết hợp của các kỹ thuật có sẵn: bộ phân tích định dạng tài liệu, truy xuất ngữ nghĩa dense tiêu chuẩn (RAG qua Sentence-BERT / embeddings), lưu trữ hồ sơ bằng SQL và lọc kết quả qua LLM kết hợp luật dự phòng.

**Giải thích:**  
Tính nguyên bản ở mức hạn chế và mang tính kế thừa. Hệ thống kết hợp các thành phần kỹ thuật đã định hình (trích xuất tài liệu + truy xuất embedding + LLM xếp hạng lại) để giải quyết bài toán quy trình ứng dụng. Dù việc xử lý đa định dạng tài liệu có giá trị thực tiễn, bài báo không đề xuất kiến trúc học máy, hàm mất mát hay đóng góp lý thuyết mới.

### Chất lượng trình bày — 3/5

**Bằng chứng:**  
[Mục 4, Trang 6-11], [Mục 5, Trang 11]. Lối hành văn mạch lạc, ngữ pháp chuẩn xác và thiết kế hệ thống có động lực rõ ràng. Tuy nhiên, bài viết tồn tại lỗ hổng cấu trúc lớn giữa Mục 4.3 và Mục 5 khi các mục thực nghiệm đã giới thiệu (Độ bền vững, Học từ phản hồi, Hỗ trợ viết, chi tiết parsing) bị khuyết hoàn toàn, cùng sự mâu thuẫn số liệu giữa Kết luận và Bảng 2.

**Giải thích:**  
Mặc dù chất lượng diễn đạt và tiếng Anh tốt, sự bất nhất về mặt cấu trúc khi đề cập đến các thực nghiệm ở phần mở đầu/kết luận nhưng không trình bày trong mục thực nghiệm đã ảnh hưởng tiêu cực đến tính hoàn thiện của bài báo.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
[Mục 1, Trang 1-2] và [Mục 3, Trang 4-6]. Bản thảo tập trung vào ứng dụng trí tuệ nhân tạo, trích xuất thông tin biểu mẫu tài liệu, RAG và hỗ trợ tương tác người - máy.

**Giải thích:**  
Phạm vi hội nghị không được cung cấp cụ thể. Mức độ phù hợp chủ đề được ước lượng dựa trên lĩnh vực nghiên cứu rõ ràng của bản thảo. Bài báo hoàn toàn phù hợp với các hội nghị về AI ứng dụng, xử lý tài liệu thông minh và hệ thống thông tin.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
[Mục 2, Trang 2-4] và [Tài liệu tham khảo, Trang 11-13]. Bài báo có 23 tài liệu tham khảo bao gồm IR nền tảng (Manning, DPR, ColBERT), hiểu tài liệu thị giác (LayoutLM, DocFormer, FUNSD, XFUND) và RAG (Lewis, Sentence-BERT).

**Giải thích:**  
Danh mục tài liệu tham khảo bao quát tương đối tốt các nghiên cứu về AI tài liệu và RAG. Tuy nhiên, còn thiếu các tài liệu chuyên sâu về xử lý tài liệu tiếng Việt, chuẩn hóa ontology biểu mẫu và các kiến trúc LLM agent điền biểu mẫu gần đây.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bản thảo chưa đủ độ hoàn thiện cho xuất bản tạp chí do thiếu hụt các phần thực nghiệm cốt lõi (khuyết 4 trong số 6 thực nghiệm đã công bố), thiếu kiểm định thống kê, không công bố cấu hình chi tiết mô hình LLM/embedding và có mâu thuẫn số liệu nội tại.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
[Mục 3, Trang 4-6] và [Mục 5, Trang 11]. Ý tưởng kết nối các bộ phân tích tài liệu văn phòng với chỉ mục RAG cá nhân hóa và bộ nhớ phản hồi có tiềm năng ứng dụng thực tế trong tự động hóa văn phòng.

**Giải thích:**  
Tiềm năng ứng dụng thực tế và thương mại trong tự động hóa hành chính là khả thi. Tuy nhiên, tiềm năng đổi mới khoa học ở mức trung bình do phương pháp luận dựa trên các pipeline truy xuất và prompt LLM tiêu chuẩn.

### Khả năng triển khai của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
[Mục 4.1, Bảng 1, Trang 7]. Hệ thống được triển khai trên phần cứng máy tính xách tay phổ thông (CPU AMD Ryzen 5 5500U, RAM 8GB, GPU tích hợp) với FastAPI và MySQL.

**Giải thích:**  
Kiến trúc hệ thống được thiết kế hướng tới phần cứng phổ thông, giúp việc triển khai khả thi. Dẫu vậy, việc thiếu minh bạch về mô hình LLM hay embedding cụ thể chạy cục bộ (hay qua API ngoài) trên cấu hình 8GB RAM CPU tạo ra sự mơ hồ về tính khả thi tính toán thực tế.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Mặc dù hệ thống hướng tới một bài toán ứng dụng thực tế và pipeline đề xuất hợp lý về mặt khái niệm, bản thảo gặp phải những khiếm khuyết thực nghiệm nghiêm trọng. 4 trong số 6 nội dung đánh giá thực nghiệm đã cam kết (chi tiết parsing, độ bền vững, học phản hồi, hỗ trợ viết) hoàn toàn không xuất hiện trong Mục 4, dù vẫn được trích dẫn số liệu định lượng ở Tóm tắt và Kết luận. Thêm vào đó, tuyên bố 'độ chính xác hoàn hảo' ở Kết luận mâu thuẫn trực tiếp với Bảng 2 (91.79%), và thiếu các thông số triển khai quan trọng (tên LLM, mô hình embedding). Các lỗi này khiến công trình chưa đạt tiêu chuẩn khoa học để chấp nhận.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo giới thiệu AutoFillAI, một khung làm việc tự động điền biểu mẫu đa định dạng (DOCX, PDF, XLSX, CSV, TXT). Hệ thống kết hợp phân tích tài liệu, chuẩn hóa lược đồ ontology, truy xuất ngữ nghĩa (RAG) trên lịch sử người dùng, xếp hạng gợi ý và cập nhật bộ nhớ dựa trên phản hồi. Thực nghiệm được thực hiện trên tập dữ liệu biểu mẫu hành chính tiếng Việt tổng hợp (AdminVN) nhằm đánh giá độ chính xác và chất lượng xếp hạng gợi ý.

### Điểm mạnh

1. Giải quyết bài toán thực tế trong tự động hóa văn phòng bằng cách mở rộng khả năng tự động điền từ biểu mẫu web HTML sang các định dạng văn phòng phổ biến (DOCX, PDF, XLSX).
2. Đề xuất một quy trình tích hợp hợp lý bao gồm chuẩn hóa lược đồ, truy xuất bộ nhớ, chọn lọc bằng LLM và cơ chế phản hồi từ người dùng.
3. Xây dựng tập dữ liệu thử nghiệm AdminVN gồm 300 biểu mẫu đa định dạng và 3.090 trường được gán nhãn trên nhiều lĩnh vực hành chính thực tế.

### Các nội dung cần chỉnh sửa

1. Bổ sung đầy đủ các phần thực nghiệm còn thiếu trong Mục 4. Bản thảo liệt kê chi tiết parsing, độ bền vững, học phản hồi và hỗ trợ viết ở đầu Mục 4 và đưa ra số liệu định lượng ở Tóm tắt/Kết luận, nhưng hoàn toàn bỏ trống phần trình bày thực nghiệm và bảng số liệu tương ứng.
2. Khắc phục mâu thuẫn số liệu nội bộ. Mục 5 khẳng định 'mô-đun duy trì độ chính xác hoàn hảo', trong khi Bảng 2 thể hiện độ chính xác là 91.79% và tỷ lệ điền sai là 1.03%.
3. Cung cấp thông số kỹ thuật chi tiết của các mô hình học máy. Nêu rõ tên, cấu hình, số chiều vector và tham số của mô hình LLM và embedding được sử dụng (biến thể Sentence-BERT, LLM chạy local hay gọi qua API, mẫu prompt, độ đo vector tương đồng).
4. Làm rõ phép đo độ trễ (latency) và môi trường thực thi. Bảng 2 báo cáo độ trễ 21.84 ms đến 41.86 ms/biểu mẫu trên CPU Ryzen 5 5500U, RAM 8GB không có GPU. Cần giải thích rõ làm thế nào quá trình suy luận LLM và embedding đạt được tốc độ này trên phần cứng đó.
5. Bổ sung phân tích ý nghĩa thống kê. Báo cáo độ lệch chuẩn, khoảng tin cậy hoặc kết quả chạy lặp nhiều lần thay vì chỉ đưa ra một giá trị trung bình duy nhất.

---

## Nhận xét dành cho TPC Member

Bài báo giải quyết một bài toán kỹ thuật thực tế: mở rộng tính năng tự động điền thông minh sang các định dạng tài liệu văn phòng bằng RAG và LLM. Điểm mạnh nhất là thiết kế quy trình ứng dụng và tập dữ liệu AdminVN. Tuy nhiên, bài báo có thiếu sót nghiêm trọng về cấu trúc và tính hợp lệ khoa học: Mục 4 bỏ khuyết 4 phần thực nghiệm đã hứa hẹn (đánh giá parsing, độ bền bộ nhớ, học phản hồi, hỗ trợ viết), dù Tóm tắt và Kết luận vẫn khẳng định các con số định lượng cho những thực nghiệm này. Thêm vào đó, kết luận khẳng định sai 'độ chính xác hoàn hảo' dù Bảng 2 ghi 91.79%, và hoàn toàn không cung cấp danh tính mô hình LLM/embedding. Bản thảo chưa hoàn thiện để công bố. Đề xuất: Reject. Độ tự tin của reviewer: 4/5.
