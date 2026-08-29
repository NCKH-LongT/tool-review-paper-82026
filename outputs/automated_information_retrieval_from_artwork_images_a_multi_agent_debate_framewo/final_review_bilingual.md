# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 2/5

**Evidence:**  
[Section 4, Page 10-11] The evaluation metric is defined as standard classification accuracy (TP+TN)/(TP+TN+FP+FN) scaled to a 5-point scale, but the paper never defines how TP/TN/FP/FN apply to multi-attribute generative text extraction. Furthermore, there is an unaddressed discrepancy where Section 4 text reports Scenario A accuracy as 4.65 while Table 2 and Abstract report 4.83. No variance, confidence intervals, or dataset training specifications are provided.

**Explanation:**  
While the conceptual design of combining visual retrieval with agent debate is intriguing, the experimental rigor is severely deficient. The evaluation rubric for accuracy is mathematically ambiguous for structured text generation tasks, the test set is small (100 samples) without repeated trials, and basic training details for the fine-tuned ResNet50 database are omitted.

### Originality — 2/5

**Evidence:**  
[Section 3, Pages 5-9] The pipeline connects established off-the-shelf components: ResNet50, Google Search by Image, DINOv2, and proprietary LLM APIs (GPT-4o mini, Gemini Flash) following existing multi-agent debate paradigms (Park et al., 2023; Shinn et al., 2023).

**Explanation:**  
The originality is incremental. The contribution lies primarily in engineering a workflow that applies standard multi-agent debate and search-augmented prompting to the specific application domain of artwork recognition, rather than developing novel machine learning algorithms or debate protocols.

### Quality of writing — 3/5

**Evidence:**  
[Section 3, Pages 6-8; Section 4, Table 1-2, Pages 10-11] Textbook equations for SGD, convolution, and max pooling are unnecessarily included in Section 3. Table 1 labels single models as Scenarios G and H, whereas Table 2 lists them as F and G. Section 4 text reports Scenario A accuracy as 4.65 whereas Table 2 lists 4.83.

**Explanation:**  
The manuscript is generally readable and clearly structured, but contains notable typographical inconsistencies across tables and text, and dedicates substantial space to elementary deep learning equations rather than providing necessary implementation and prompt details.

### Topical suitability — 4/5

**Evidence:**  
[Section 1, Pages 1-3] The manuscript addresses multi-agent systems, multimodal information retrieval, and cultural heritage applications, fitting typical AI and multimedia systems venues.

**Explanation:**  
The research problem aligns well with applied artificial intelligence, computer vision, and cultural informatics domains.

### Completeness of References — 3/5

**Evidence:**  
[References, Pages 12-14] Cites 30 references covering foundational vision models (AlexNet, ResNet, DINOv2, CLIP) and LLM agent frameworks (Park et al., 2023; Shinn et al., 2023). However, modern multimodal retrieval-augmented generation (Multimodal RAG) literature and benchmark art VQA studies from 2023-2024 are underrepresented.

**Explanation:**  
The bibliography covers classical foundations and key agent concepts adequately, but misses competitive contemporary literature on visual RAG and multimodal hallucination mitigation.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The manuscript lacks the experimental breadth, statistical rigor, formal evaluation criteria, and architectural novelty necessary for journal publication.

### Innovation potential of the proposed concept — 2/5

**Evidence:**  
[Section 3, Pages 5-9; Section 4, Page 11] The pipeline relies on proprietary third-party APIs and standard web scrapers, resulting in high latency (>150s per query) and high external service dependency.

**Explanation:**  
The innovation potential is constrained because the architecture is an engineering assembly of commercial APIs with severe latency bottlenecks, limiting its extensibility as a general scientific framework.

### Implementation viability of the proposed concept — 2/5

**Evidence:**  
[Section 4, Table 2, Page 11] Average response time for debate scenarios is 150.7 to 156.5 seconds per artwork image query, which is impractical for real-time or interactive museum applications.

**Explanation:**  
A query time exceeding 2.5 minutes per artwork makes the system unsuitable for interactive or production museum deployments without major asynchronous restructuring and caching.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence rather than human professional experience.

