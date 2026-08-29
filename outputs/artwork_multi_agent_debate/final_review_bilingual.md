# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 1/5

**Evidence:**  
The experiment uses 100 artworks and seven configurations [Section 4; S4-C1], but the five-point “accuracy” score has no defined scaling, unit of assessment, ground-truth construction, matching rule, or annotator procedure. Scenario A is 4.83 in the abstract and Table 2 but 4.65 in the narrative, while scenario labels differ between Tables 1 and 2 [S1-C1, S4-C1–S4-C2].

**Explanation:**  
Because the primary outcome is undefined and internally inconsistent, the experiment cannot reliably validate the central claim that debate improves accuracy or reliability.

### Originality — 2/5

**Evidence:**  
The system integrates ResNet50/DINOv2 matching, Google image search, ChatGPT/Gemini debate, and an arbiter [Section 3; S3-C1–S3-C2]. These are established components, and the debate protocol is not formalized or distinguished rigorously from prior multi-agent/self-critique work.

**Explanation:**  
The artwork application is interesting, but evidence for a new scientific method or the claimed pioneering status is insufficient.

### Quality of writing — 2/5

**Evidence:**  
The overall pipeline is understandable, but the manuscript contains repeated promotional claims, unsupported descriptions of Google’s internal algorithms, inconsistent scenario labels, and contradictory scores [Pages 7–11; S3-C2–S4-C2].

**Explanation:**  
Major precision and consistency revisions are required before the scientific contribution can be evaluated clearly.

### Topical suitability — 4/5

**Evidence:**  
The work addresses artwork recognition, multimodal retrieval, computer vision, and multi-agent LLM systems.

**Explanation:**  
Venue scope was not explicitly provided. Suitability is estimated from the apparent multimodal AI/computer-vision/IR domain, for which the topic is clearly relevant.

### Completeness of References — 3/5

**Evidence:**  
The bibliography includes established work on visual features, ResNet, CLIP, BLIP, LLaVA, DINOv2, LLMs, and several art datasets/systems [References; S6-C1].

**Explanation:**  
The breadth is adequate, but multi-agent debate literature and citation support for several system claims are insufficient; some claims about commercial/search systems are presented more strongly than the cited evidence establishes.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
A journal paper requires a defined ground truth and metric, reproducible methods, controlled ablations, statistical analysis, and a substantially more precise claim-evidence presentation.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
The proposed workflow could combine visual identification, web evidence, and cross-model critique for cultural-heritage applications [Sections 3 and 5].

**Explanation:**  
The direction has reasonable potential, but current results do not establish that debate adds reliable value beyond additional models and computation.

### Implementation viability of the proposed concept — 2/5

**Evidence:**  
The paper claims an implemented pipeline, but depends on several proprietary models and Google search, omits training/orchestration details, and reports roughly 151–157 seconds per arbiter-assisted query [Table 2; S4-C2].

**Explanation:**  
Implementation is possible in principle, but reproducibility, service dependence, latency, cost, and source reliability are major practical barriers.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence in computer vision, multimodal retrieval, LLM evaluation, and multi-agent methodology rather than fabricated human professional experience.

### Overall recommendation — Strong Reject

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The central experiment is currently incapable of validating the paper's main claim: its outcome measure and ground truth are undefined, reported numbers conflict, and the comparison does not control additional models, context, or compute. This is a fundamental scientific-validity problem in the current manuscript, despite an application direction with future potential.

---

## Remarks to the Authors

### Brief Summary

The paper proposes a pipeline for retrieving information from artwork images. It first attempts internal recognition using a fine-tuned ResNet50 and cosine similarity, falls back to Google image search when no match is found, and then uses ChatGPT and Gemini to extract and debate artwork information before an arbiter selects an answer. Seven configurations are evaluated on 100 artworks, and arbiter-assisted debate receives higher aggregate scores than single-agent baselines at the cost of longer response time. The intended application is relevant and the two-stage workflow is easy to understand. Nevertheless, the experimental report lacks the definitions and controls needed to treat the score differences as scientific evidence.

