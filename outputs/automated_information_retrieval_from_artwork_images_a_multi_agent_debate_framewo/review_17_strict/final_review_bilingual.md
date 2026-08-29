# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 2/5

**Evidence:**  
[Section 3, Page 6; Section 4, Pages 10-11; Table 1 & Table 2, Pages 10-11]

**Explanation:**  
The scientific quality is undermined by critical methodological and experimental ambiguities. First, the paper cites the standard binary classification formula for Accuracy = (TP+TN)/(TP+TN+FP+FN) on Page 10 but fails to define how TP, TN, FP, and FN are operationalized for multi-attribute open-ended text retrieval (title, artist, style, period, visual analysis). Second, there is a direct numerical contradiction between the text on Page 11 ('accuracy of 4.65' for Scenario A) and Table 2 on Page 11 ('4.83'). Third, Section 3 includes basic textbook equations for SGD, convolution, and max pooling while completely omitting essential fine-tuning details for ResNet50 (training dataset source, size, loss function, optimizer parameters, train/val split).

### Originality — 2/5

**Evidence:**  
[Section 3, Pages 5-9; Section 4, Table 1, Page 10]

**Explanation:**  
The paper presents an incremental application pipeline combining existing pre-trained models and commercial APIs (ResNet50, DINOv2, Google Search, GPT-4o, Gemini Flash). The multi-agent debate concept directly follows established literature (e.g., Du et al., Liang et al., Park et al.) without introducing novel debate protocols, loss formulations, or algorithmic modifications specific to art analysis.

### Quality of writing — 3/5

**Evidence:**  
[Section 3, Pages 6-7; Section 4, Table 1 & Table 2, Pages 10-11]

**Explanation:**  
The manuscript is structured logically and readable, but exhibits noticeable editorial defects: Table 1 is incorrectly captioned as 'Process flow diagram of debate and decision-making' (identical to Figure 3); scenario identifiers conflict between Table 1 (Scenarios A, B, C, D, E, G, H) and Table 2 (Scenarios A, B, C, D, E, F, G); and standard textbook equations for convolution, pooling, and SGD take up unnecessary space while core implementation details are missing.

### Topical suitability — 4/5

**Evidence:**  
[Section 1, Pages 1-3; Section 3, Pages 5-6]

**Explanation:**  
The paper is well-suited for applied AI, multimedia information retrieval, and cultural heritage digitization tracks, exploring multimodal retrieval and multi-agent coordination for artistic knowledge extraction.

### Completeness of References — 3/5

**Evidence:**  
[Section 2, Pages 3-5; References, Pages 12-14]

**Explanation:**  
Foundational computer vision and vision-language papers (AlexNet, ResNet, CLIP, DINOv2, BLIP, LLaVA) are cited. However, specific literature on multi-agent debate frameworks for LLM factuality/reasoning (such as Du et al., 2023; Liang et al., 2023) and dedicated artwork retrieval benchmarks (e.g., Art500k, SemArt) are insufficiently covered.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The manuscript lacks the experimental breadth, statistical rigor, and methodological precision required for journal publication. The evaluation is restricted to 100 test samples without variance/significance metrics, the accuracy scoring methodology is inadequately defined, and fine-tuning procedures are omitted.

### Innovation potential of the proposed concept — 2/5

**Evidence:**  
[Section 3, Pages 5-9; Section 5, Page 12]

**Explanation:**  
The innovation potential is moderate to limited. While integrating web search with multi-agent debate is practically intuitive, the architecture relies heavily on commercial proprietary APIs without offering new theoretical insights, open-source model adaptation, or scalable debate protocol designs.

### Implementation viability of the proposed concept — 3/5

**Evidence:**  
[Section 3, Pages 7-8; Section 4, Table 2, Page 11]

**Explanation:**  
The pipeline is technically feasible using off-the-shelf APIs and Python libraries. However, practical deployment is constrained by extreme latency (130 to 156 seconds per query) and operational costs stemming from multiple sequential/parallel commercial LLM calls and automated web search scraping.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence in multimodal information retrieval, computer vision feature matching, and multi-agent LLM debate architectures.

### Overall recommendation — Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
While the application domain (artwork retrieval via multi-agent debate) is appealing, the paper suffers from major scientific weaknesses: (1) an unexplained evaluation metric (standard binary confusion matrix formula mapped arbitrarily to a 5-point scale for multi-attribute open text retrieval), (2) a quantitative contradiction between text and tables (4.65 vs. 4.83), (3) missing fine-tuning specifications for the core visual matcher, and (4) an evaluation restricted to a small 100-sample test set without statistical significance testing or per-category breakdowns.

