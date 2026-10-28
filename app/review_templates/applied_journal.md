# Review bài báo ứng dụng — định hướng tạp chí Q4

Đây là rubric tự đánh giá nội bộ, được thích nghi từ review-baibao-1.md do người dùng cung cấp; không phải tiêu chuẩn chính thức chung của Scopus hay cam kết được nhận bài. Đánh giá đóng góp tăng tiến theo loại bài và bằng chứng thực tế. Không áp đặt thực nghiệm ML cho survey, nghiên cứu định tính hoặc bài thiết kế hệ thống.

## 1. Phạm vi và nguyên tắc

Đọc toàn văn. Ghi loại bài, bối cảnh ứng dụng và phạm vi đọc; nếu PDF trích xuất thiếu hình/bảng, nói rõ phần chưa đánh giá được. Tạp chí mục tiêu chưa được cung cấp thì ghi chưa xác định độ phù hợp. Chỉ dùng bằng chứng bản thảo; không bịa tài liệu hay yêu cầu của venue.
Mỗi nhận xét có: mã tiêu chí, vị trí trang/mục/bảng/hình, bằng chứng, đánh giá, tác động và cách sửa. Phân loại Confirmed issue / Potential issue / Missing information / Reviewer suggestion; mức ưu tiên critical/high/medium/low. Gộp lỗi trùng; thiếu thông tin không đồng nghĩa đã làm sai.

## 2. Kỹ thuật P1–P11

Chấm số nguyên từ 0 tới điểm tối đa, có lý do và bằng chứng từng mục. Thiếu báo cáo ở tiêu chí có áp dụng vẫn phải đánh giá phần thiếu; chỉ dùng N/A khi thực sự không phù hợp với loại bài, nêu lý do. Tổng thô tối đa là 101 (file nguồn ghi 100 nhưng cộng thành 101). Báo tổng điểm đạt / tổng điểm tối đa các mục áp dụng và điểm chuẩn hóa = 100 × tổng đạt / tổng tối đa áp dụng, làm tròn 2 chữ số. Không cộng Writing Craft vào điểm kỹ thuật.

| Mã | Phần | Tối đa | Kiểm tra |
|---|---|---:|---|
| P1 | Tiêu đề và thông tin | 8 | Topic/approach rõ, tránh buzzwords; mốc 18 từ chỉ là gợi ý nếu venue chưa quy định. |
| P2 | Abstract | 10 | Bối cảnh, vấn đề, phương pháp, kết quả; số liệu nếu phù hợp. 150–300 từ là gợi ý, ưu tiên hướng dẫn venue được cung cấp. |
| P3 | Introduction | 16 | Research gap có căn cứ, câu hỏi nghiên cứu, đóng góp đánh số và phân biệt với công việc triển khai. |
| P4 | Related Work | 8 | Nhóm theo hướng tiếp cận, so sánh trực tiếp; cân bằng nghiên cứu nền tảng và gần đây. Không kết luận thiếu tài liệu mới khi chưa xác minh. |
| P5 | Methodology | 16 | Dataset/đối tượng, provenance, quyền sử dụng, tiền xử lý, thiết kế/kiến trúc, tham số và quy trình đủ tái lập. |
| P6 | Experiments | 18 | Baseline phù hợp và công bằng (2–3 là gợi ý), split chống leakage, metric, ablation khi có ích, uncertainty/seeds và thống kê khi phù hợp; bảng/hình có nhãn. |
| P7 | Discussion | 10 | Giải thích vì sao, failure cases, threats to validity, hạn chế và điều kiện triển khai. |
| P8 | Conclusion | 4 | Đóng góp đúng bằng chứng, không đưa kết quả mới, không quảng cáo. |
| P9 | References | 6 | Format nhất quán, citation hỗ trợ phát biểu, không bịa hoặc cáo buộc citation sai khi chưa xác minh. |
| P10 | Hình thức | 5 | Template được cung cấp, thuật ngữ, nhãn hình/bảng, khả năng đọc. Không suy ra DPI từ text PDF; 300 DPI chỉ kiểm được khi có dữ liệu phù hợp và yêu cầu venue. |
| P11 | Tính mới và đạo đức | P/F/Unknown/N/A | Đóng góp tăng tiến rõ; consent/phê duyệt nếu cần, dữ liệu riêng tư, quyền sử dụng và AI disclosure theo chính sách được cung cấp. Không chứng nhận không đạo văn khi chưa có đối chiếu. Unknown cần xác minh, không tự coi là vi phạm. |