### Strong Aspects

1. The work targets a meaningful cultural-heritage and information-access application.
2. The pipeline separates fast internal matching from broader web retrieval, which is a reasonable engineering design.
3. The experiment includes European and Asian art, including Vietnamese works, rather than evaluating only one cultural subset [Page 10].
4. Single-agent, debate-without-arbiter, and multiple-arbiter conditions provide the beginnings of a useful comparative design.
5. Response time is reported, making the quality–latency trade-off visible.

### Recommended Changes

1. Redesign and fully define the primary evaluation. Specify whether correctness is measured per artwork or per field (title, artist, style, period, etc.), how ground truth is created, how free-text outputs are matched, who judges them, and exactly how accuracy becomes a five-point score. Publish raw correct/incorrect counts and anonymized evaluation records.
2. Resolve all numerical and scenario inconsistencies. Scenario A is reported as 4.83 in the abstract/Table 2 and 4.65 in the narrative. Table 1 uses A–E, G, H, whereas Table 2 uses A–G. Model names also vary between GPT-4 and GPT-4o. These must be corrected from source logs.
3. Add controlled baselines and ablations. A debate configuration uses more model calls and computation than a single agent. Compare against repeated single-agent sampling, self-consistency, majority vote, same-model debate, matched token/context budgets, debate without web retrieval, and fixed retrieved evidence. This is necessary to attribute gains to debate rather than additional compute or model capability.
4. Report complete reproducibility details: training database, class distribution, split, duplicate checks, ResNet layer/optimizer/learning rate/epochs/augmentations, DINOv2 variant, threshold tuning, prompts, debate turns, arbiter rubric, temperatures, APIs, model versions, and execution dates.
5. Disaggregate results by field, internal versus web path, region/style, and image condition. Report repeated runs, uncertainty, statistical comparisons, failure cases, hallucination/source-citation accuracy, and inter-annotator agreement.
6. Remove or qualify unsupported claims, including pioneering deployment and descriptions of undisclosed Google internals. Discuss source provenance, copyright, API stability, cost, latency, and the risk that web duplicates make recognition artificially easy.

---

## Remarks for TPC Member

The paper integrates internal image matching, web retrieval, and multi-agent debate for artwork information extraction. Its strongest aspect is a relevant multimodal application with several agent configurations and explicit latency reporting. The primary concern is fatal for the current evidence: the five-point accuracy score and ground truth are undefined, Scenario A has contradictory values, and scenario identifiers do not align across tables. Furthermore, the comparison does not control for extra model calls or compute, so it cannot attribute gains to debate. I consider the evaluation flaw fundamental in the present version, although the application direction could support a substantially redesigned study. Based on the current evidence, I recommend Strong Reject. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 1/5

**Bằng chứng:**  
Thực nghiệm dùng 100 tác phẩm và bảy cấu hình [Mục 4; S4-C1], nhưng điểm “accuracy” năm mức không có quy tắc quy đổi, đơn vị đánh giá, cách xây dựng ground truth, quy tắc matching hoặc quy trình annotator. Scenario A là 4,83 trong abstract và Bảng 2 nhưng lại là 4,65 trong phần diễn giải; nhãn scenario cũng khác nhau giữa Bảng 1 và 2 [S1-C1, S4-C1–S4-C2].

**Giải thích:**  
Vì outcome chính chưa được định nghĩa và còn mâu thuẫn nội bộ, thực nghiệm không thể xác nhận đáng tin cậy rằng debate cải thiện accuracy hoặc reliability.

### Tính nguyên bản / tính mới — 2/5

**Bằng chứng:**  
Hệ thống tích hợp matching bằng ResNet50/DINOv2, Google image search, tranh luận ChatGPT/Gemini và arbiter [Mục 3; S3-C1–S3-C2]. Đây là các thành phần đã có; protocol debate chưa được hình thức hóa hoặc phân biệt chặt chẽ với multi-agent/self-critique trước đây.

