# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 4/5

**Evidence:**  
The study enforces pre-specified filtering rules, repository-wise temporal splitting (371 train, 134 validation, 225 test PRs across 14 repos [Section 4.1, Table 3]), paired bootstrap intervals, and a two-cohort outcome audit [Section 4.2, Section 5.1]. It reports negative results transparently (Hybrid PR-AUC 0.555 matches C2 complexity 0.555, delta < 0.001 [-0.053, 0.052] [Table 5]).

**Explanation:**  
The methodology is exceptionally disciplined for an empirical software engineering study: it avoids data leakage via temporal splitting, explicitly models proxy label noise, and resists overclaiming. Minor limitations include relying on a 30-day commit keyword proxy rather than ground-truth defect links and 100/730 PRs suffering file analyzer errors (handled by zero-fallback).

### Originality — 3/5

**Evidence:**  
The individual metrics (churn C1, cyclomatic complexity C2, ESLint warnings C3, ownership/touches C4) and classification algorithms (Logistic Regression, Random Forest, LightGBM) are established in MSR literature [Section 2, Section 3.2].

**Explanation:**  
The novelty does not stem from new algorithms or feature formulations, but rather from framing developer unfamiliarity as a falsifiable hypothesis, conducting a multi-cohort replication test, and establishing an inspectable negative feasibility result that cautions against blind ML deployment for code review triage.

### Quality of writing — 4/5

**Evidence:**  
The manuscript is concisely organized with clear tables (Tables 1-7), diagrams (Figure 1, Figure 2), explicit mathematical definitions (Equations 1-7), and thorough threats-to-validity disclosures [Section 7].

**Explanation:**  
The presentation is rigorous, technically precise, and objective. Information density is high, but the prose remains easily readable and adheres strictly to evidence-based scientific reporting.

### Topical suitability — 5/5

**Evidence:**  
The topic focuses on pull request review prioritization, mining software repositories (MSR), just-in-time quality assurance, and empirical software engineering [Section 1, Section 2].

**Explanation:**  
The manuscript is an ideal fit for software engineering and software maintenance venues, directly addressing core challenges in code review processes, developer experience, and triage automation.

### Completeness of References — 4/5

**Evidence:**  
The paper cites 21 highly relevant works covering modern code review [1, 8, 13], JIT defect prediction [6, 9, 11, 20, 21], ownership/experience [12, 17], static analysis [18, 19], SZZ dataset pitfalls [3, 15], and statistical methods [2, 14, 16].

**Explanation:**  
The reference list is well-curated and integrates foundational empirical SE literature directly into the study design. Broadening the references to include recent LLM-assisted code review triage benchmarks would further enhance completeness.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
While methodologically sound as a conference feasibility study, journal publication would require addressing key limitations: extending beyond JavaScript/TypeScript to multiple languages, prospective industrial validation in active teams, replacing snapshot static analysis with introduced-warning deltas, and connecting predictions to verified defects rather than 30-day keyword commit proxies.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
The paper outlines a concrete blueprint for local policy validation, inspectable queuing interfaces, and pre-registered contextual metrics (e.g., recency-weighted unfamiliarity) [Section 6, Section 9].

**Explanation:**  
While the empirical conclusion advises against deploying complex ML rankers over simple heuristics, the methodological paradigm of transparent, budget-aware, multi-cohort auditing provides strong methodological guidance for future SE triage research.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
The pipeline relies on standard Git diffs, AST parsing, ESLint static analysis, and lightweight linear/tree models with zero-fallback handling [Section 3.1, Section 3.2].

**Explanation:**  
The indicators are computationally inexpensive and easily integrated into standard continuous integration (CI) / code review workflows (e.g., GitHub Actions), making local execution highly practical.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence rather than fabricated human professional experience.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The manuscript presents a rigorous, honest, and well-executed empirical study with an exemplary negative result: complex expert-informed ML models do not outperform simple cyclomatic complexity (C2) on PR triage. With pre-specified inclusion rules, temporal splitting, extensive sensitivity analysis, and commendable transparency regarding threats to validity, the paper makes a solid empirical contribution to software engineering.

---

## Remarks to the Authors

### Brief Summary

The paper investigates DevCARE-SE, an expert-informed pull request review prioritization framework combining code churn (C1), touched-method complexity (C2), static findings (C3), and file-conditioned author unfamiliarity (C4). Evaluated on 730 PRs across 14 JavaScript/TypeScript repositories using strict temporal splits and multi-cohort auditing, the study demonstrates that neither machine learning rankers nor author unfamiliarity achieve stable predictive gains over standalone touched-method cyclomatic complexity (C2). The authors frame this as a valuable negative feasibility finding and advocate for inspectable local policy evaluation.

