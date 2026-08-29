# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 4/5

**Evidence:**  
The authors implement a locked 730-PR multi-cohort benchmark across 14 repositories [Section 4.1, Table 2], use strict repository-wise temporal splitting (371 train, 134 validation, 225 test) [Section 4.3], conduct manual audits with Cohen's kappa estimation [Section 4.2], and test robustness via 20,000 label-noise simulations and cluster bootstraps [Section 5, Table 5, Figure 2].

**Explanation:**  
The study demonstrates high methodological rigor for an empirical software engineering paper. Rather than overclaiming, the authors honestly highlight negative feasibility results (Hybrid Logistic ties C2 at PR-AUC 0.555 with paired interval [-0.053, 0.052]). Minor limitations include relying on a 30-day commit-message proxy outcome with moderate pre-adjudication agreement (κ=0.178) and handling 100 PRs with file-level analyzer failures via zero-fallback.

### Originality — 3/5

**Evidence:**  
The paper formulates an expert-informed combination framework across four known indicator families [Section 3.2, Equations 1-6] and provides an empirical refutation of the assumption that ML/developer-familiarity components inherently improve PR triage over touched complexity [Section 5.1-5.3].

**Explanation:**  
The individual metrics (churn, McCabe cyclomatic complexity, ESLint warnings, file commit count) are standard in the MSR/defect prediction literature. However, the conceptual formulation of treating developer context as a testable empirical hypothesis rather than an assumed enhancement, alongside a rigorous multi-cohort negative feasibility evaluation, provides moderate originality and strong empirical value.

### Quality of writing — 4/5

**Evidence:**  
The manuscript is well-structured with clear research questions (RQ1-RQ3) [Section 1], explicit mathematical definitions of all indicators [Section 3.2], a clear data funnel [Figure 1], and comprehensive reporting of uncertainties and threats to validity [Section 7].

**Explanation:**  
The writing is concise, technically precise, and refreshingly transparent regarding limitations, negative outcomes, and statistical nuances. The inclusion of the Research-Question-to-Evidence map [Table 4] and clear tabular/graphical summaries makes the paper easy to follow and evaluate.

### Topical suitability — 5/5

**Evidence:**  
The paper directly addresses pull request code review prioritization, human-in-the-loop developer tools, and empirical evaluation of change-level quality indicators [Section 1, Section 2].

**Explanation:**  
The topic is an ideal fit for software engineering venues focusing on code review, empirical software engineering, mining software repositories (MSR), and human-centric software engineering tools.

### Completeness of References — 4/5

**Evidence:**  
The paper cites 21 key works spanning seminal JIT defect prediction (Mockus & Weiss, Kamei et al., Pascarella et al.), code ownership (Rahman & Devanbu), code review practices (Bacchelli & Bird, Rigby & Bird, McIntosh et al.), SZZ data collection issues (Herbold et al.), and effort-aware ranking (Yang et al.) [Section 2, References 1-21].

**Explanation:**  
The literature coverage is solid, balanced, and accurately supports the methodological foundation and baseline selections. A few additional recent references on LLM-assisted code review triage could further enrich future context, but current references are adequate and pertinent.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
While methodologically sound as a conference feasibility study, the work is not yet mature enough for an archival journal. It requires prospective real-world deployment in active development teams, mitigation of the static analyzer failure rate (13.7% of PRs), evaluation of delta-based static analysis, and longitudinal tracking beyond heuristic commit-message proxies.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
The framework promotes a reproducible evaluation methodology that guards against deploying unnecessarily complex ML models over simple complexity heuristics (C2) [Section 6, Section 9].

**Explanation:**  
While the negative empirical finding indicates that the specific combination of C1-C4 does not unlock breakthrough predictive accuracy, the paper's transparent evaluation paradigm and local validation protocol provide a sound blueprint for future empirical software engineering research.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
The four indicators (C1-C4) rely on lightweight Git history parsing, AST function range cyclomatic complexity calculation, and standard ESLint execution [Section 3.1, Section 3.2], and replication artifacts with SHA-256 manifests are provided [Section 8].

