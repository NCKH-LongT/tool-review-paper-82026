# Scientific Paper Review

# Part A — English Review

## Review Form

### Scientific quality — 3/5

**Evidence:**  
[Section 4.2, Page 4, Eq. 1; Section 7.1, Page 7, Table 2; Section 7.4, Page 9, Table 3; Section 9, Page 10]

**Explanation:**  
The study maintains strong methodological discipline regarding data partitioning (StratifiedGroupKFold by participant), metric definitions, and threshold calibration on validation data. However, scientific validity is fundamentally constrained by the weak-label formulation in Eq. (1), which introduces direct target-construction overlap with input features (e.g., explicit paste, max insert size). Consequently, the perfect F1=1.000 achieved by the tabular pipeline reflects heuristic rule reproduction rather than validated academic cheating detection. Furthermore, zero external generalization capability is demonstrated on PasteTrace (AUC=0.292, Specificity=0.000), and experiments rely on a single random seed without variance bounds.

### Originality — 3/5

**Evidence:**  
[Section 1, Page 2; Section 4.1, Page 3; Section 5.3, Page 5-6]

**Explanation:**  
The originality is moderate. The core algorithms (Isolation Forest, XGBoost, TreeSHAP, Mamba SSM) are standard and applied out-of-the-box. The conceptual contribution lies in defining a unified event schema across IDE logging tools and formulating a controlled empirical benchmark comparing tabular aggregation versus temporal sequence modeling for exam behavioral auditing.

### Quality of writing — 4/5

**Evidence:**  
[Section 1-10, Pages 1-11; Figure 1, Page 8; Tables 1-3, Pages 5, 7, 9]

**Explanation:**  
The manuscript is exceptionally well-written, logically structured, and transparent. The authors maintain a commendably objective tone, explicitly emphasizing the limitations of their weak-supervision setup, refusing to claim unverified cheating detection, and clearly documenting negative/domain-shift results.

### Topical suitability — 4/5

**Evidence:**  
[Section 1, Page 2; Section 3.1, Page 3]

**Explanation:**  
Venue scope was not explicitly provided. Topical suitability is estimated from the apparent research domain. The paper aligns well with educational data mining, AI in computer science education, software engineering analytics, and automated academic integrity verification.

### Completeness of References — 3/5

**Evidence:**  
[References 1-6, Page 11]

**Explanation:**  
The bibliography contains only 6 references. While it cites the primary tools and architectures utilized (PasteTrace, TaskTracker, IF, XGBoost, SHAP, Mamba), it omits broader related work in source code plagiarism detection (e.g., JPlag, MOSS), broader educational keystroke dynamics, and learning analytics literature.

### Would you recommend this paper for journal publication? — No

**Explanation:**  
The manuscript is not ready for journal publication due to the lack of human-verified ground truth labels, severe target-construction overlap in the primary dataset, complete failure of external domain generalization (AUC=0.292 on PasteTrace), and the absence of multi-seed statistical significance testing.

### Innovation potential of the proposed concept — 3/5

**Evidence:**  
[Section 5.3, Page 5-6; Section 8, Page 9-10; Section 9, Page 10]

**Explanation:**  
Applying linear-complexity selective state-space models (Mamba) to fine-grained IDE keystroke/paste logs is a promising direction for real-time exam auditing. However, realizing this potential requires overcoming the label quality bottleneck through verified ground-truth datasets and interpretable attention/state mechanisms.

### Implementation viability of the proposed concept — 4/5

**Evidence:**  
[Section 5.2-5.3, Pages 5-6; Section 6.2-6.3, Page 7; Section 7.2, Pages 7-8]

**Explanation:**  
The implementation is highly viable, computationally lightweight, and reproducible. Both branches require minimal resources (Mamba has 66k parameters and ~0.26 MB footprint; XGBoost runs in milliseconds). All preprocessing steps, schemas, and hyperparameter specifications are clearly documented.

### Indicate your personal expertise on the subject matter of the paper — 4/5

**Explanation:**  
This score represents AI reviewer domain familiarity and confidence rather than fabricated human professional experience.

### Overall recommendation — Accept