### Strong Aspects

1. Methodological rigor: Employs pre-specified eligibility rules, strict repository-wise temporal splits (371 train, 134 validation, 225 test), paired bootstrap intervals, and LORO cross-validation to prevent data leakage.
2. Honest reporting of negative results: Transparently reports that machine learning and developer unfamiliarity fail to beat simple cyclomatic complexity (C2 PR-AUC 0.555 vs Hybrid 0.555), avoiding overclaiming.
3. Thorough outcome auditing and sensitivity: Evaluates outcome proxy label noise via independent external AI-assisted audits, budget-level queues (top 5%, 10%, 20%), and 20,000 noise simulation scenarios.
4. Comprehensive artifact disclosure: Provides replication SHA-256 manifests, locked dataset splits, and baseline scripts.

### Recommended Changes

1. Address analyzer error distribution: Explain why repository R04 had a 100% analyzer error rate (19/19 PRs) and discuss the potential bias introduced by zero-fallback vs complete-case filtering in Section 4.1 and Section 7.
2. Clarify static analysis delta vs snapshot: Explicitly emphasize earlier in Section 3.2 why C3 uses full-snapshot ESLint warnings rather than introduced-warning deltas, and detail how future iterations will resolve base-commit diagnostics.
3. Expand discussion on author identity matching: Discuss the implications of not merging developer aliases/identities across commits on the calculation of unfamiliarity (C4).
4. Qualify external validity of expert panel: Expand on how relying solely on a five-member panel of academic lecturers/researchers impacts generalizability to industrial code review practices.

---

## Remarks for TPC Member

The paper addresses pull request review prioritization using an expert-informed multi-indicator framework (DevCARE-SE) evaluated on 730 PRs across 14 JS/TS repositories. The strongest aspect is its exceptional empirical discipline: strict temporal splitting, multi-cohort validation, budget sensitivity, and honest reporting of a clean negative result (touched-method cyclomatic complexity C2 matches or beats learned hybrid rankers with PR-AUC 0.555). The primary concern is reliance on a 30-day keyword commit proxy for corrective activity and snapshot static warnings, but these limitations are openly audited, analyzed under label noise, and bounded in threats to validity. I consider these limitations moderate and properly handled. The paper provides a valuable sanity check for the software engineering community. Reviewer confidence: 4/5. Recommendation: Accept.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 4/5

**Bằng chứng:**  
Nghiên cứu áp dụng quy tắc lọc xác định trước, phân chia thời gian theo từng kho mã (371 train, 134 validation, 225 test trên 14 repo [Mục 4.1, Bảng 3]), khoảng tin cậy bootstrap cặp và kiểm toán nhãn qua hai tập thuần tập [Mục 4.2, Mục 5.1]. Kết quả phủ định được báo cáo minh bạch (PR-AUC của Hybrid 0.555 bằng đúng độ phức tạp C2 0.555, chênh lệch < 0.001 [-0.053, 0.052] [Bảng 5]).

**Giải thích:**  
Phương pháp nghiên cứu đặc biệt chặt chẽ đối với một nghiên cứu thực nghiệm trong kỹ nghệ phần mềm: tránh rò rỉ dữ liệu qua chia tập theo thời gian, mô hình hóa rõ ràng nhiễu nhãn proxy và không phóng đại kết luận. Hạn chế nhỏ là phụ thuộc vào nhãn proxy từ khóa 30 ngày thay vì liên kết lỗi thực tế và 100/730 PR bị lỗi bộ phân tích tệp (xử lý bằng fallback về 0).

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
Các chỉ số thành phần (churn C1, độ phức tạp C2, cảnh báo ESLint C3, lịch sử chạm tệp C4) và mô hình học máy (Hồi quy Logistic, Random Forest, LightGBM) đều là các thành phần đã phổ biến trong tài liệu MSR [Mục 2, Mục 3.2].

