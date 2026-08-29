# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 2/5

**Evidence:**  
Tables 2–3 provide useful E2E and ranking comparisons [Pages 9–10; S4-C2–S4-C3]. However, Section 4 promises six evaluation aspects while presenting results only for E2E autofill and suggestion ranking. Parsing F1 is asserted without a result table, and robustness, feedback-learning, and writing-assistance experiments are absent. The conclusion's “perfect accuracy” claim contradicts Table 2's 91.79% accuracy and 1.03% wrong-fill rate [Page 11; S5-C1].

**Explanation:**  
These are major claim–evidence and reporting failures. The visible results suggest potential, but the current manuscript cannot substantiate the full system claims reliably.

### Originality — 3/5

**Evidence:**  
AutoFillAI unifies multi-format parsing, ontology normalization, user memory, semantic retrieval, LLM selection, and feedback [Sections 2–3; S2-C1–S3-C1]. The components themselves are established and their technical integration is described mainly at an architectural level.

**Explanation:**  
The cross-format workflow is useful and moderately original as a system, but the manuscript does not define a clearly new retrieval, ranking, ontology, or learning method.

### Quality of writing — 3/5

**Evidence:**  
The motivation, related work, and architecture are generally readable. Nevertheless, promised experiments are missing, the conclusion contradicts a main table, and “Accuracy” is defined with an unclear denominator relative to wrong and empty rates [Sections 4–5].

**Explanation:**  
The prose is understandable, but scientific communication requires a substantial consistency and completeness revision.

### Topical suitability — 4/5

**Evidence:**  
The work addresses document AI, personalized retrieval, RAG, and intelligent form processing.

**Explanation:**  
Venue scope was not explicitly provided. Suitability is estimated from the apparent AI/document-processing/IR domain, where the topic is clearly relevant.

### Completeness of References — 4/5

**Evidence:**  
The bibliography covers foundational and representative work in form understanding, LayoutLM-family models, RAG, dense retrieval, and ranking [References; S6-C1].

**Explanation:**  
Coverage is broad and relevant, though closer comparisons with personalized document-autofill systems would sharpen the research gap.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The missing experiments, contradictory central claim, synthetic-only validation, and limited reproducibility are incompatible with journal-level maturity.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
The framework targets reuse of user history across heterogeneous document formats and includes feedback-driven adaptation [Section 3; S3-C1].

**Explanation:**  
The application direction has reasonable potential, but long-term learning, privacy, and real-user benefit are not yet demonstrated.

### Implementation viability of the proposed concept — 3/5

**Evidence:**  
The prototype runs locally on an 8 GB commodity laptop, and Table 2 reports millisecond-level form latency [Section 4.1; Table 2; S4-C1–S4-C2]. However, models, parsers, scoring rules, and privacy/security controls are not specified.

**Explanation:**  
Practical feasibility is plausible, but the evidence is not yet sufficient to assess reliable deployment, especially for sensitive forms.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence in RAG, document processing, retrieval/ranking evaluation, and empirical methodology rather than fabricated human professional experience.

### Overall recommendation — Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The system idea is useful and two reported comparisons are encouraging, but missing promised experiments and a direct contradiction between the conclusion and Table 2 materially undermine the paper's scientific reliability. A major empirical and reporting revision is required.

---

## Remarks to the Authors

### Brief Summary

The paper proposes AutoFillAI, a framework that combines multi-format form parsing, field normalization, personalized memory, RAG, LLM-assisted candidate selection, and feedback learning. The stated goal is to reuse historical user information across document formats rather than limiting autofill to HTML. The manuscript describes a coherent high-level workflow and reports E2E autofill and suggestion-ranking comparisons on synthetic forms and simulated profiles. The Proposed configuration slightly improves coverage over RAG-only while matching its accuracy, and it leads the suggestion-ranking metrics. However, the paper currently claims a much broader evaluation than it presents, and a central conclusion is inconsistent with the reported table.

### Strong Aspects

1. The problem is practical and well motivated: document-oriented forms use heterogeneous layouts and labels that browser autofill does not directly address.
2. The architecture includes user review and deterministic fallback, reducing reliance on unconstrained LLM generation.
3. AdminVN covers three formats, multiple layout patterns, and 3,090 annotated fields [Page 8].
4. The E2E table reports accuracy, coverage, wrong fills, empty fields, and latency, exposing meaningful operational trade-offs.
5. The suggestion experiment compares exact rules, semantic retrieval, and the complete configuration using Hit@1 and MRR.

### Recommended Changes