**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Decision rationale:**  
The paper provides a rigorous, transparent, and leakage-controlled empirical study comparing tabular aggregation and sequence modeling for IDE exam behavioral logs. Although the weak labels introduce severe heuristic overlap (preventing claims of true cheating detection), the authors thoroughly document this limitation, provide an open data contract, and offer valuable methodological insights and negative cross-domain findings for the educational data mining community.

---

## Remarks to the Authors

### Brief Summary

The paper investigates the detection of behavioral risk in programming examinations using IDE interaction logs. It proposes a unified schema for TaskTracker and PasteTrace datasets and benchmarks an explainable tabular pipeline (Isolation Forest + XGBoost + SHAP) against a selective state-space sequence model (Mamba). Using a strict participant-grouped split on 470 TaskTracker sessions, the tabular model achieves F1=1.000 and AUC=1.000 on weak labels, while Mamba attains F1=0.815 and AUC=0.979. The paper explicitly demonstrates that these metrics reflect the reproduction of rule-based weak labels rather than confirmed cheating, highlighting a severe drop in performance when transferred to PasteTrace (AUC=0.292).

### Strong Aspects

1. Methodological rigor in dataset splitting: The use of StratifiedGroupKFold grouped strictly by participant ensures that no subject's behavioral style leaks across training, validation, and test sets [Section 4.4, Table 1].
2. Exemplary scientific honesty and limitation analysis: The authors explicitly formulate the target-construction overlap issue in Eq. (1) and correctly refuse to interpret high test metrics as validated cheating detection [Section 4.2, Section 8].
3. Strict data contract and reproducible engineering: Clear artifact management (manifests, standardized predictions.csv, metrics.json, and lightweight Mamba architecture with 66k parameters) ensures full experimental traceability [Section 5.3, Section 6.1-6.3].
4. Transparent reporting of negative transfer results: Rather than hiding poor cross-domain generalization, the authors thoroughly analyze why the tabular model collapsed on PasteTrace (AUC=0.292, Specificity=0.000) due to schema and collection divergence [Section 7.1, Section 8].

### Recommended Changes

1. Conduct feature ablation to break target overlap: Remove features directly present in Eq. (1) (e.g., is_large_paste, max_paste_chars, explicit paste indicators) and evaluate whether Mamba or XGBoost can detect anomalous sessions using subtle timing, edit dynamics, and rhythm alone [Section 4.2, Section 9].
2. Evaluate multi-seed runs and report confidence intervals: The current results rely on a single random split (seed 42) with only 15 positive test cases; reporting mean ± standard deviation across at least 5 cross-validation folds is essential to confirm statistical stability [Section 4.4, Section 9].
3. Evaluate Mamba on the external PasteTrace dataset: Currently, only the tabular pipeline is evaluated on PasteTrace; running Mamba under the zero-shot external setup will provide a complete cross-domain comparative picture [Section 8, Section 9].
4. Standardize runtime benchmark environments: Measure both tabular and Mamba inference times on identical CPU/GPU hardware environments to avoid hardware-confounded runtime reporting [Section 7.2, Section 8].
5. Expand related work: Incorporate recent literature on source code similarity analysis, keystroke biometrics in educational environments, and sequence-based learning analytics [Section 3, Section References].

---

## Remarks for TPC Member

The paper addresses the detection of exam behavioral risk using IDE interaction logs, comparing a tabular IF + XGBoost + SHAP pipeline against a Mamba selective state-space sequence model on 470 TaskTracker sessions and 19 PasteTrace sessions. The strongest aspect is its exceptional methodological discipline (participant-level grouping, standardized data contracts) and commendable scientific integrity regarding target-construction circularity and catastrophic domain shift (AUC=0.292 on external transfer). The primary concern is the inherent limitation of evaluating on synthetic/weak heuristic labels without human-annotated ground truth and using only a single seed. I consider this issue moderate and inherent to exploratory educational log benchmarking. Given that the paper provides a clear baseline, reproducible artifacts, and avoids overclaiming, I recommend Accept for conference presentation. Reviewer confidence: 4/5.

# Part B — Đánh giá tiếng Việt

## Phiếu đánh giá

### Chất lượng khoa học — 3/5