**Explanation:**  
The approach is computationally lightweight, inspectable, and easily integrated into continuous integration (CI) or GitHub Action review triage pipelines. The authors acknowledge tool failure caveats (100 PRs encountered analyzer errors) and properly recommend human override.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence rather than human professional experience.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The manuscript is an exemplary empirical software engineering study that adheres to rigorous scientific standards. By refusing to force a positive narrative and rigorously establishing that complex ML and author familiarity heuristics do not consistently beat touched-method complexity (C2), the authors deliver an essential, sobering contribution to the code review and JIT quality assurance literature.

---

## Remarks to the Authors

### Brief Summary

The paper investigates the feasibility of DevCARE-SE, an expert-informed framework combining four explainable indicators (code churn C1, touched-method complexity C2, static findings C3, and author unfamiliarity C4) with linear and tree-based machine learning rankers to prioritize pull requests for review. Evaluated on a locked dataset of 730 JavaScript/TypeScript PRs across 14 repositories using temporal splits, the empirical results show that neither machine learning nor developer familiarity provides a statistically reliable advantage over touched-method complexity alone (both reaching PR-AUC 0.555). The study provides valuable negative findings, detailed label audit analyses, and budget-aware evaluations.

### Strong Aspects

1. Rigorous empirical design utilizing repository-wise temporal splits (371 train, 134 validation, 225 test), pre-specified eligibility rules, and locked multi-cohort evaluation [Section 4.1, Section 4.3].
2. Exemplary scientific honesty in reporting negative feasibility results, clearly demonstrating through paired bootstrap intervals and 20,000 label-noise simulations that complex ML models do not outperform simple touched-method complexity (C2) [Section 5.1, Table 5, Figure 2].
3. Thorough outcome auditing with two blinded external reviewers estimating proxy precision (0.754) and recall (0.538), while transparently disclosing low pre-adjudication agreement (κ=0.178) [Section 4.2, Section 5].
4. Actionable evaluation across practical review queue budgets (Top 5%, 10%, 20%), macro repository splits, and Leave-One-Repository-Out (LORO) settings [Section 5.3, Table 7].

### Recommended Changes

1. Address analyzer failure handling: 100 out of 730 PRs (13.7%) encountered file-level AST/ESLint failures (e.g., 100% in R04 and 29% in R14) and were assigned zero fallbacks [Section 4.1, Section 7]. Clarify how this missing-not-at-random pattern affects the reliability of C2 and C3 in production environments.
2. Expand the discussion on C3 static analysis limitations: C3 currently measures snapshot findings rather than introduced warning deltas due to missing base-snapshot data in legacy PRs [Section 6]. Provide a concrete roadmap or pilot sample showing how warning deltas alter predictive power.
3. Elaborate on the inverse association of author unfamiliarity (C4 ROC-AUC 0.401) [Section 5.2]: discuss how confounding by developer activity levels (e.g., core maintainers making more changes and introducing more fix-inducing commits) can be statistically controlled in future iterations.
4. Detail the external AI assistance in manual audits [Section 4.2, Section 7]: document the prompts or guidelines provided to the external annotators to improve audit reproducibility.

---

## Remarks for TPC Member

The paper addresses pull request review prioritization using an expert-informed multi-indicator framework (DevCARE-SE). Its strongest aspect is exemplary empirical rigor and scientific honesty: the authors thoroughly evaluate a locked 730-PR dataset across 14 repositories using temporal splits and conclusively report a negative result—machine learning and author unfamiliarity do not reliably outperform simple touched-method complexity (C2). The main concerns are proxy outcome noise (mitigated by explicit manual audits) and static analyzer failures on 13.7% of PRs. These concerns do not constitute fatal flaws and are properly acknowledged by the authors. Given the high methodological quality and the immense value of well-executed negative empirical studies in software engineering, I recommend Accept. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 4/5