1. Reconcile the scope of the experiment section. The abstract, Section 4, and conclusion claim results for parsing, robustness, feedback learning, and writing assistance, but no corresponding protocols or tables are provided. Add complete experiments or remove these claims. Parsing F1=93.89% needs precision, recall, per-format counts, and error analysis.
2. Correct the conclusion's claim of “perfect accuracy.” Table 2 reports 91.79% accuracy and a 1.03% wrong-fill rate for Proposed. Audit every number and ensure the abstract, results, and conclusion agree.
3. Define all metric denominators using raw counts. The stated accuracy denominator (“evaluated” fields) is difficult to reconcile with correct, wrong, and empty percentages that sum to 100%. Explain whether empty fields are included in accuracy and how partial/string-equivalent matches are scored.
4. Establish a held-out evaluation protocol. Report form/profile splits, how synthetic instances and candidates were generated, how ontology and thresholds were tuned, and how leakage between historical memory and target fields was prevented. Add repeated runs, confidence intervals, and appropriate paired comparisons.
5. Specify the implementation: parser logic per format, ontology and aliases, embedding model, index, chunking, LLM/version, prompts, candidate formula, thresholds, and feedback update rule. Release code/data or a reproducible subset if possible.
6. Analyze the coverage-risk trade-off. Proposed gains 1.03 percentage points of coverage over RAG-only but introduces 1.03% wrong fills and higher latency. For administrative, healthcare, and financial data, selective prediction and confidence thresholds are essential. Add privacy, user isolation, retention, consent, and security analysis.

---

## Remarks for TPC Member

The paper presents a useful integration of document parsing, personalized memory, RAG, and feedback for cross-format autofill. Its strongest aspect is a practical system framing with operational metrics and a reasonably broad synthetic form collection. The primary concern is a major claim–evidence failure: most announced experiments are absent, while the conclusion claims perfect complete-memory accuracy despite Table 2 reporting 91.79% accuracy and 1.03% wrong fills. Split construction, implementation details, and uncertainty are also missing. I regard these issues as major but fixable through a substantial new empirical section and consistency audit. Given the current manuscript, I recommend Reject. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 2/5

**Bằng chứng:**  
Bảng 2–3 cung cấp so sánh E2E và ranking hữu ích [Trang 9–10; S4-C2–S4-C3]. Tuy nhiên, Mục 4 tuyên bố đánh giá sáu khía cạnh nhưng chỉ trình bày kết quả E2E autofill và suggestion ranking. F1 của parser chỉ được nêu mà không có bảng kết quả; không có thực nghiệm robustness, feedback learning và writing assistance. Kết luận nói “perfect accuracy” nhưng Bảng 2 ghi 91,79% accuracy và 1,03% wrong-fill [Trang 11; S5-C1].

**Giải thích:**  
Đây là các vấn đề lớn về tính nhất quán giữa tuyên bố và bằng chứng. Kết quả hiện có cho thấy tiềm năng, nhưng chưa đủ xác nhận toàn bộ tuyên bố về hệ thống.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
AutoFillAI hợp nhất parsing đa định dạng, chuẩn hóa ontology, user memory, semantic retrieval, LLM selection và feedback [Mục 2–3; S2-C1–S3-C1]. Các thành phần riêng lẻ đã có và việc tích hợp chủ yếu được mô tả ở mức kiến trúc.

**Giải thích:**  
Quy trình đa định dạng hữu ích và có độ mới hệ thống vừa phải, nhưng bài chưa định nghĩa phương pháp retrieval, ranking, ontology hay learning mới rõ ràng.

### Chất lượng trình bày — 3/5

**Bằng chứng:**  
Động lực, related work và kiến trúc nhìn chung dễ đọc. Tuy nhiên, nhiều thực nghiệm đã hứa không xuất hiện, kết luận mâu thuẫn với bảng chính và mẫu số của Accuracy chưa rõ khi so với wrong/empty rate [Mục 4–5].

**Giải thích:**  
Văn phong dễ hiểu, nhưng cách truyền đạt khoa học cần được sửa đáng kể về tính đầy đủ và nhất quán.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
Công trình nghiên cứu document AI, personalized retrieval, RAG và xử lý form thông minh.

**Giải thích:**  
Phạm vi venue chưa được cung cấp. Điểm phù hợp được ước lượng từ miền AI/document processing/IR thể hiện trong bài, nơi chủ đề này có liên quan rõ ràng.

### Mức độ đầy đủ của tài liệu tham khảo — 4/5

**Bằng chứng:**  
Danh mục bao phủ các công trình nền tảng và tiêu biểu về form understanding, họ LayoutLM, RAG, dense retrieval và ranking [Tài liệu tham khảo; S6-C1].

**Giải thích:**  
Độ bao phủ rộng và phù hợp, dù so sánh trực tiếp với hệ thống personalized document autofill gần nhất sẽ làm research gap sắc nét hơn.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Các thực nghiệm còn thiếu, tuyên bố trung tâm mâu thuẫn, đánh giá chỉ dùng dữ liệu tổng hợp và khả năng tái lập thấp chưa đạt độ chín của bài tạp chí.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Framework nhắm đến tái sử dụng lịch sử người dùng trên nhiều định dạng tài liệu và có thích nghi dựa trên feedback [Mục 3; S3-C1].

**Giải thích:**  
Hướng ứng dụng có tiềm năng hợp lý, nhưng chưa chứng minh hiệu quả học dài hạn, quyền riêng tư và lợi ích với người dùng thật.

### Khả năng triển khai của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Prototype chạy cục bộ trên laptop phổ thông 8 GB và Bảng 2 báo độ trễ ở mức mili-giây/form [Mục 4.1; Bảng 2; S4-C1–S4-C2]. Tuy nhiên, mô hình, parser, quy tắc chấm điểm và kiểm soát privacy/security chưa được nêu.