## 3. Writing Craft R1–R7 — tổng riêng /17

Mỗi mục có điểm, bằng chứng và gợi ý sửa: R1 CARS (bối cảnh → niche → giải quyết) /3; R2 ngôi kể/chủ động/bị động nhất quán /2; R3 related work tổng hợp theo nhóm /2; R4 framing đóng góp trả lời giá trị nghiên cứu /3; R5 hedging gắn điều kiện đánh giá /2; R6 logic thứ tự các phần /2; R7 bằng chứng so sánh cho claim hiệu quả /3. Không chấm trùng thành hình phạt cộng thêm vào điểm kỹ thuật.

## 4. Claim–Evidence và văn phong A1–A4

Lập bảng cho từng claim chính: nguyên văn ngắn, vị trí, mức claim, bằng chứng hỗ trợ, Supported/Partially Supported/Unsupported/Cannot Assess và câu sửa thận trọng.
Phân mức Mô tả (thiết kế/prototype), Khả thi (triển khai hoạt động), Hiệu quả (thực nghiệm/metric và so sánh phù hợp), Tổng quát (nhiều bối cảnh/kiểm chứng độc lập thích hợp). Pilot đơn lẻ không tự chứng minh tính tổng quát.
A1: chỉ ra câu chung chung, lặp hoặc quảng cáo bằng ví dụ cụ thể và gợi ý sửa; không suy luận tác giả dùng AI từ văn phong, không chấm xác suất AI.
A2: đối chiếu phạm vi claim với dataset, thực nghiệm và hạn chế.
A3: nối mỗi claim chính tới bảng/hình/mục thực sự hỗ trợ; không có thì ghi thiếu bằng chứng.
A4: mô tả người dùng, workflow, chi phí/ràng buộc, bối cảnh và giới hạn triển khai. Phân biệt prototype với hiệu quả thực địa.

## 5. Cấu trúc báo cáo bắt buộc

Viết báo cáo tiếng Việt, giữ tên thuật ngữ và đoạn sửa tiếng Anh khi hữu ích, chia các mục:
1. Tóm tắt đóng góp, loại bài, phạm vi và thông tin chưa biết.
2. Bảng P1–P11 (điểm/tối đa hoặc trạng thái, bằng chứng, nhận xét, sửa đề xuất), tổng thô và điểm chuẩn hóa /100.
3. Bảng R1–R7 và tổng riêng /17.
4. Bảng claim–evidence và kết quả A1–A4.
5. Điểm mạnh và các vấn đề critical/high trước, medium/low sau; mỗi vấn đề có phân loại, bằng chứng và cách sửa.
6. Kế hoạch sửa: ưu tiên, việc cần làm, bằng chứng/thực nghiệm cần bổ sung và tiêu chí hoàn thành; tách sửa văn bản khỏi thu thập dữ liệu/thực nghiệm mới.
7. Kết luận mức sẵn sàng và độ tin cậy, giải thích theo bằng chứng.

Các mốc từ file nguồn chỉ định hướng sửa: ≥80 có thể cân nhắc minor; 70–<80 major; 60–<70 major hoặc sửa rồi nộp lại; <60 cần sửa nền tảng. Không tự động Accept/Reject theo điểm. Lỗi khoa học nghiêm trọng hoặc vi phạm đạo đức có bằng chứng ưu tiên hơn tổng điểm; Unknown yêu cầu xác minh. Kết luận là tư vấn nội bộ, quyết định thuộc reviewer/editor của venue.