**Giải thích:**  
Ứng dụng cho nghệ thuật thú vị, nhưng bằng chứng về phương pháp khoa học mới hoặc vị thế tiên phong là chưa đủ.

### Chất lượng trình bày — 2/5

**Bằng chứng:**  
Pipeline tổng thể có thể hiểu được, nhưng bài có nhiều tuyên bố quảng bá lặp lại, mô tả chưa được chứng minh về thuật toán nội bộ của Google, nhãn scenario không nhất quán và điểm số mâu thuẫn [Trang 7–11; S3-C2–S4-C2].

**Giải thích:**  
Cần sửa lớn về độ chính xác và tính nhất quán trước khi có thể đánh giá rõ đóng góp khoa học.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
Công trình nghiên cứu nhận dạng tác phẩm, multimodal retrieval, computer vision và hệ thống LLM đa agent.

**Giải thích:**  
Phạm vi venue chưa được cung cấp. Điểm phù hợp được ước lượng theo miền multimodal AI/computer vision/IR thể hiện trong bài, nơi chủ đề này có liên quan rõ ràng.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
Danh mục có các công trình nền tảng về đặc trưng thị giác, ResNet, CLIP, BLIP, LLaVA, DINOv2, LLM và một số dataset/hệ thống nghệ thuật [Tài liệu tham khảo; S6-C1].

**Giải thích:**  
Độ rộng ở mức đủ, nhưng literature về multi-agent debate và căn cứ trích dẫn cho một số tuyên bố hệ thống còn yếu; các tuyên bố về hệ thống thương mại/search mạnh hơn bằng chứng trích dẫn.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bài tạp chí cần ground truth và metric rõ ràng, phương pháp tái lập được, ablation có kiểm soát, phân tích thống kê và cách trình bày claim–evidence chính xác hơn nhiều.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Quy trình có thể kết hợp nhận dạng hình ảnh, bằng chứng web và phản biện chéo giữa mô hình cho ứng dụng di sản văn hóa [Mục 3 và 5].

**Giải thích:**  
Hướng đi có tiềm năng hợp lý, nhưng kết quả hiện tại chưa chứng minh debate tạo giá trị đáng tin cậy ngoài việc dùng thêm mô hình và tính toán.

### Khả năng triển khai của ý tưởng đề xuất — 2/5

**Bằng chứng:**  
Bài tuyên bố đã triển khai pipeline nhưng phụ thuộc nhiều mô hình độc quyền và Google search, thiếu chi tiết training/orchestration, và mất khoảng 151–157 giây cho mỗi truy vấn có arbiter [Bảng 2; S4-C2].

**Giải thích:**  
Có thể triển khai về nguyên tắc, nhưng khả năng tái lập, phụ thuộc dịch vụ, độ trễ, chi phí và độ tin cậy nguồn là rào cản thực tế lớn.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer về computer vision, multimodal retrieval, đánh giá LLM và phương pháp multi-agent, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Strong Reject

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Thực nghiệm trung tâm hiện không có khả năng kiểm chứng tuyên bố chính: outcome và ground truth chưa được định nghĩa, các con số mâu thuẫn, và so sánh không kiểm soát số mô hình, context hay compute bổ sung. Đây là vấn đề nền tảng về tính hợp lệ khoa học của bản thảo hiện tại, dù hướng ứng dụng có tiềm năng tương lai.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài đề xuất pipeline truy hồi thông tin từ ảnh tác phẩm nghệ thuật. Hệ thống thử nhận dạng nội bộ bằng ResNet50 fine-tuned và cosine similarity, chuyển sang Google image search khi không có match, rồi dùng ChatGPT và Gemini để trích xuất/tranh luận trước khi arbiter chọn đáp án. Bảy cấu hình được đánh giá trên 100 tác phẩm; debate có arbiter nhận điểm tổng hợp cao hơn single-agent nhưng chậm hơn. Ứng dụng có liên quan và quy trình hai giai đoạn dễ hiểu. Tuy nhiên, báo cáo thực nghiệm thiếu định nghĩa và kiểm soát cần thiết để xem khác biệt điểm số là bằng chứng khoa học.