**Giải thích:**  
Tính khả thi có cơ sở, nhưng bằng chứng chưa đủ đánh giá triển khai đáng tin cậy, nhất là với form chứa dữ liệu nhạy cảm.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer về RAG, xử lý tài liệu, đánh giá retrieval/ranking và phương pháp thực nghiệm, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Ý tưởng hệ thống hữu ích và hai so sánh đã báo cáo khá tích cực, nhưng các thực nghiệm đã tuyên bố còn thiếu và mâu thuẫn trực tiếp giữa kết luận với Bảng 2 làm suy giảm đáng kể độ tin cậy khoa học. Bài cần sửa lớn về thực nghiệm và báo cáo.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài đề xuất AutoFillAI, kết hợp form parsing đa định dạng, chuẩn hóa field, personalized memory, RAG, chọn candidate bằng LLM và feedback learning. Mục tiêu là tái sử dụng thông tin lịch sử trên nhiều định dạng tài liệu thay vì giới hạn ở HTML. Bài mô tả quy trình cấp cao mạch lạc và báo cáo so sánh E2E autofill cùng suggestion ranking trên form tổng hợp và profile mô phỏng. Proposed tăng nhẹ coverage so với RAG-only trong khi có cùng accuracy, đồng thời dẫn đầu các metric ranking. Tuy nhiên, phạm vi đánh giá được tuyên bố rộng hơn nhiều so với nội dung trình bày và một kết luận trung tâm mâu thuẫn với bảng kết quả.

### Điểm mạnh

1. Bài toán thực tế và có động lực tốt: form tài liệu có layout và nhãn không đồng nhất mà browser autofill khó xử lý trực tiếp.
2. Kiến trúc có bước người dùng duyệt và deterministic fallback, giảm phụ thuộc vào LLM không kiểm soát.
3. AdminVN bao gồm ba định dạng, nhiều kiểu layout và 3.090 field được gán nhãn [Trang 8].
4. Bảng E2E báo cáo accuracy, coverage, wrong fill, empty field và latency, cho thấy trade-off vận hành quan trọng.
5. Thực nghiệm suggestion so sánh rule, semantic retrieval và cấu hình đầy đủ bằng Hit@1 và MRR.

### Các nội dung cần chỉnh sửa

1. Đồng bộ phạm vi phần thực nghiệm. Abstract, Mục 4 và kết luận tuyên bố kết quả parsing, robustness, feedback learning và writing assistance nhưng không có protocol hoặc bảng tương ứng. Cần bổ sung đầy đủ hoặc loại bỏ tuyên bố. F1=93,89% của parser cần precision, recall, số lượng theo định dạng và phân tích lỗi.
2. Sửa tuyên bố “perfect accuracy”. Bảng 2 ghi Proposed có accuracy 91,79% và wrong-fill 1,03%. Cần kiểm toán toàn bộ con số để abstract, results và conclusion nhất quán.
3. Định nghĩa mẫu số metric bằng số đếm thô. Accuracy với mẫu số “evaluated fields” khó khớp với correct, wrong và empty cộng thành 100%. Hãy làm rõ empty có nằm trong accuracy hay không và cách chấm chuỗi tương đương/khớp một phần.
4. Thiết lập đánh giá held-out. Báo cáo split form/profile, cách sinh dữ liệu và candidate, cách tuning ontology/threshold, và cách ngăn leakage giữa memory lịch sử với target. Bổ sung repeated runs, confidence interval và paired comparison phù hợp.
5. Mô tả triển khai: parser theo định dạng, ontology/alias, embedding model, index, chunking, LLM/version, prompt, công thức candidate, threshold và quy tắc cập nhật feedback. Nên công bố mã/dữ liệu hoặc tập con tái lập được.
6. Phân tích trade-off coverage–risk. Proposed tăng 1,03 điểm phần trăm coverage nhưng tạo 1,03% wrong fill và tăng latency. Với dữ liệu hành chính, y tế và tài chính, selective prediction và confidence threshold rất quan trọng. Cần bổ sung phân tích privacy, isolation, retention, consent và security.

---

## Nhận xét dành cho TPC Member

Bài trình bày tích hợp hữu ích giữa document parsing, personalized memory, RAG và feedback cho autofill đa định dạng. Điểm mạnh nhất là định hướng hệ thống thực tế với metric vận hành và bộ form tổng hợp tương đối rộng. Quan ngại chính là lỗi lớn về claim–evidence: phần lớn thực nghiệm đã tuyên bố không xuất hiện, còn kết luận nói perfect accuracy dù Bảng 2 chỉ ra 91,79% accuracy và 1,03% wrong fill. Cách chia dữ liệu, chi tiết triển khai và độ bất định cũng còn thiếu. Tôi xem đây là các vấn đề lớn nhưng có thể sửa bằng một phần thực nghiệm mới đáng kể và kiểm toán tính nhất quán. Với bản hiện tại, tôi khuyến nghị Reject. Độ tự tin reviewer: 4/5.