---

## Remarks to the Authors

### Brief Summary

The manuscript proposes a multimodal, multi-agent information retrieval system for artwork images. The pipeline first queries an internal database via a fine-tuned ResNet50 and cosine similarity; when unmatched, it retrieves articles via Google Search, compares image features via DINOv2, and conducts a structured multi-agent debate between LLMs (GPT-4o mini and Gemini Flash) with an arbiter LLM synthesizing the final output. Experiments on 100 artwork images demonstrate that debate-with-arbiter setups achieve higher subjective accuracy scores than single-agent baselines, at the cost of significantly higher query latency (150+ seconds).

### Strong Aspects

1. The integration of visual feature matching (ResNet50/DINOv2) with automated web retrieval and LLM-based debate provides a comprehensive end-to-end framework for artwork knowledge extraction.
2. The experimental design systematically isolates the contribution of debate components by comparing single-agent models, debate without an arbiter, and debate across four distinct arbiter LLMs (GPT-4o, Gemini Pro, Claude 3 Opus, Grok 1.5).
3. The inclusion of both European and Asian artworks (specifically including 30 Vietnamese paintings) provides a culturally diverse test set.

### Recommended Changes

1. Clarify the evaluation protocol: Provide an explicit definition of how Accuracy and TP/TN/FP/FN are computed for multi-attribute open-text descriptions (e.g., exact match, semantic similarity, or human expert rubric) and resolve the discrepancy between the text (4.65) and Table 2 (4.83) for Scenario A.
2. Document the visual model fine-tuning process: Disclose the training dataset source, number of training images, loss function, optimizer parameters, and validation performance of the fine-tuned ResNet50.
3. Disclose debate implementation parameters: Provide the exact system prompts, number of debate rounds, token limits, and Google Search extraction mechanisms used during multi-agent interactions.
4. Strengthen statistical validation: Report performance across multiple runs with standard deviations, conduct statistical significance tests (e.g., t-test or Wilcoxon signed-rank test), and provide broken-down results for European vs. Asian/Vietnamese artwork subsets.
5. Correct editorial and formatting errors: Fix the caption of Table 1 (which is currently a copy of Figure 3), unify scenario labelling across Table 1 and Table 2, and replace generic textbook formulas (SGD, convolution, max pooling) with concrete system architecture specifications.

---

## Remarks for TPC Member

The paper presents an interesting application combining visual search, Google Search fallback, and multi-agent LLM debate for artwork metadata retrieval. However, the manuscript has substantial scientific weaknesses that preclude acceptance in its current form: the evaluation metric is ill-defined (a binary classification formula mapped to a 5-point scale for generative text retrieval), there is a direct numerical contradiction between Section 4 text and Table 2, the ResNet50 fine-tuning procedure lacks all training details, and the sample size is limited to 100 images without statistical variance. I recommend Reject. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 2/5

**Bằng chứng:**  
[Mục 3, Trang 6; Mục 4, Trang 10-11; Bảng 1 & Bảng 2, Trang 10-11]

**Giải thích:**  
Chất lượng khoa học còn nhiều hạn chế do các thiếu sót phương pháp luận và thực nghiệm. Thứ nhất, bài báo đưa ra công thức phân loại nhị phân cổ điển Accuracy = (TP+TN)/(TP+TN+FP+FN) ở Trang 10 nhưng không giải thích cách xác định TP, TN, FP, FN cho bài toán trích xuất thông tin văn bản đa thuộc tính (tên tác phẩm, tác giả, trường phái, thời kỳ, yếu tố thị giác). Thứ hai, có sự mâu thuẫn số liệu trực tiếp giữa phần văn bản ở Trang 11 (nêu Kịch bản A đạt '4.65') và Bảng 2 ở Trang 11 (ghi '4.83'). Thứ ba, Mục 3 đưa vào các công thức sách giáo khoa cơ bản về SGD, tích chập và pooling nhưng lại bỏ qua hoàn toàn các chi tiết tinh chỉnh ResNet50 (nguồn và kích thước dữ liệu huấn luyện, hàm mất mát, tham số bộ tối ưu, phân chia train/val).

### Tính nguyên bản / tính mới — 2/5

**Bằng chứng:**  
[Mục 3, Trang 5-9; Mục 4, Bảng 1, Trang 10]

**Giải thích:**  
Bài báo trình bày một quy trình ứng dụng mang tính chắp nối các mô hình và API thương mại có sẵn (ResNet50, DINOv2, Google Search, GPT-4o, Gemini Flash). Ý tưởng tranh luận đa tác tử (multi-agent debate) kế thừa trực tiếp các nghiên cứu đã có từ trước mà không đề xuất giao thức tranh luận mới, hàm mất mát mới hay cải tiến thuật toán đặc thù nào cho phân tích mỹ thuật.