**Bằng chứng:**  
[Mục 4.2, Trang 4, CT 1; Mục 7.1, Trang 7, Bảng 2; Mục 7.4, Trang 9, Bảng 3; Mục 9, Trang 10]

**Giải thích:**  
Nghiên cứu tuân thủ chặt chẽ kỷ luật phương pháp luận về phân chia dữ liệu (StratifiedGroupKFold theo thí sinh), định nghĩa chỉ số và hiệu chỉnh ngưỡng trên tập validation. Tuy nhiên, giá trị khoa học bị giới hạn cốt lõi bởi công thức gán nhãn yếu ở CT (1), gây ra sự trùng lặp trực tiếp giữa quy tắc gán nhãn mục tiêu và các đặc trưng đầu vào (như dán tường minh, độ dài chèn tối đa). Do đó, điểm F1=1.000 tuyệt đối của mô hình dạng bảng thực chất là tái hiện lại luật heuristic chứ không phải phát hiện gian lận thực tế. Ngoài ra, mô hình hoàn toàn mất khả năng tổng quát hóa trên tập ngoài PasteTrace (AUC=0.292, Specificity=0.000), và thử nghiệm chỉ thực hiện trên một seed duy nhất mà không có khoảng biến thiên thống kê.

### Tính nguyên bản / tính mới — 3/5

**Bằng chứng:**  
[Mục 1, Trang 2; Mục 4.1, Trang 3; Mục 5.3, Trang 5-6]

**Giải thích:**  
Tính nguyên bản ở mức trung bình. Các thuật toán cốt lõi (Isolation Forest, XGBoost, TreeSHAP, Mamba SSM) đều là các kỹ thuật chuẩn được áp dụng trực tiếp. Đóng góp ý tưởng nằm ở việc chuẩn hóa lược đồ sự kiện chung cho các công cụ ghi vết IDE và thiết lập một khung thử nghiệm đối chứng so sánh giữa tổng hợp dạng bảng và mô hình chuỗi thời gian để kiểm tra rủi ro hành vi thi.

### Chất lượng trình bày — 4/5

**Bằng chứng:**  
[Mục 1-10, Trang 1-11; Hình 1, Trang 8; Bảng 1-3, Trang 5, 7, 9]

**Giải thích:**  
Bản thảo được viết rất tốt, cấu trúc logic và cực kỳ minh bạch. Các tác giả duy trì văn phong khoa học khách quan đáng khen ngợi, nhấn mạnh rõ ràng các giới hạn của bài toán giám sát yếu, từ chối thổi phồng việc phát hiện gian lận thực tế và trình bày chi tiết các kết quả tiêu cực/lệch phân phối miền.

### Mức độ phù hợp chủ đề — 4/5

**Bằng chứng:**  
[Mục 1, Trang 2; Mục 3.1, Trang 3]

**Giải thích:**  
Phạm vi hội nghị không được cung cấp rõ ràng. Mức độ phù hợp chủ đề được ước lượng dựa trên lĩnh vực nghiên cứu. Bài báo hoàn toàn phù hợp với khai phá dữ liệu giáo dục, ứng dụng AI trong giảng dạy khoa học máy tính, phân tích kỹ nghệ phần mềm và kiểm định tính liêm chính học thuật.

### Mức độ đầy đủ của tài liệu tham khảo — 3/5

**Bằng chứng:**  
[Tài liệu tham khảo 1-6, Trang 11]

**Giải thích:**  
Danh mục tài liệu tham khảo chỉ gồm 6 bài báo. Dù đã trích dẫn đầy đủ các công cụ và kiến trúc chính được sử dụng (PasteTrace, TaskTracker, IF, XGBoost, SHAP, Mamba), danh mục này thiếu vắng các nghiên cứu mở rộng trong mảng phát hiện đạo văn mã nguồn (như JPlag, MOSS), động lực học gõ phím trong giáo dục và phân tích quá trình học tập.

### Có đề xuất bài báo cho xuất bản tạp chí không? — Không