**Bằng chứng:**  
Nhóm tác giả thiết lập tập dữ liệu cố định gồm 730 PR từ 14 kho mã nguồn qua hai tập thuần tập [Mục 4.1, Bảng 2], áp dụng phân chia thời gian theo từng kho lưu trữ (371 huấn luyện, 134 kiểm định, 225 kiểm thử) [Mục 4.3], thực hiện kiểm định nhãn thủ công kèm đo lường Cohen's kappa [Mục 4.2], và đánh giá độ bền vững qua 20.000 kịch bản mô phỏng nhiễu nhãn cùng bootstrap phân cụm [Mục 5, Bảng 5, Hình 2].

**Giải thích:**  
Nghiên cứu thể hiện tính chặt chẽ cao về phương pháp trong kỹ nghệ phần mềm thực nghiệm. Thay vì phóng đại kết quả, tác giả trung thực công bố các kết quả khả thi mang tính phủ định (Mô hình kết hợp Hybrid Logistic hòa C2 ở mức PR-AUC 0.555 với khoảng tin cậy cặp [-0.053, 0.052]). Điểm hạn chế nhỏ là việc phụ thuộc vào nhãn đại diện dựa trên từ khóa cam kết 30 ngày với độ đồng thuận trước phân xử thấp (κ=0.178) và 100 PR gặp lỗi phân tích tĩnh được gán giá trị 0 mặc định.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
Bài báo xây dựng khung kết hợp dựa trên chuyên gia từ bốn nhóm chỉ số đã biết [Mục 3.2, Công thức 1-6] và đưa ra phản biện thực nghiệm đối với giả định rằng ML hoặc độ quen thuộc của lập trình viên luôn cải thiện phân loại PR so với độ phức tạp mã nguồn bị chạm [Mục 5.1-5.3].

**Giải thích:**  
Các chỉ số thành phần (churn, độ phức tạp McCabe, cảnh báo ESLint, lịch sử chạm tệp) vốn quen thuộc trong y văn khai phá dữ liệu phần mềm. Tuy nhiên, việc đặt ngữ cảnh lập trình viên như một giả thuyết thực nghiệm cần kiểm chứng thay vì mặc định có lợi, kết hợp với quy trình đánh giá phủ định đa thuần tập chặt chẽ, mang lại tính mới ở mức vừa phải và giá trị thực nghiệm tốt.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
Bản thảo có cấu trúc chặt chẽ với các câu hỏi nghiên cứu rõ ràng (RQ1-RQ3) [Mục 1], công thức toán học minh bạch cho từng chỉ số [Mục 3.2], sơ đồ phễu lọc dữ liệu chi tiết [Hình 1], và thảo luận đầy đủ về các yếu tố đe dọa giá trị [Mục 7].

**Giải thích:**  
Cách trình bày súc tích, chính xác về mặt kỹ thuật và rất minh bạch về các hạn chế, kết quả phủ định và chi tiết thống kê. Bảng ánh xạ câu hỏi nghiên cứu - bằng chứng [Bảng 4] cùng các bảng biểu, đồ thị trực quan giúp người đọc dễ theo dõi và đánh giá.

### Mức độ phù hợp chủ đề — 5/5

**Bằng chứng:**  
Bài báo tập trung trực tiếp vào việc ưu tiên đánh giá pull request, công cụ hỗ trợ lập trình viên có sự tham gia của con người, và đánh giá thực nghiệm các chỉ số chất lượng ở cấp độ thay đổi [Mục 1, Mục 2].

**Giải thích:**  
Chủ đề hoàn toàn phù hợp với các hội nghị kỹ nghệ phần mềm chuyên sâu về code review, kỹ nghệ phần mềm thực nghiệm, khai phá kho lưu trữ mã nguồn (MSR) và công cụ phần mềm hướng lập trình viên.

### Mức độ đầy đủ của tài liệu tham khảo — 4/5

**Bằng chứng:**  
Bài báo trích dẫn 21 công trình tiêu biểu bao gồm dự đoán lỗi JIT (Mockus & Weiss, Kamei et al., Pascarella et al.), quyền sở hữu mã nguồn (Rahman & Devanbu), thực hành duyệt mã (Bacchelli & Bird, Rigby & Bird, McIntosh et al.), hạn chế của thuật toán SZZ (Herbold et al.), và xếp hạng tối ưu hóa nỗ lực (Yang et al.) [Mục 2, Tài liệu tham khảo 1-21].