### Chất lượng trình bày — 3/5

**Bằng chứng:**  
[Mục 3, Trang 6-7; Mục 4, Bảng 1 & Bảng 2, Trang 10-11]

**Giải thích:**  
Bài báo có cấu trúc rõ ràng và dễ theo dõi, nhưng tồn tại một số lỗi biên tập đáng chú ý: Bảng 1 bị đặt nhầm tiêu đề thành 'Process flow diagram of debate and decision-making' (trùng với Hình 3); ký hiệu kịch bản không nhất quán giữa Bảng 1 (kịch bản A, B, C, D, E, G, H) và Bảng 2 (kịch bản A, B, C, D, E, F, G); các công thức giáo khoa về tích chập, pooling và SGD chiếm nhiều diện tích trong khi chi tiết cài đặt cốt lõi lại bị thiếu.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
[Mục 1, Trang 1-3; Mục 3, Trang 5-6]

**Giải thích:**  
Bài báo phù hợp với các phân ban về AI ứng dụng, truy vấn thông tin đa phương tiện và số hóa di sản văn hóa, nghiên cứu việc kết hợp truy vấn đa phương thức và điều phối đa tác tử để trích xuất tri thức hội họa.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
[Mục 2, Trang 3-5; Tài liệu tham khảo, Trang 12-14]

**Giải thích:**  
Các công trình nền tảng về thị giác máy tính và mô hình thị giác - ngôn ngữ (AlexNet, ResNet, CLIP, DINOv2, BLIP, LLaVA) được trích dẫn đầy đủ. Tuy nhiên, các tài liệu chuyên sâu về cơ chế tranh luận đa tác tử để tăng tính xác thực cho LLM (như Du et al., 2023; Liang et al., 2023) và các tập dữ liệu chuẩn cho truy vấn mỹ thuật (như Art500k, SemArt) chưa được bao quát thỏa đáng.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bản thảo chưa đạt độ hoàn thiện, tính nghiêm ngặt về thống kê và độ sâu phương pháp luận để xuất bản tạp chí. Thực nghiệm chỉ giới hạn ở 100 mẫu thử nghiệm không có độ lệch chuẩn hay kiểm định ý nghĩa thống kê, phương pháp tính điểm độ chính xác chưa được định nghĩa rõ ràng và thiếu chi tiết về quá trình tinh chỉnh mô hình.

### Tiềm năng đổi mới của ý tưởng đề xuất — 2/5

**Bằng chứng:**  
[Mục 3, Trang 5-9; Mục 5, Trang 12]

**Giải thích:**  
Tiềm năng đổi mới ở mức trung bình đến hạn chế. Mặc dù việc kết hợp tìm kiếm web với tranh luận đa tác tử mang tính trực quan trong ứng dụng, kiến trúc phụ thuộc hoàn toàn vào các API thương mại đóng mà không mang lại hiểu biết lý thuyết mới, khả năng thích ứng mô hình mã nguồn mở hay thiết kế giao thức tranh luận có tính mở rộng cao.

### Khả năng triển khai của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
[Mục 3, Trang 7-8; Mục 4, Bảng 2, Trang 11]

**Giải thích:**  
Quy trình hoàn toàn khả thi về mặt kỹ thuật khi sử dụng các API có sẵn và thư viện Python. Tuy nhiên, việc triển khai thực tế bị hạn chế do độ trễ quá cao (từ 130 đến 156 giây cho mỗi truy vấn) cùng chi phí vận hành lớn từ nhiều lượt gọi LLM thương mại song song/tuần tự và thu thập kết quả tìm kiếm web.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer trong các lĩnh vực truy vấn thông tin đa phương thức, đối sánh đặc trưng thị giác và kiến trúc tranh luận đa tác tử LLM.