**Giải thích:**  
Bản thảo chưa đủ độ chín muồi để xuất bản trên tạp chí khoa học do thiếu nhãn chuẩn thực tế được con người xác thực, sự trùng lặp nghiêm trọng trong quy tắc tạo nhãn yếu ở tập dữ liệu chính, sự thất bại hoàn toàn khi thử nghiệm ngoại suy (AUC=0.292 trên PasteTrace) và thiếu các kiểm định ý nghĩa thống kê trên nhiều seed ngẫu nhiên.

### Tiềm năng đổi mới của ý tưởng đề xuất — 3/5

**Bằng chứng:**  
[Mục 5.3, Trang 5-6; Mục 8, Trang 9-10; Mục 9, Trang 10]

**Giải thích:**  
Việc áp dụng mô hình không gian trạng thái chọn lọc độ phức tạp tuyến tính (Mamba) cho luồng log gõ phím/dán trong IDE là hướng đi giàu tiềm năng để giám sát phòng thi thời gian thực. Tuy nhiên, tiềm năng này chỉ có thể phát huy khi giải quyết được nút thắt chất lượng nhãn thông qua dữ liệu nhãn chuẩn thực tế và các cơ chế giải thích trạng thái mô hình.

### Khả năng triển khai của ý tưởng đề xuất — 4/5

**Bằng chứng:**  
[Mục 5.2-5.3, Trang 5-6; Mục 6.2-6.3, Trang 7; Mục 7.2, Trang 7-8]

**Giải thích:**  
Khả năng triển khai thực tế rất cao, nhẹ về tính toán và dễ tái lập. Cả hai nhánh đều tốn rất ít tài nguyên (Mamba chỉ có 66k tham số, kích thước ~0.26 MB; XGBoost suy luận chỉ mất vài mili-giây). Toàn bộ tiền xử lý, lược đồ dữ liệu và siêu tham số đều được mô tả chi tiết.

### Mức độ am hiểu chủ đề của reviewer — 4/5

**Giải thích:**  
Điểm này thể hiện mức độ am hiểu miền kiến thức và độ tự tin của AI reviewer khi đánh giá bài báo, không phải kinh nghiệm nghề nghiệp cá nhân của con người.

### Khuyến nghị tổng thể — Accept

**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  

**Giải thích quyết định:**  
Bài báo là một nghiên cứu thực nghiệm chặt chẽ, minh bạch và kiểm soát rò rỉ dữ liệu tốt, so sánh giữa tổng hợp dạng bảng và mô hình chuỗi trên log hành vi IDE. Mặc dù nhãn yếu tạo ra sự trùng lặp heuristic nghiêm trọng (không thể tuyên bố phát hiện gian lận thực sự), các tác giả đã mổ xẻ thấu đáo hạn chế này, xây dựng giao ước dữ liệu chuẩn mực và cung cấp các bài học kinh nghiệm cũng như kết quả phủ định ngoại miền giá trị cho cộng đồng nghiên cứu.

---

## Nhận xét gửi tác giả

### Tóm tắt ngắn

Bài báo nghiên cứu việc phát hiện rủi ro hành vi trong các kỳ thi lập trình dựa trên nhật ký tương tác IDE. Nghiên cứu đề xuất một lược đồ chuẩn hóa dữ liệu cho TaskTracker và PasteTrace, đồng thời đối chứng giữa luồng mô hình dạng bảng có giải thích (Isolation Forest + XGBoost + SHAP) với mô hình chuỗi không gian trạng thái chọn lọc (Mamba). Dựa trên phân chia nhóm theo thí sinh trên 470 phiên TaskTracker, mô hình dạng bảng đạt F1=1.000 và AUC=1.000 trên nhãn yếu, trong khi Mamba đạt F1=0.815 và AUC=0.979. Nhóm tác giả thẳng thắn chỉ ra rằng các chỉ số này phản ánh việc tái hiện quy tắc nhãn yếu thay vì phát hiện gian lận thực tế, đồng thời chỉ rõ sự suy giảm nghiêm trọng khi kiểm thử ngoại miền trên PasteTrace (AUC=0.292).

### Điểm mạnh