**Giải thích:**  
Danh mục tài liệu tham khảo vững chắc, cân đối và hỗ trợ chính xác cho cơ sở phương pháp luận cũng như việc lựa chọn mô hình cơ sở. Bổ sung thêm một số nghiên cứu gần đây về duyệt mã có hỗ trợ của LLM có thể mở rộng thêm bối cảnh, nhưng danh mục hiện tại đã đầy đủ và thỏa đáng.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Mặc dù phương pháp luận rất vững vàng cho một bài báo hội nghị, công trình chưa đủ độ chín cho một tạp chí chuyên ngành. Bài báo cần mở rộng thử nghiệm triển khai thực tế trên các đội ngũ phát triển, khắc phục tỷ lệ lỗi của công cụ phân tích tĩnh (13,7% PR), đánh giá cảnh báo tĩnh theo dạng vi sai (delta), và theo dõi dài hạn thay vì chỉ dựa vào nhãn đại diện qua từ khóa cam kết.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
Khung nghiên cứu thúc đẩy một phương pháp luận đánh giá có khả năng tái lập, giúp ngăn chặn việc triển khai các mô hình ML phức tạp không cần thiết thay cho các luật đơn giản như độ phức tạp cyclomatic (C2) [Mục 6, Mục 9].

**Giải thích:**  
Mặc dù kết quả thực nghiệm phủ định cho thấy sự kết hợp cụ thể giữa C1-C4 không mang lại bước đột phá về độ chính xác dự đoán, mô hình đánh giá minh bạch và quy trình kiểm định cục bộ của bài báo cung cấp một khuôn mẫu tốt cho các nghiên cứu thực nghiệm tiếp theo.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
Bốn chỉ số (C1-C4) dựa trên việc phân tích lịch sử Git nhẹ, tính độ phức tạp cyclomatic qua AST và chạy ESLint tiêu chuẩn [Mục 3.1, Mục 3.2], kèm theo mã nguồn và dữ liệu tái lập có mã băm SHA-256 [Mục 8].

**Giải thích:**  
Giải pháp có chi phí tính toán nhẹ, dễ giải trình và có thể tích hợp trực tiếp vào quy trình CI hoặc GitHub Action để phân loại PR. Tác giả cũng thẳng thắn nêu rõ các trường hợp lỗi công cụ (100 PR gặp lỗi phân tích) và đề xuất duy trì quyền can thiệp của con người.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Bản thảo là một bài báo kỹ nghệ phần mềm thực nghiệm mẫu mực, tuân thủ các chuẩn mực khoa học nghiêm ngặt. Bằng việc không gượng ép kết quả tích cực và chứng minh một cách chặt chẽ rằng các mô hình học máy phức tạp cùng chỉ số quen thuộc mã nguồn không vượt trội hơn độ phức tạp cyclomatic (C2), các tác giả đã mang lại một đóng góp thực tế và có giá trị cao cho lĩnh vực duyệt mã và đảm bảo chất lượng JIT.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo nghiên cứu tính khả thi của DevCARE-SE, một khung phân loại dựa trên chuyên gia kết hợp bốn chỉ số giải thích được (code churn C1, độ phức tạp phương thức bị chạm C2, cảnh báo tĩnh C3 và độ thiếu quen thuộc của tác giả C4) cùng các mô hình học máy để ưu tiên duyệt pull request. Được đánh giá trên tập dữ liệu cố định gồm 730 PR JavaScript/TypeScript từ 14 kho lưu trữ theo phân chia thời gian, kết quả thực nghiệm chỉ ra rằng cả học máy lẫn độ quen thuộc của lập trình viên đều không tạo ra ưu thế thống kê vượt trội so với độ phức tạp phương thức đơn thuần (đều đạt PR-AUC 0.555). Nghiên cứu mang lại phát hiện phủ định giá trị, phân tích kiểm định nhãn chi tiết và đánh giá ngân sách xem xét thực tế.

### Điểm mạnh