**Giải thích:**  
Tính mới không đến từ thuật toán hay công thức đặc trưng mới, mà nằm ở việc định hình mức độ chưa quen mã của tác giả như một giả thuyết cần kiểm chứng, thực hiện kiểm thử lặp lại trên nhiều thuần tập và thiết lập kết quả thực nghiệm phủ định có thể kiểm chứng được.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
Bản thảo được tổ chức súc tích với các bảng số liệu rõ ràng (Bảng 1-7), sơ đồ trực quan (Hình 1, Hình 2), định nghĩa toán học tường minh (Công thức 1-7) và phần thảo luận nguy cơ đối với tính hợp lệ rất đầy đủ [Mục 7].

**Giải thích:**  
Cách trình bày chuẩn mực, chính xác về mặt kỹ thuật và khách quan. Mật độ thông tin cao nhưng văn phong mạch lạc và tuân thủ nghiêm ngặt chuẩn mực báo cáo khoa học dựa trên bằng chứng.

### Mức độ phù hợp chủ đề — 5/5

**Bằng chứng:**  
Chủ đề tập trung vào ưu tiên đánh giá pull request, khai phá kho mã nguồn (MSR), đảm bảo chất lượng just-in-time và kỹ nghệ phần mềm thực nghiệm [Mục 1, Mục 2].

**Giải thích:**  
Bản thảo hoàn toàn phù hợp với các hội nghị/tạp chí về kỹ nghệ phần mềm và bảo trì phần mềm, giải quyết trực tiếp các thách thức cốt lõi trong quy trình đánh giá mã nguồn và tự động hóa điều phối PR.

### Mức độ đầy đủ của tài liệu tham khảo — 4/5

**Bằng chứng:**  
Bài báo trích dẫn 21 công trình tiêu biểu bao quát đánh giá mã nguồn hiện đại [1, 8, 13], dự đoán lỗi JIT [6, 9, 11, 20, 21], quyền sở hữu mã/kinh nghiệm [12, 17], phân tích tĩnh [18, 19], hạn chế của nhãn SZZ [3, 15] và phương pháp thống kê [2, 14, 16].

**Giải thích:**  
Danh mục tài liệu tham khảo được chọn lọc kỹ lưỡng, gắn kết chặt chẽ các nghiên cứu nền tảng về SE thực nghiệm vào thiết kế nghiên cứu. Việc bổ sung thêm các nghiên cứu gần đây về hỗ trợ đánh giá mã bằng LLM sẽ giúp danh mục hoàn thiện hơn.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Mặc dù phương pháp rất chặt chẽ đối với một bài báo hội nghị, việc xuất bản tạp chí đòi hỏi nghiên cứu mở rộng thêm: đánh giá đa ngôn ngữ ngoài JS/TS, thử nghiệm tiến cứu trên các nhóm phát triển thực tế, thay thế phân tích tĩnh snapshot bằng delta cảnh báo thực sự phát sinh và liên kết với lỗi đã xác minh thay vì chỉ dùng proxy từ khóa commit trong 30 ngày.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Bài báo phác thảo khuôn khổ rõ ràng cho việc kiểm định chính sách cục bộ, giao diện xếp hàng có thể kiểm tra được và các biến thể đặc trưng ngữ cảnh theo thời gian [Mục 6, Mục 9].

**Giải thích:**  
Mặc dù kết luận thực nghiệm khuyến nghị không nên vội vã triển khai các mô hình ML phức tạp thay thế heuristic đơn giản, phương pháp đánh giá minh bạch, kiểm toán đa thuần tập theo ngân sách review mang lại giá trị định hướng tốt cho các nghiên cứu tiếp theo.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
Quy trình dựa trên Git diff tiêu chuẩn, phân tích cú pháp AST, phân tích tĩnh ESLint và các mô hình tuyến tính/cây nhẹ nhàng với cơ chế xử lý fallback về 0 [Mục 3.1, Mục 3.2].

**Giải thích:**  
Các chỉ số có chi phí tính toán thấp và dễ dàng tích hợp vào quy trình CI/CD hoặc hệ thống đánh giá mã nguồn (như GitHub Actions), giúp việc triển khai cục bộ rất khả thi.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Bản thảo trình bày một nghiên cứu thực nghiệm chặt chẽ, trung thực và được thực hiện bài bản với kết quả phủ định mẫu mực: các mô hình ML phức tạp kết hợp chuyên gia không vượt trội hơn độ phức tạp cyclomatic đơn giản (C2) trong điều phối PR. Với các quy tắc lọc định trước, chia tập theo thời gian, phân tích độ nhạy sâu sắc và tính minh bạch cao, bài báo là một đóng góp thực nghiệm chất lượng cho ngành kỹ nghệ phần mềm.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo nghiên cứu DevCARE-SE, một khung ưu tiên đánh giá pull request dựa trên chuyên gia kết hợp code churn (C1), độ phức tạp của phương thức bị chạm đến (C2), cảnh báo phân tích tĩnh (C3) và mức độ chưa quen tệp của tác giả (C4). Được đánh giá trên 730 PR từ 14 kho mã JS/TS bằng phân chia thời gian nghiêm ngặt và kiểm toán đa thuần tập, nghiên cứu chứng minh rằng cả mô hình học máy lẫn chỉ số thiếu kinh nghiệm đều không mang lại cải thiện ổn định so với độ phức tạp cyclomatic đơn lẻ (C2). Các tác giả định vị đây là kết quả thực nghiệm phủ định có giá trị và đề xuất quy trình đánh giá chính sách cục bộ minh bạch.