1. Kỷ luật phương pháp luận trong phân chia dữ liệu: Việc áp dụng StratifiedGroupKFold phân nhóm chặt chẽ theo thí sinh đảm bảo thói quen lập trình của cùng một người không bị rò rỉ giữa các tập huấn luyện, kiểm định và kiểm thử [Mục 4.4, Bảng 1].
2. Tính trung thực khoa học và phân tích giới hạn mẫu mực: Nhóm tác giả nêu rõ vấn đề trùng lặp xây dựng mục tiêu ở CT (1) và từ chối tuyên bố các chỉ số cao là phát hiện gian lận thực tế một cách chuẩn xác [Mục 4.2, Mục 8].
3. Giao ước dữ liệu chặt chẽ và kỹ nghệ có tính tái lập cao: Quản lý hiện vật thử nghiệm rõ ràng (tệp manifest, predictions.csv và metrics.json chuẩn hóa, kiến trúc Mamba nhỏ gọn 66k tham số) giúp việc đối soát hoàn toàn minh bạch [Mục 5.3, Mục 6.1-6.3].
4. Báo cáo minh bạch kết quả chuyển giao tiêu cực: Thay vì che giấu hiệu năng kém khi chuyển miền, tác giả phân tích chi tiết nguyên nhân mô hình sụp đổ trên PasteTrace (AUC=0.292, Specificity=0.000) do khác biệt công cụ thu thập và ngữ nghĩa nhãn [Mục 7.1, Mục 8].

### Các nội dung cần chỉnh sửa

1. Thực hiện ablation loại bỏ các đặc trưng trùng lặp mục tiêu: Loại bỏ các biến xuất hiện trực tiếp trong CT (1) (như is_large_paste, max_paste_chars, cờ paste tường minh) để đánh giá xem Mamba hay XGBoost có thể phát hiện rủi ro chỉ dựa trên thời gian, nhịp điệu và động lực chỉnh sửa hay không [Mục 4.2, Mục 9].
2. Bổ sung thử nghiệm trên nhiều seed và báo cáo khoảng tin cậy: Kết quả hiện tại phụ thuộc vào một seed duy nhất (seed 42) với chỉ 15 mẫu dương tính ở tập test; cần báo cáo giá trị trung bình ± độ lệch chuẩn qua ít nhất 5 fold kiểm định chéo để khẳng định độ tin cậy thống kê [Mục 4.4, Mục 9].
3. Đánh giá mô hình Mamba trên tập ngoài PasteTrace: Hiện chỉ có nhánh mô hình bảng được thử nghiệm trên PasteTrace; cần chạy Mamba trong cùng điều kiện để có bức tranh so sánh ngoại miền toàn diện [Mục 8, Mục 9].
4. Chuẩn hóa môi trường đo đạc thời gian thực thi: Đo lường thời gian huấn luyện/suy luận của cả hai mô hình trên cùng một cấu hình phần cứng CPU/GPU để tránh sai lệch do nền tảng [Mục 7.2, Mục 8].
5. Mở rộng tài liệu tham khảo: Bổ sung các nghiên cứu gần đây về phân tích tương đồng mã nguồn, sinh trắc học gõ phím trong giáo dục và phân tích quá trình học tập theo chuỗi [Mục 3, Mục Tài liệu tham khảo].

---

## Nhận xét dành cho TPC Member

Bài báo nghiên cứu phát hiện rủi ro hành vi thi lập trình từ log IDE, so sánh mô hình bảng IF + XGBoost + SHAP với mô hình chuỗi Mamba trên 470 phiên TaskTracker và 19 phiên PasteTrace. Điểm mạnh nhất là kỷ luật phương pháp luận chuẩn mực (phân nhóm theo thí sinh, giao ước dữ liệu chặt chẽ) và sự trung thực khoa học khi mổ xẻ tính trùng lặp của nhãn yếu và sự suy giảm ngoại miền (AUC=0.292 trên PasteTrace). Hạn chế chính là việc đánh giá dựa trên nhãn yếu heuristic chưa có nhãn chuẩn do con người gán và chỉ dùng 1 seed. Tôi đánh giá hạn chế này ở mức vừa phải và có thể chấp nhận được ở một bài báo hội nghị dạng khảo sát thực nghiệm. Nhờ tính tái lập cao và không thổi phồng kết quả, tôi đề xuất Accept. Độ tự tin của reviewer: 4/5.