1. Thiết kế thực nghiệm chặt chẽ áp dụng phân chia thời gian theo từng kho lưu trữ (371 huấn luyện, 134 kiểm định, 225 kiểm thử), quy tắc chọn lọc xác định trước và đánh giá đa thuần tập cố định [Mục 4.1, Mục 4.3].
2. Tính trung thực khoa học mẫu mực khi công bố kết quả khả thi phủ định, chứng minh rõ ràng qua khoảng tin cậy bootstrap cặp và 20.000 kịch bản mô phỏng nhiễu nhãn rằng mô hình ML phức tạp không vượt trội hơn độ phức tạp cyclomatic (C2) đơn giản [Mục 5.1, Bảng 5, Hình 2].
3. Quy trình kiểm định nhãn kỹ lưỡng với hai chuyên viên đánh giá độc lập ước lượng độ chuẩn xác (0.754) và độ thu hồi (0.538) của nhãn đại diện, đồng thời công khai độ đồng thuận trước phân xử còn thấp (κ=0.178) [Mục 4.2, Mục 5].
4. Đánh giá thực tế theo các ngưỡng ngân sách duyệt mã (Top 5%, 10%, 20%), phân chia macro theo kho lưu trữ và Leave-One-Repository-Out (LORO) [Mục 5.3, Bảng 7].

### Các nội dung cần chỉnh sửa

1. Làm rõ cách xử lý lỗi phân tích tĩnh: 100/730 PR (13,7%) gặp lỗi AST/ESLint ở cấp tệp (như 100% tại R04 và 29% tại R14) và được gán giá trị mặc định bằng 0 [Mục 4.1, Mục 7]. Cần giải thích rõ hơn việc thiếu dữ liệu không ngẫu nhiên này ảnh hưởng thế nào đến độ tin cậy của C2 và C3 khi triển khai thực tế.
2. Mở rộng thảo luận về hạn chế của chỉ số tĩnh C3: C3 hiện chỉ đo ảnh chụp tĩnh (snapshot) thay vì chênh lệch cảnh báo phát sinh (delta) do thiếu dữ liệu nhánh gốc ở tập legacy [Mục 6]. Tác giả nên bổ sung kế hoạch cụ thể hoặc mẫu thử nghiệm nhỏ để xem xét vi sai cảnh báo thay đổi lực dự đoán ra sao.
3. Phân tích sâu hơn mối tương quan nghịch của độ thiếu quen thuộc tác giả (C4 ROC-AUC 0.401) [Mục 5.2]: thảo luận cách kiểm soát thống kê đối với yếu tố gây nhiễu từ mức độ hoạt động của lập trình viên (như các maintainer hoạt động nhiều thường sửa nhiều và có nhiều commit sửa lỗi đi kèm).
4. Cung cấp thêm chi tiết về việc sử dụng AI hỗ trợ trong kiểm định nhãn thủ công [Mục 4.2, Mục 7]: ghi nhận các câu lệnh nhắc hoặc quy chuẩn đã cung cấp cho người thẩm định để tăng tính tái lập.

---

## Nhận xét dành cho TPC Member

Bài báo nghiên cứu bài toán ưu tiên duyệt pull request bằng khung kết hợp chỉ số dựa trên chuyên gia (DevCARE-SE). Điểm mạnh nhất của bài là tính chặt chẽ thực nghiệm và sự trung thực khoa học mẫu mực: nhóm tác giả đánh giá toàn diện trên 730 PR từ 14 kho mã nguồn theo phân chia thời gian và công bố kết quả phủ định rõ ràng—học máy và độ thiếu quen thuộc của tác giả không vượt trội một cách ổn định so với độ phức tạp cyclomatic (C2). Hạn chế chính nằm ở độ nhiễu của nhãn đại diện (đã được giảm thiểu qua kiểm định thủ công) và lỗi phân tích tĩnh trên 13,7% PR. Những vấn đề này không phải lỗi nghiêm trọng và đã được giải trình thỏa đáng. Với chất lượng phương pháp luận cao cùng giá trị to lớn của các nghiên cứu thực nghiệm phủ định chỉn chu trong kỹ nghệ phần mềm, tôi đề xuất Accept. Độ tự tin của reviewer: 4/5.