### Overall recommendation — Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The paper presents an interesting application workflow combining image search with multi-agent debate for art analysis. However, it exhibits critical methodological and experimental weaknesses: undefined accuracy evaluation mechanics for open-ended text extraction, internal numerical contradictions between text and tables (4.65 vs. 4.83), uncharacterized local training datasets, absence of error analysis or variance across runs, and an impractical response latency (>150s).

---

## Remarks to the Authors

### Brief Summary

This paper presents a hybrid image recognition and information retrieval pipeline for artwork photographs. When an input image does not match an internal ResNet50 database, the system queries Google Search and applies DINOv2 feature matching, followed by a multi-agent debate between GPT-4o mini and Gemini Flash adjudicated by an arbiter model. Experiments on 100 art images show higher ratings for arbiter-based configurations compared to single-agent baselines.

### Strong Aspects

1. Combines computer vision matching (ResNet50, DINOv2) with external web search to overcome closed-dataset limitations.
2. Empirically tests multiple LLM arbiter variants (GPT-4o, Gemini Pro, Claude 3 Opus, Grok 1.5) to observe debate decision quality.
3. Includes diverse art categories, incorporating both European and Asian/Vietnamese artworks in the test set.

### Recommended Changes

1. Clarify the Accuracy Evaluation Protocol: Provide a formal definition and explicit rubric explaining how True Positives, False Positives, True Negatives, and False Negatives are calculated for multi-attribute unstructured textual information (title, artist, style, period, visual features).
2. Resolve Numerical and Notational Discrepancies: Fix the contradiction in Section 4 (text claims 4.65 accuracy for Scenario A, whereas Table 2 and Abstract report 4.83), and align scenario designations between Table 1 and Table 2.
3. Detail the ResNet50 Fine-Tuning and Database Setup: Specify the training dataset size, classes, loss function, validation split, and retrieval accuracy of the internal matching stage.
4. Provide Prompts and Agent Protocol Details: Document the exact system prompts, debate rounds, termination conditions, and arbitration prompt templates.
5. Perform Multi-run Statistical Analysis and Error Breakdown: Report mean and standard deviation across repeated runs to account for LLM non-determinism, and provide qualitative case studies illustrating where single-agent models failed and debate succeeded.

---

## Remarks for TPC Member

The paper explores an interesting engineering application of LLM agent debates for artwork information retrieval. However, the manuscript suffers from fundamental experimental and methodological gaps: the evaluation metric for generative output is mathematically ill-defined, internal figures contradict each other (4.65 vs 4.83 for the main scenario), the internal database training is entirely undocumented, and no variance or prompt details are provided. The latency (>150s) also indicates practical limitations. I recommend Reject. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 2/5

**Bằng chứng:**  
[Mục 4, Trang 10-11] Thước đo đánh giá được định nghĩa là công thức độ chính xác phân loại chuẩn (TP+TN)/(TP+TN+FP+FN) quy đổi sang thang điểm 5, nhưng bài báo không định nghĩa cách tính TP/TN/FP/FN cho tác vụ trích xuất văn bản sinh đa thuộc tính. Ngoài ra, có sự mâu thuẫn số liệu chưa được giải thích khi văn bản Mục 4 ghi điểm Kịch bản A là 4.65 trong khi Bảng 2 và Tóm tắt ghi 4.83. Bài báo hoàn toàn thiếu phương sai, khoảng tin cậy và mô tả tập dữ liệu huấn luyện.

**Giải thích:**  
Mặc dù thiết kế ý tưởng kết hợp truy xuất hình ảnh với tranh luận đa tác tử khá thú vị, tính chặt chẽ trong thực nghiệm còn rất yếu. Thang đo độ chính xác mơ hồ về mặt toán học đối với tác vụ sinh văn bản có cấu trúc, tập kiểm thử nhỏ (100 mẫu) không có nhiều lượt chạy lặp lại, và thiếu các chi tiết cơ bản về huấn luyện ResNet50 trên cơ sở dữ liệu nội bộ.

### Tính nguyên bản / tính mới — 2/5

**Bằng chứng:**  
[Mục 3, Trang 5-9] Quy trình ghép nối các thành phần có sẵn: ResNet50, Google Search by Image, DINOv2 và các API LLM thương mại (GPT-4o mini, Gemini Flash) dựa trên mô hình tranh luận đa tác tử đã có trong y văn (Park et al., 2023; Shinn et al., 2023).