### Khuyến nghị tổng thể — Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Mặc dù hướng ứng dụng (truy vấn thông tin hội họa qua tranh luận đa tác tử) có tính thực tiễn, bài báo còn các điểm yếu khoa học trọng yếu: (1) phương pháp đo lường đánh giá chưa thỏa đáng (dùng công thức ma trận nhầm lẫn nhị phân gán sang thang điểm 5 cho tác vụ truy vấn văn bản đa thuộc tính mà không giải thích tiêu chí chấm), (2) mâu thuẫn số liệu định lượng giữa phần mô tả và bảng biểu (4.65 so với 4.83), (3) thiếu hoàn toàn thông số tinh chỉnh mô hình thị giác ResNet50 cốt lõi, và (4) thực nghiệm trên tập mẫu quá nhỏ (100 ảnh) thiếu kiểm định thống kê và phân tích chi tiết theo từng nhóm nghệ thuật.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bản thảo đề xuất một hệ thống truy vấn thông tin đa phương thức, đa tác tử cho hình ảnh tác phẩm hội họa. Quy trình trước tiên đối sánh với cơ sở dữ liệu nội bộ qua ResNet50 đã tinh chỉnh và độ tương đồng cosine; nếu không khớp, hệ thống tìm kiếm qua Google, so khớp ảnh bằng DINOv2 và thực hiện tranh luận đa tác tử giữa các LLM (GPT-4o mini và Gemini Flash) dưới sự phân xử của một LLM trọng tài. Thực nghiệm trên 100 tác phẩm cho thấy cấu hình tranh luận có trọng tài đạt điểm chính xác cao hơn các mô hình đơn lẻ, đổi lại độ trễ phản hồi tăng lên đáng kể (trên 150 giây).

### Điểm mạnh

1. Việc kết hợp đối sánh đặc trưng thị giác (ResNet50/DINOv2) với tìm kiếm web tự động và tranh luận LLM tạo ra một khung tích hợp toàn diện cho việc trích xuất tri thức nghệ thuật.
2. Thiết kế thực nghiệm đã cô lập tương đối rõ vai trò của từng thành phần tranh luận thông qua việc so sánh mô hình đơn lẻ, tranh luận không trọng tài và tranh luận với 4 mô hình LLM trọng tài khác nhau (GPT-4o, Gemini Pro, Claude 3 Opus, Grok 1.5).
3. Bộ dữ liệu thử nghiệm bao gồm cả tác phẩm phương Tây và phương Đông (đặc biệt có 30 tác phẩm Việt Nam), mang lại sự đa dạng về mặt văn hóa.

### Các nội dung cần chỉnh sửa

1. Làm rõ phương pháp đánh giá: Cung cấp định nghĩa tường minh về cách tính Độ chính xác và TP/TN/FP/FN đối với các đoạn văn bản mô tả đa thuộc tính (ví dụ: so khớp chuỗi, độ tương đồng ngữ nghĩa, hay chuyên gia chấm điểm) và xử lý triệt để sự mâu thuẫn số liệu giữa bài viết (4.65) và Bảng 2 (4.83) ở Kịch bản A.
2. Bổ sung chi tiết tinh chỉnh mô hình thị giác: Công bố nguồn tập dữ liệu huấn luyện, số lượng ảnh, hàm mất mát, tham số bộ tối ưu và kết quả kiểm thử của mô hình ResNet50 đã tinh chỉnh.
3. Công bố chi tiết kỹ thuật của giao thức tranh luận: Cung cấp các mẫu câu lệnh (prompts), số lượt tranh luận, giới hạn token và cơ chế bóc tách nội dung từ Google Search.
4. Nâng cao độ tin cậy thống kê: Báo cáo kết quả qua nhiều lần chạy kèm độ lệch chuẩn, thực hiện kiểm định ý nghĩa thống kê (như t-test hoặc Wilcoxon) và phân tích riêng kết quả cho nhóm tranh Châu Âu so với tranh Châu Á / Việt Nam.
5. Sửa chữa các lỗi biên tập: Đặt lại tiêu đề chính xác cho Bảng 1 (hiện đang trùng với Hình 3), đồng nhất ký hiệu các kịch bản giữa Bảng 1 và Bảng 2, thay thế các công thức lý thuyết cơ bản (SGD, tích chập, max pooling) bằng sơ đồ kiến trúc và thông số thực tế của hệ thống.

---

## Nhận xét dành cho TPC Member

Bài báo đề xuất một ứng dụng đáng chú ý kết hợp tìm kiếm thị giác, tìm kiếm Google và tranh luận đa tác tử LLM để truy vấn thông tin tác phẩm nghệ thuật. Tuy nhiên, bản thảo còn các điểm yếu khoa học trọng yếu: phương pháp đo lường đánh giá chưa rõ ràng (dùng công thức phân loại nhị phân gán vào thang điểm 5 cho trích xuất văn bản sinh tạo), mâu thuẫn số liệu định lượng giữa phần viết và Bảng 2, thiếu hoàn toàn thông số tinh chỉnh mô hình ResNet50, và kích thước tập mẫu chỉ gồm 100 ảnh không có độ lệch chuẩn thống kê. Tôi đề xuất Reject. Độ tự tin của reviewer: 4/5.