### Điểm mạnh

1. Phương pháp luận chặt chẽ: Sử dụng quy tắc lọc xác định trước, phân chia thời gian theo repo (371 train, 134 val, 225 test), khoảng tin cậy bootstrap cặp và kiểm định chéo LORO nhằm ngăn ngừa rò rỉ dữ liệu.
2. Báo cáo trung thực kết quả phủ định: Minh bạch công bố việc học máy và đặc trưng thiếu kinh nghiệm không vượt qua được độ phức tạp cyclomatic đơn giản (C2 đạt PR-AUC 0.555 tương đương Hybrid 0.555), tránh phóng đại đóng góp.
3. Kiểm toán nhãn và phân tích độ nhạy sâu rộng: Đánh giá nhiễu nhãn proxy thông qua kiểm toán độc lập hỗ trợ bởi AI, phân tích theo ngân sách duyệt mã (top 5%, 10%, 20%) và mô phỏng 20.000 kịch bản nhiễu nhãn.
4. Minh bạch tài nguyên tái lập: Cung cấp đầy đủ mã băm SHA-256, dữ liệu phân chia đã khóa và mã nguồn thử nghiệm.

### Các nội dung cần chỉnh sửa

1. Làm rõ phân bố lỗi của bộ phân tích: Giải thích nguyên nhân repo R04 có tỷ lệ lỗi phân tích 100% (19/19 PR) và thảo luận nguy cơ sai lệch khi gán giá trị mặc định bằng 0 so với lọc trường hợp hoàn chỉnh trong Mục 4.1 và Mục 7.
2. Làm rõ phân tích tĩnh dạng snapshot so với delta: Nhấn mạnh sớm hơn trong Mục 3.2 lý do C3 sử dụng cảnh báo ESLint trên snapshot thay vì delta cảnh báo mới phát sinh, và hướng xử lý chẩn đoán commit gốc trong tương lai.
3. Mở rộng thảo luận về hợp nhất danh tính tác giả: Thảo luận ảnh hưởng của việc không gộp các bí danh/tài khoản git khác nhau của cùng một tác giả đối với việc tính toán chỉ số C4.
4. Lưu ý tính khái quát của hội đồng chuyên gia: Mở rộng phân tích về việc hội đồng chỉ gồm 5 giảng viên/nghiên cứu viên ảnh hưởng thế nào đến tính đại diện cho môi trường công nghiệp.

---

## Nhận xét dành cho TPC Member

Bài báo giải quyết bài toán ưu tiên đánh giá pull request bằng khung đa chỉ số kết hợp chuyên gia (DevCARE-SE) trên 730 PR thuộc 14 kho mã JS/TS. Điểm mạnh nhất là tính kỷ luật thực nghiệm mẫu mực: phân chia theo thời gian nghiêm ngặt, kiểm chứng đa thuần tập, phân tích ngân sách và công bố trung thực kết quả phủ định (độ phức tạp C2 đạt PR-AUC 0.555 tương đương hoặc tốt hơn mô hình học máy lai). Hạn chế chính là việc sử dụng nhãn proxy từ khóa commit 30 ngày và cảnh báo phân tích tĩnh dạng snapshot, nhưng các tác giả đã kiểm toán kỹ lưỡng, mô phỏng nhiễu nhãn và thảo luận đầy đủ trong phần nguy cơ đối với tính hợp lệ. Tôi đánh giá hạn chế này ở mức vừa phải và đã được xử lý thỏa đáng. Bản thảo là một nghiên cứu thực nghiệm giá trị đối với cộng đồng kỹ nghệ phần mềm. Độ tự tin của reviewer: 4/5. Khuyến nghị: Accept.