**Giải thích:**  
Tính nguyên bản chỉ dừng ở mức cải tiến ứng dụng. Đóng góp chủ yếu là kỹ thuật ghép nối quy trình áp dụng tranh luận đa tác tử và nhắc lệnh tăng cường tìm kiếm vào bài toán nhận diện tác phẩm nghệ thuật, thay vì đề xuất thuật toán học máy hoặc giao thức tranh luận mới.

### Chất lượng trình bày — 3/5

**Bằng chứng:**  
[Mục 3, Trang 6-8; Mục 4, Bảng 1-2, Trang 10-11] Các công thức giáo khoa về SGD, tích chập, max pooling được đưa vào Mục 3 một cách không cần thiết. Bảng 1 gán nhãn kịch bản đơn là G và H, trong khi Bảng 2 lại liệt kê là F và G. Văn bản Mục 4 báo cáo độ chính xác Kịch bản A là 4.65 trong khi Bảng 2 ghi 4.83.

**Giải thích:**  
Bản thảo nhìn chung dễ đọc và có bố cục rõ ràng, nhưng tồn tại sự không nhất quán đáng kể về ký hiệu giữa các bảng và nội dung văn bản, đồng thời dành nhiều không gian cho các công thức học sâu cơ bản thay vì mô tả chi tiết tham số cài đặt và câu nhắc lệnh (prompts).

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
[Mục 1, Trang 1-3] Bài báo tập trung vào hệ thống đa tác tử, truy xuất thông tin đa phương thức và ứng dụng di sản văn hóa, phù hợp với các hội nghị về AI và hệ thống đa phương tiện.

**Giải thích:**  
Bài toán nghiên cứu hoàn toàn phù hợp với các lĩnh vực trí tuệ nhân tạo ứng dụng, thị giác máy tính và tin học văn hóa di sản.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
[Tài liệu tham khảo, Trang 12-14] Trích dẫn 30 tài liệu bao gồm các mô hình thị giác nền tảng (AlexNet, ResNet, DINOv2, CLIP) và khung tác tử LLM (Park et al., 2023; Shinn et al., 2023). Tuy nhiên, các tài liệu gần đây về Multimodal RAG và các tập chuẩn VQA nghệ thuật giai đoạn 2023-2024 còn thiếu vắng.

**Giải thích:**  
Danh mục tài liệu bao quát tốt các nền tảng kinh điển và khái niệm tác tử then chốt, nhưng bỏ sót các nghiên cứu đương đại về visual RAG và giảm thiểu ảo giác đa phương thức.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bản thảo còn thiếu chiều sâu thực nghiệm, tính chặt chẽ về thống kê, tiêu chí đánh giá hình thức và tính mới về mặt kiến trúc để có thể xuất bản trên tạp chí.

### Tiềm năng đổi mới của ý tưởng đề xuất — 2/5

**Bằng chứng:**  
[Mục 3, Trang 5-9; Mục 4, Trang 11] Quy trình phụ thuộc hoàn toàn vào API đóng của bên thứ ba và công cụ tìm kiếm web, dẫn đến độ trễ rất cao (>150 giây/truy vấn) và phụ thuộc dịch vụ ngoài.

**Giải thích:**  
Tiềm năng đổi mới bị hạn chế do kiến trúc là sự lắp ghép kỹ thuật các API thương mại với điểm nghẽn độ trễ lớn, khó mở rộng thành một khung nghiên cứu khoa học tổng quát.

### Khả năng triển khai của ý tưởng đề xuất — 2/5

**Bằng chứng:**  
[Mục 4, Bảng 2, Trang 11] Thời gian phản hồi trung bình cho các kịch bản tranh luận lên tới 150.7 đến 156.5 giây cho mỗi ảnh truy vấn, không khả thi cho các ứng dụng bảo tàng tương tác hoặc thời gian thực.