### Điểm mạnh

1. Công trình hướng đến ứng dụng có ý nghĩa cho di sản văn hóa và tiếp cận thông tin.
2. Việc tách matching nội bộ nhanh khỏi web retrieval rộng hơn là thiết kế kỹ thuật hợp lý.
3. Thực nghiệm bao gồm nghệ thuật châu Âu và châu Á, trong đó có tác phẩm Việt Nam, thay vì chỉ một nhóm văn hóa [Trang 10].
4. Các điều kiện single-agent, debate không arbiter và nhiều arbiter là khởi đầu cho thiết kế so sánh hữu ích.
5. Bài báo cáo response time, giúp nhìn thấy trade-off chất lượng–độ trễ.

### Các nội dung cần chỉnh sửa

1. Thiết kế lại và định nghĩa đầy đủ đánh giá chính. Cần nêu correctness được đo theo tác phẩm hay từng field, ground truth được tạo thế nào, output tự do được matching ra sao, ai chấm và accuracy được đổi sang thang 5 bằng công thức nào. Nên công bố số đúng/sai thô và bản ghi đánh giá đã ẩn danh.
2. Giải quyết mọi mâu thuẫn số liệu và scenario. Scenario A là 4,83 trong abstract/Bảng 2 nhưng 4,65 trong diễn giải. Bảng 1 dùng A–E, G, H trong khi Bảng 2 dùng A–G. Tên model cũng đổi giữa GPT-4 và GPT-4o. Cần sửa từ log nguồn.
3. Bổ sung baseline và ablation có kiểm soát. Debate dùng nhiều model call và compute hơn single agent. Hãy so với repeated single-agent sampling, self-consistency, majority vote, same-model debate, token/context budget tương đương, debate không web retrieval và retrieved evidence cố định.
4. Báo cáo đầy đủ training database, class distribution, split, kiểm tra duplicate, layer ResNet, optimizer, learning rate, epoch, augmentation, biến thể DINOv2, tuning threshold, prompt, số vòng debate, rubric arbiter, temperature, API, model version và ngày chạy.
5. Phân rã kết quả theo field, đường internal/web, vùng/style và điều kiện ảnh. Báo cáo repeated runs, độ bất định, kiểm định paired, failure case, độ chính xác hallucination/trích nguồn và inter-annotator agreement.
6. Loại bỏ hoặc làm mềm tuyên bố thiếu căn cứ, gồm vị thế tiên phong và mô tả thuật toán nội bộ không công khai của Google. Cần thảo luận provenance, copyright, độ ổn định API, chi phí, độ trễ và nguy cơ ảnh trùng trên web khiến nhận dạng quá dễ.

---

## Nhận xét dành cho TPC Member

Bài tích hợp internal image matching, web retrieval và multi-agent debate để trích xuất thông tin tác phẩm. Điểm mạnh nhất là ứng dụng multimodal có ý nghĩa, nhiều cấu hình agent và báo cáo độ trễ rõ. Quan ngại chính mang tính chí tử đối với bằng chứng hiện tại: điểm accuracy năm mức và ground truth chưa được định nghĩa, Scenario A có giá trị mâu thuẫn và mã scenario không khớp giữa các bảng. Ngoài ra, so sánh không kiểm soát số model call/compute bổ sung nên không thể quy kết lợi ích cho debate. Tôi xem lỗi đánh giá là nền tảng trong bản hiện tại, dù hướng ứng dụng có thể tạo ra một nghiên cứu tốt nếu được thiết kế lại đáng kể. Với bằng chứng hiện có, tôi khuyến nghị Strong Reject. Độ tự tin reviewer: 4/5.