**Giải thích:**  
Thời gian xử lý hơn 2.5 phút cho mỗi tác phẩm khiến hệ thống không thể ứng dụng vào thực tế tại bảo tàng nếu không tái cấu trúc bất đồng bộ và có giải pháp bộ nhớ đệm (caching) triệt để.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Bài báo đề xuất quy trình ứng dụng thú vị kết hợp tìm kiếm ảnh với tranh luận đa tác tử để phân tích mỹ thuật. Tuy nhiên, bài báo mắc các điểm yếu phương pháp luận và thực nghiệm nghiêm trọng: cơ chế tính độ chính xác chưa được định nghĩa rõ ràng cho dữ liệu sinh văn bản tự do, mâu thuẫn số liệu nội bộ giữa văn bản và bảng (4.65 so với 4.83), thiếu mô tả tập dữ liệu huấn luyện cục bộ, thiếu phân tích sai số / phương sai qua các lần chạy, và độ trễ quá cao (>150s).

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo trình bày quy trình lai giữa nhận diện hình ảnh và truy xuất thông tin cho ảnh chụp tác phẩm nghệ thuật. Khi ảnh đầu vào không khớp với cơ sở dữ liệu ResNet50 nội bộ, hệ thống truy vấn Google Search và so khớp đặc trưng DINOv2, sau đó kích hoạt cơ chế tranh luận đa tác tử giữa GPT-4o mini và Gemini Flash dưới sự đánh giá của tác tử trọng tài. Thực nghiệm trên 100 tác phẩm cho thấy các cấu hình có trọng tài đạt điểm cao hơn các mô hình đơn lẻ.

### Điểm mạnh

1. Kết hợp so khớp thị giác máy tính (ResNet50, DINOv2) với tìm kiếm web ngoài để vượt qua giới hạn của tập dữ liệu đóng.
2. Thử nghiệm thực nghiệm nhiều biến thể tác tử trọng tài (GPT-4o, Gemini Pro, Claude 3 Opus, Grok 1.5) để so sánh chất lượng quyết định.
3. Tập dữ liệu kiểm thử có tính đa dạng vùng miền, bao gồm cả tác phẩm phương Tây và tác phẩm Châu Á/Việt Nam.

### Các nội dung cần chỉnh sửa

1. Làm rõ quy trình đánh giá độ chính xác: Cung cấp định nghĩa hình thức và tiêu chí chấm điểm chi tiết giải thích cách tính True Positive, False Positive, True Negative, False Negative cho thông tin văn bản phi cấu trúc (tên tác phẩm, họa sĩ, phong cách, thời kỳ, đặc trưng thị giác).
2. Khắc phục mâu thuẫn số liệu và ký hiệu: Chỉnh sửa mâu thuẫn trong Mục 4 (văn bản ghi độ chính xác 4.65 cho Kịch bản A, trong khi Bảng 2 và Tóm tắt ghi 4.83), và đồng bộ ký hiệu kịch bản giữa Bảng 1 và Bảng 2.
3. Mô tả chi tiết quá trình tinh chỉnh ResNet50 và cơ sở dữ liệu: Nêu rõ kích thước tập dữ liệu huấn luyện, số lớp, hàm mất mát, phân chia kiểm định và độ chính xác truy xuất ở bước so khớp nội bộ.
4. Cung cấp câu nhắc lệnh (prompts) và giao thức tác tử: Bổ sung chi tiết các câu nhắc hệ thống, số vòng tranh luận, điều kiện dừng và mẫu câu nhắc cho tác tử trọng tài.
5. Thực hiện phân tích thống kê nhiều lượt chạy và phân tích lỗi: Báo cáo giá trị trung bình kèm độ lệch chuẩn qua nhiều lần chạy để kiểm soát tính bất định của LLM, đồng thời bổ sung các ca phân tích định tính minh họa lỗi của mô hình đơn và cách tranh luận sửa lỗi.

---

## Nhận xét dành cho TPC Member

Bài báo khám phá một ứng dụng kỹ thuật thú vị về tranh luận đa tác tử LLM cho bài toán truy xuất thông tin mỹ thuật. Tuy nhiên, bản thảo tồn tại những lỗ hổng phương pháp luận và thực nghiệm nghiêm trọng: thước đo đánh giá cho đầu ra sinh văn bản không được định nghĩa rõ ràng, số liệu mâu thuẫn nội bộ (4.65 so với 4.83 ở kịch bản chính), quá trình huấn luyện cơ sở dữ liệu nội bộ không được ghi nhận, và thiếu hoàn toàn phân tích phương sai cũng như câu nhắc lệnh. Độ trễ quá lớn (>150s) cũng gây hạn chế ứng dụng thực tế. Tôi đề xuất Reject. Độ tự tin của reviewer: 4/5.
