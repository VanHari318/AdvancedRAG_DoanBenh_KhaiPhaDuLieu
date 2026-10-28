HÀ NỘI, 2026


# DANH MỤC HÌNH ẢNH

Hình 2.1. Hình minh họa quy trình vận hành của mô hình GraphRAG	12

Hình 2.2. Đoạn prompt RAG chuẩn hóa	13

Hình 2.3. Findings of the Association for Computational Linguistics: NAACL 2025, pages 4145–4157 April 29- May 4, 2025 ©2025 Association for Computational Linguistics	14

Hình 2.4. File crawler_y_te.py	16

Hình 2.5. File crawler_con.py	17

Hình 2.6. File crawl_detail.py	18

Hình 3.1. File xulydulieu.py	20

Hình 3.2. File icd10_cac_chuong_goc.csv	22

Hình 3.3. File cac_nut_benh.csv	23

Hình 3.4. Bảng dữ liệu mẫu	25

Hình 4.1. Truy vấn cypher trong file app.py	29

Hình 5.1. Lệnh khởi tạo 2 cột	31

Hình 5.2. Cột 1 (cột bên trái)	32

Hình 5.3. Cột 2 (cột bên phải)	33

Hình 5.4. Giao diện website hệ thống	34

Hình 5.5. Giao diện các chức năng lựa chọn chẩn đoán bệnh	34

Hình 5.6. Giao diện trò chuyện với trợ lý AI	35

Hình 5.7. Giao diện trò chuyện với trợ lý AI (tiếp)	36

Hình 6.1. Thành phần của mỗi test case	39

Hình 6.2. Bảng so sánh độ chính xác chuẩn đoán	39

Hình 6.3. Bảng chỉ số đánh giá chất lượng câu trả lời bằng RAGAS Framework	40

Hình 6.4. Thông số kết quả xử lý 25 kịch bảng song song	40

Hình 6.5. Bảng minh họa hiệu quả chẩn đoán từng mảng y khoa	41


# MÔ T BÀI TOÁN


## Lý do chọn đề tài

Trong bối cảnh hiện nay, số lượng dữ liệu y tế ngày càng gia tăng mạnh mẽ nhưng phần lớn vẫn tồn tại dưới dạng rời rạc, khó khai thác và chưa được liên kết hiệu quả để hỗ trợ quá trình chẩn đoán bệnh. Xuất phát từ thực tế đó, nhóm chúng em lựa chọn đề tài “Nghiên cứu và xây dựng hệ thống hỗ trợ chẩn đoán bệnh lý dựa trên khai phá đồ thị tri thức y khoa” nhằm ứng dụng các kỹ thuật khai phá dữ liệu và biểu diễn tri thức để xây dựng một hệ thống có khả năng liên kết giữa bệnh lý, triệu chứng và các yếu tố liên quan trong y học. Đề tài hướng đến việc mô hình hóa dữ liệu y khoa dưới dạng đồ thị tri thức, trong đó mỗi bệnh, triệu chứng hay mối quan hệ đều được biểu diễn trực quan và có khả năng truy vấn, suy luận thông minh. Qua đó, hệ thống có thể hỗ trợ gợi ý bệnh lý dựa trên các triệu chứng đầu vào, giúp tăng khả năng tra cứu và hỗ trợ ra quyết định trong lĩnh vực y tế. Ngoài giá trị học thuật, đề tài còn có tính thực tiễn cao khi kết hợp giữa y học và công nghệ dữ liệu hiện đại, phù hợp với xu hướng phát triển của trí tuệ nhân tạo và chuyển đổi số trong chăm sóc sức khỏe hiện nay.


## Mục tiêu nghiên cứu

Đồ án hướng tới các mục tiêu cụ thể bao gồm:

Thiết kế và xây dựng thành công một mô hình Đồ thị tri thức chuẩn hóa y khoa dựa trên danh mục ICD-10 của Bộ Y tế Việt Nam, tập trung vào các chương bệnh trọng điểm như bệnh lý máu, tuần hoàn, hô hấp, tiêu hóa và nguyên nhân ngoại sinh.

Phát triển các module thu thập dữ liệu tự động từ các nền tảng API y tế chuyên ngành và xử lý trực tiếp tệp dữ liệu gốc để tự động hóa quy trình cập nhật tri thức.

Nghiên cứu triển khai thuật toán khai phá dữ liệu trên đồ thị bằng cách tính toán trọng số liên kết giữa thực thể Bệnh và thực thể Triệu chứng, cho phép xếp hạng mức độ khả nghi của bệnh cảnh dựa trên dữ liệu lâm sàng đầu vào.

Ứng dụng kỹ thuật truy xuất nâng cao kết hợp mô hình ngôn ngữ lớn hoạt động hoàn toàn cục bộ để tối ưu hóa khả năng tương tác tự nhiên, đảm bảo an toàn bảo mật tuyệt đối cho dữ liệu y tế.


## Tổng quan bài toán

Hệ thống là sự kết hợp giữa:

Đồ thị tri thức để mô hình hóa quan hệ giữa bệnh và triệu chứng

Và AI để tư vấn y khoa dựa trên ngữ cảnh đồ thị GraphRAG.


### Quy trình thực hiện

Quy trình thực hiện khai phá dữ liệu của nhóm bao gồm 5 bước sau:

Bước 1: Thu thập dữ liệu thô

Bước 2: Tiền xử lý và làm sạch dữ liệu

Bước 3: Biến đổi dữ liệu sang cấu trúc mạng lưới

Bước 4: Khai phá dữ liệu

Bước 5: Biểu diễn tri thức thông minh (Tích hợp AI GraphRAG)


## Cơ sở lý thuyết về đồ thị tri thức và hệ thống ICD-10


### Cơ sở lý thuyết về đồ thị tri thức

Đồ thị tri thức là một dạng kiến trúc biểu diễn dữ liệu dưới hình thức mạng lưới mạng, trong đó thông tin được lưu trữ dưới dạng các thực thể và mối quan hệ giữa chúng.

Về mặt Toán rời rạc và Lý thuyết đồ thị, Đồ thị tri thức của hệ thống được định nghĩa là một đồ thị có hướng, có nhãn và có trọng số:

G = (V, E, R, W)

Trong đó:

V: Là tập hợp các đỉnh. Trong hệ thống của nhóm, V bao gồm hai tập con không giao nhau: Tập các nút bệnh và Tập các nút triệu chứng.

R: Tập hợp các loại quan hệ. Đồ thị này tập trung vào quan hệ ngữ nghĩa HAS_SYMPTOM.

E: Tập hợp các cạnh có hướng kết nối giữa các đỉnh. Mỗi cạnh được biểu diễn bằng một bộ ba định danh:

E = {h, r, t}

Với h thuộc tập các nút bệnh, t thuộc tập các nút triệu chứng, r thuộc tập các loại quan hệ.

W: Hàm gán trọng số cho các cạnh, W: E -> [0, 1]. Trọng số này phản ánh xác suất xuất hiện hoặc độ đặc trưng lâm sàng của triệu chứng t đối với bệnh h.

Lý do chọn dùng đồ thị tri thức trong khai phá dữ liệu y khoa

Trong khai phá dữ liệu truyền thống, dữ liệu thường được lưu ở dạng bảng phẳng của cơ sở dữ liệu quan hệ. Tuy nhiên, y khoa là một thực tế phức tạp với mối quan hệ nhiều - nhiều cực kỳ dày đặc: một bệnh có hàng chục triệu chứng, và một triệu chứng lại có thể nằm trong hàng trăm bệnh khác nhau.

Nếu dùng RDBMS thông thường, các thuật toán khai phá sẽ bị nghẽn cổ chai do phải thực hiện các phép toán JOIN bảng vô cùng tốn kém chi phí máy tính. Đồ thị tri thức giải quyết triệt để vấn đề này nhờ:

Tính liên kết tự nhiên: Các nút cạnh nhau được liên kết trực tiếp bằng con trỏ vật lý. Thuật toán duyệt đồ thị để tìm bệnh từ triệu chứng chỉ mất độ phức tạp thời gian là tuyến tính theo số cạnh liên kết, thay vì bình phương như phép JOIN bảng.

Khai phá tri thức ngầm: Đồ thị cho phép thực hiện các thuật toán tìm kiếm liên kết ngầm hoặc suy diễn bắc cầu (ví dụ: Bệnh A có triệu chứng B, Triệu chứng B thường đi kèm biến chứng C -> AI có thể gợi ý kiểm tra thêm biến chứng C).


### Hệ thống phân loại bệnh quốc tế ICD-10

ICD-10 là gì?

ICD-10 (Viết tắt của International Classification of Diseases, 10th Revision) là hệ thống phân loại thống kê quốc tế về bệnh tật và các vấn đề sức khỏe liên quan, được quản lý bởi Tổ chức Y tế Thế giới WHO và chuẩn hóa bằng tiếng Việt bởi Bộ Y tế.

Cấu trúc phân cấp cấu trúc cây

Mã ICD-10 tuân thủ một cấu trúc phân cấp hình cây nghiêm ngặt dựa trên ký tự chữ-số. Một mã chuẩn thường có dạng thức: Xyy.z

Ký tự đầu tiên: Định danh cho chương bệnh dựa trên cơ quan sinh học hoặc nguyên nhân bệnh (Ví dụ: J cho Hệ hô hấp, I cho Hệ tuần hoàn).

Hai ký tự tiếp theo: Định danh cho nhóm bệnh cụ thể (Ví dụ: J44 - Bệnh phổi tắc nghẽn mạn tính khác).

Ký tự sau dấu chấm: Định danh cho mã bệnh chi tiết biểu thị thể bệnh lâm sàng (Ví dụ: J44.9 - Bệnh phổi tắc nghẽn mạn tính, không đặc hiệu).

Vai trò của ICD-10 trong bài toán Data Mining của nhóm

Trong khai phá dữ liệu, thử thách lớn nhất đối với dữ liệu văn bản y khoa là sự nhập nhằng ngôn ngữ. Người dân có thể gọi tên bệnh bằng nhiều cách dân gian khác nhau, nhưng máy tính thì cần một "từ điển định danh duy nhất".

ICD-10 đóng vai trò là trục xương sống chuẩn hóa cho hệ thống của nhóm:

Chuẩn hóa thực thể: Tránh việc trùng lặp dữ liệu rác. Dù văn bản thô viết thế nào, khi ánh xạ vào đồ thị, nó buộc phải quy về một ID duy nhất (Ví dụ: D69.3 cho "ban xuất huyết giảm tiểu cầu vô căn").

Hỗ trợ thuật toán duyệt đồ thị theo phân cấp: Nhờ cấu trúc mã hóa của ICD-10, thuật toán Cypher trên Neo4j của nhóm có thể dễ dàng gom cụm dữ liệu hoặc thu hẹp không gian tìm kiếm. Thay vì quét toàn bộ đồ thị, nếu người dùng khai báo các triệu chứng thuần về hô hấp, hệ thống có thể tối ưu bằng cách chỉ quét các nút có mã bắt đầu bằng chữ J.

Mô hình hóa ICD-10 lên đồ thị tri thức

Khi đưa vào hệ thống, nhóm đã thực hiện một bước cải tiến lý thuyết quan trọng: biến một hệ thống phân loại dạng cây tĩnh thành một mạng lưới suy luận động nhờ vào thuộc tính weight.

Cấu trúc cây của ICD-10 chỉ cho biết: Bệnh J44.9 thuộc nhóm J44. Nó không cho biết bệnh J44.9 có triệu chứng lâm sàng là gì.

Bằng cách cào thêm dữ liệu từ White Neuron và kết nối các nút bệnh ICD-10 với các nút Symptom thông qua mối quan hệ có trọng số, nhóm đã xây dựng được một hệ chuyên gia y khoa có khả năng tính toán toán học.

Khi người dùng nhập vào một danh sách các triệu chứng S = {s1, s2, ..., sn}, thuật toán trên Neo4j sẽ quét các cạnh để tính điểm toán học cho từng bệnh dựa trên tổng hoặc tích các trọng số w_i, từ đó đưa ra top các bệnh có khả năng cao nhất để làm đầu vào cho mô hình GraphRAG (Gemma 3) xử lý ở bước cuối.


## Mô hình GraphRAG

Phương pháp GraphRAG sử dụng trong hệ thống là sự kết hợp tối ưu giữa sức mạnh biểu diễn tri thức cấu trúc của đồ thị Neo4j và khả năng hiểu/sinh ngôn ngữ tự nhiên của mô hình ngôn ngữ lớn Gemma 3.

Quy trình GraphRAG hoạt động bằng cách chuyển đổi câu hỏi hoặc danh sách triệu chứng của người dùng thành các thực thể tìm kiếm, sau đó thực hiện truy vấn đồ thị tri thức để trích xuất ra một phân vùng mạng lưới chứa toàn bộ thông tin bệnh học chính xác nhất liên quan đến thực thể đó.

Phân vùng tri thức có cấu trúc này sau đó được mã hóa thành ngữ cảnh nền tảng để cung cấp cho mô hình ngôn ngữ lớn. Nhờ cấu trúc liên kết chặt chẽ từ đồ thị, AI có được một điểm tựa tri thức chuẩn xác, loại bỏ hoàn toàn hiện tượng ảo tưởng hay tự bịa đặt thông tin thường gặp ở các mô hình tạo sinh, từ đó đưa ra những phản hồi y tế có tính giải thích cao và tuân thủ nghiêm ngặt theo phác đồ tri thức gốc.


# KIẾN TRÚC HỆ THỐNG


## Kiến trúc tổng thể của hệ thống

Hệ thống được thiết kế theo kiến trúc module hóa phân tầng rõ rệt nhằm tối ưu hóa hiệu năng và khả năng bảo trì mở rộng. Kiến trúc gồm ba tầng cốt lõi: Tầng lưu trữ tri thức và tính toán đồ thị trên nền tảng cơ sở dữ liệu đồ thị Neo4j; Tầng xử lý logic, thu thập dữ liệu và điều phối AI cục bộ sử dụng ngôn ngữ lập trình Python; Tầng hiển thị giao diện tương tác người dùng xây dựng bằng Streamlit.


### Kiến trúc luồng xử lý 3 giai đoạn của GraphRAG

Quy trình GraphRAG trong hệ thống vận hành theo một đường ống tuần tự khép kín:


![image3.png](assets/image3.png)

Hình 2.1. Hình minh họa quy trình vận hành của mô hình GraphRAG

Giai đoạn 1: Truy vấn và trích xuất tri thức

Khi người dùng nhập vào một tập hợp các triệu chứng lâm sàng trên giao diện Streamlit, hệ thống không gửi trực tiếp các triệu chứng này cho AI. Thay vào đó, một câu lệnh truy vấn đồ thị chuyên biệt sẽ được kích hoạt để quét sâu vào cơ sở dữ liệu Neo4j.

Cơ chế quét: Thuật toán duyệt đồ thị từ các nút triệu chứng được chọn, đi ngược theo các cạnh HAS_SYMPTOM để tìm kiếm các nút bệnh liên quan.

Tính toán toán học: Hệ thống không chỉ tìm kiếm thô mà thực hiện phép toán cộng hợp các thuộc tính trọng số nằm trên cạnh. Các bệnh có tổng điểm trọng số trùng khớp cao nhất với tập triệu chứng đầu vào sẽ được tính toán ra một chỉ số độ tin cậy.

Kết quả đầu ra: Một cấu trúc mạng lưới tri thức cục bộ gồm: Mã ICD-10, tên bệnh chính xác theo Bộ Y tế, danh sách triệu chứng trùng khớp kèm trọng số.

Giai đoạn 2: Làm giàu ngữ cảnh

Đây là giai đoạn chuyển đổi cấu trúc dữ liệu đồ thị thành cấu trúc văn bản mà mô hình ngôn ngữ lớn có thể đọc hiểu tốt nhất. Hệ thống tiến hành tổng hợp kết quả từ giai đoạn 1 và đóng gói thành một phân đoạn văn bản gọi là Knowledge Context (ngữ cảnh tri thức).

Một đoạn prompt RAG chuẩn hóa sẽ được tự động cấu trúc hóa như sau:


![image4.png](assets/image4.png)

Hình 2.2. Đoạn prompt RAG chuẩn hóa

Giai đoạn 3: Sinh câu trả lời có kiểm soát

Toàn bộ chuỗi prompt đã được làm giàu bằng ngữ cảnh y khoa chuẩn xác sẽ được gửi tới container Docker đang chạy mô hình Gemma 3 thông qua Ollama API.

Nhờ có cấu trúc ràng buộc """{knowledge_context}""", không gian suy luận của Gemma 3 bị giới hạn nghiêm ngặt trong tri thức y khoa thực tế của đồ thị.

Mô hình không cần phải "nhớ" hoặc "bịa" ra kiến thức chuyên môn, nó đóng vai trò như một chuyên gia ngôn ngữ: Đọc hiểu ngữ cảnh đồ thị được cung cấp, phân tích các chỉ số trọng số, sau đó biên dịch và diễn giải thành một câu trả lời y khoa mềm mại, dễ hiểu đối với bệnh nhân.


## Điểm vượt trội của GraphRAG so với RAG truyền thống

Kỹ thuật GraphRAG là sự cải tiến vượt bậc so với phương pháp RAG truyền thống dựa trên các đoạn văn bản phẳng hóa thông thường:


![image5.png](assets/image5.png)

Hình 2.3. Findings of the Association for Computational Linguistics: NAACL 2025, pages 4145–4157 April 29- May 4, 2025 ©2025 Association for Computational Linguistics


| Tiêu chí so sánh | Vector RAG truyền thống | GraphRAG |
| --- | --- | --- |
| Bản chất lưu trữ | Cắt văn bản thô thành các mảng vector toán học tĩnh. | Lưu trữ dưới dạng mạng lưới thực thể biểu diễn bản chất y khoa. |
| Khả năng xử lý phân cấp | Kém. Không hiểu được cấu trúc mã cây (Chương => Nhóm => Cấp con) của ICD-10. | Hoàn hảo. Giữ nguyên tính toàn vẹn của mã hóa ICD-10 bằng các quan hệ đa tầng. |
| Độ chính xác lâm sàng | Dễ bị "ảo tưởng" khi các thuật từ y khoa giống nhau nhưng bản chất bệnh khác nhau. | Tuyệt đối bám sát đồ thị tri thức gốc của Bộ Y tế, loại bỏ hoàn toàn hiện tượng bịa đặt thông tin. |
| Khả năng giải thích | Khó giải thích tại sao AI đưa ra kết quả đó. | Minh bạch rõ ràng. Hệ thống hiển thị song song biểu đồ % Confidence của Neo4j và lời giải thích của AI. |



## Module thu thập dữ liệu từ API White Neuron

Quy trình thu thập được chia làm nhiều giai đoạn tương ứng với các file mã nguồn chuyên biệt nhằm đảm bảo dữ liệu được bóc tách từ tổng quan đến chi tiết.


### Giai đoạn 1: Thu thập danh mục chương gốc thông qua file crawler_y_te.py

Chương trình thực hiện kết nối trực tiếp đến điểm cuối API gốc của hệ thống. Dữ liệu trả về dưới dạng cấu trúc JSON chứa thông tin tổng quan của 22 chương bệnh. Mã nguồn thực hiện phân rã các trường dữ liệu quan trọng bao gồm loại cấp độ, mã khoảng bệnh, trạng thái cấp cuối và tên chương bằng tiếng Việt chuẩn hóa. Dữ liệu sau khi làm sạch được kết xuất thành file cấu trúc trung gian.


![image6.png](assets/image6.png)

Hình 2.4. File crawler_y_te.py


### Giai đoạn 2: Thu thập danh mục nhóm bệnh con thông qua file crawler_con.py

Dựa trên tệp dữ liệu chương gốc vừa thu thập, module tiến hành đọc danh mục mã khoảng bệnh và thực hiện vòng lặp tự động để gửi các yêu cầu truy vấn động đến API cấp con. Mỗi lượt truy vấn sẽ bóc tách sâu hơn các nhóm bệnh nhỏ nằm bên trong từng chương, xác định rõ các tầng bệnh lý và ghi nhận xem nhóm bệnh đó đã chạm đáy cấu trúc hay chưa.


![image7.png](assets/image7.png)

Hình 2.5. File crawler_con.py


### Giai đoạn 3: Trích xuất dữ liệu bệnh lý chi tiết thông qua file crawl_detail.py

Đây là module cốt lõi trong khâu thu thập, chịu trách nhiệm định cấu hình danh sách các nhóm bệnh trọng điểm được lựa chọn làm phạm vi nghiên cứu của đồ án. Chương trình thực hiện duyệt qua các nhóm mục tiêu này, phân tích sâu các phần tử trong chuỗi dữ liệu JSON để trích xuất chính xác mã bệnh chi tiết và tên bệnh tiếng Việt chuẩn y khoa. Nhóm cũng thiết lập cơ chế độ trễ chủ động một giây giữa các lượt yêu cầu nhằm bảo đảm an toàn kết nối.


![image8.png](assets/image8.png)


![image9.png](assets/image9.png)

Hình 2.6. File crawl_detail.py


# QUY TRÌNH TIỀN XỬ LÝ VÀ BIẾN ĐỔI DỮ LIỆU


## Thu thập dữ liệu thô

Nền tảng cốt lõi của một hệ thống chẩn đoán y khoa là tính chính xác của dữ liệu. Do đó, nhóm không sử dụng các tập dữ liệu trôi nổi mà tiến hành thu thập dữ liệu trực tiếp từ Website Y tế Việt Nam.

Tập dữ liệu mục tiêu là danh mục phân loại bệnh tật quốc tế ICD-10 phiên bản mới nhất được chuẩn hóa bằng tiếng Việt. Quá trình thu thập tập trung vào việc lấy về toàn bộ cấu trúc phân cấp của các nhóm bệnh trọng điểm cùng với các mô tả lâm sàng tương ứng. Kết quả của bước này là hệ thống thu về một kho dữ liệu thô nguyên bản, đảm bảo tính pháp lý và độ chuẩn xác tuyệt đối về mặt y khoa để làm nguyên liệu đầu vào cho các bước tiếp theo.

Tổng quan lại thì dữ liệu được tổng hợp và đối chiếu từ 2 nguồn:

Dữ liệu dạng tệp gốc: Tệp csv DM ICD10-19_8_BYT chứa danh mục phân loại bệnh tật quốc tế ICD-10 do bộ y tế Việt Nam ban hành.

Dữ liệu API động: Dữ liệu cấu trúc dạng JSON được crawl từ hệ thống API của White Neuron, giúp bóc tách rõ ràng các tầng phân cấp từ Chương gốc => Nhóm bệnh con => Mã bệnh chi tiết.


## Tiền xử lý và làm sạch dữ liệu

Tệp dữ liệu gốc mang tên DM ICD10-19_8_BYT.xlsx do Bộ Y tế ban hành đóng vai trò là nền tảng tri thức chính xác nhất cho hệ thống. Tuy nhiên, đặc thù của các tệp văn bản hành chính là luôn chứa các dòng tiêu đề phụ, tên cơ quan ban hành hoặc khoảng trống ở những dòng đầu tiên. Phân tích thực tế cho thấy tệp gốc có chứa từ 4 đến 15 dòng dữ liệu không mang tính cấu trúc trước khi chạm đến dòng tiêu đề chính thức.

Để giải quyết triệt để vấn đề này, nhóm chúng em đã phát triển giải pháp tiền xử lý thông minh trong file mã nguồn xulydulieu.py. Chương trình thực hiện đọc thử nghiệm một phân vùng nhỏ 15 dòng đầu tiên của file gốc dưới dạng dữ liệu thô. Sau đó, một thuật toán duyệt tuần tự qua từng dòng được kích hoạt, chuyển đổi toàn bộ giá trị về kiểu chuỗi và kiểm tra sự xuất hiện của từ khóa Mã hoặc STT. Khi tìm thấy vị trí trùng khớp, chỉ mục của dòng đó lập tức được ghi nhận làm ranh giới tiêu đề thực sự, làm cơ sở để mã nguồn đọc lại toàn bộ file một cách chính xác nhất mà không bị xô lệch cột.

Tiếp theo, hệ thống tiến hành ép kiểu chuỗi và làm sạch tuyệt đối khoảng trắng đầu cuối cho cột Mã để ngăn ngừa các lỗi sai lệch ký tự. Module cho phép người dùng nhập vào ký tự đại diện của nhóm bệnh cần quét và tự động trích xuất các bản ghi tương ứng để xuất ra tệp CSV chuẩn hóa.


![image10.png](assets/image10.png)

Hình 3.1. File xulydulieu.py


## Cấu trúc dữ liệu phân mảnh sau tiền xử lý

Sau khi thông qua xử lý, dữ liệu được gọt giũa và chia thành các file csv cục bộ:

Nhóm D (ket_qua_loc_D.csv): Bệnh lý về máu, cơ quan tạo máu và các rối loạn liên quan đến cơ chế miễn dịch.

Nhóm I (ket_qua_loc _I.csv): Bệnh lý thuộc hệ tuần hoàn, các vấn đề về tim mạch, huyết áp.

Nhóm J (ket_qua_loc _J.csv): Bệnh lý thuộc hệ hô hấp: phổi, phế quản, đường thở.

Nhóm K (ket_qua_loc _K.csv): Bệnh lý thuộc hệ tiêu hóa: dạ dày, ruột, gan, mật.

Nhóm X (ket_qua_loc _X.csv): Nguyên nhân ngoại sinh gây bệnh tật và tử vong như tai nạn, ngộ độc, tác động từ môi trường bên ngoài.

Lúc này, dữ liệu chỉ còn lại 2 cột cốt lõi vô cùng gọn gàng:

Cột Mã: Mã bệnh ICD-10 (Ví dụ: D69.3, J63.8, X00).

Cột Tên bệnh: Tên bệnh lý bằng tiếng Việt chuẩn y khoa.


## Cấu trúc hoá bộ thực thể cho đồ thị tri thức

Để đáp ứng kiến trúc của Neo4j, dữ liệu dạng bảng phải được phá vỡ để định hình thành các thực thể độc lập. Nhóm tiếp tục thực hiện tổng hợp từ các tệp phân mảnh cũng như dữ liệu cào từ API để xây dựng thành hai tệp danh mục nút chuẩn:

Tệp icd10_cac_chuong_goc.csv: Lưu trữ thông tin cấp cao nhất của 22 chương bệnh gốc, đóng vai trò như các rễ cây phân cấp tri thức.


![image11.png](assets/image11.png)

Hình 3.2. File icd10_cac_chuong_goc.csv

Tệp cac_nut_benh.csv: Đây là tập hợp xương sống của hệ thống, chứa 1.743 bản ghi mã bệnh chi tiết đã được làm sạch hoàn toàn. Mỗi bản ghi trong tệp này được hệ thống ánh xạ trực tiếp thành một thực thể mang nhãn Disease trên đồ thị Neo4j, sở hữu hai thuộc tính định danh là id và tên bệnh. Các bản ghi này hoàn toàn độc lập, không chứa thông tin về triệu chứng, đảm bảo nguyên tắc chuẩn hóa dữ liệu đồ thị.


![image12.png](assets/image12.png)

Hình 3.3. File cac_nut_benh.csv

Khi dữ liệu được nạp vào Neo4j, dữ liệu bảng bị phá vỡ để chuyển thành các nút và cạnh.

Cấu trúc dữ liệu trên Neo4j bao gồm 3 phần chính:

Thực thể bệnh: Bao gồm 1.743 bản ghi đại diện cho 5 chương bệnh trọng điểm (D - Máu/Miễn dịch, I - Tuần hoàn, J - Hô hấp, K - Tiêu hóa, X - Ngoại sinh). Mỗi nút mang thuộc tính là id (Mã ICD-10) và name (Tên bệnh).

Thực thể triệu chứng: Bao gồm 271 bản ghi triệu chứng lâm sàng độc lập.

Quan hệ đa chiều: 6.285 sợi dây liên kết giữa bệnh và triệu chứng.

Thành phần dữ liệu quan trọng nhất là trọng số Weight nằm trên các cạnh. Nó đại diện cho độ tin cậy, độ đặc trưng của một triệu chứng đối với một căn bệnh.

Đây là bước biến đổi dữ liệu mang tính chất quyết định sự thành bại của đồ án, thay thế hoàn toàn cho kỹ thuật tạo cột đặc trưng trong các mô hình học máy truyền thống. Dữ liệu y khoa tĩnh được đẩy qua tệp quan_he_trieu_chung.csv.

Tệp dữ liệu này có 6.285 bản ghi, đóng vai trò kiến tạo các cạnh liên kết có hướng mang tên HAS_SYMPTOM từ nút bệnh sang nút triệu chứng. Cấu trúc tệp gồm ba trường thông tin cốt lõi:

Ma_ICD10

Trieu_Chung

Trong_So

Nhóm chúng em áp dụng kỹ thuật Feature Engineering bằng cách định lượng hóa mức độ gắn kết lâm sàng thành một giá trị thực nằm trong khoảng từ 0.50 đến 0.95. Giá trị này phản ánh xác suất đặc trưng của triệu chứng đối với bệnh lý.

Nó cung cấp tham số đầu vào trực tiếp cho thuật toán truy vấn Cypher. Thuật toán Cypher trong app.py dựa trên dữ liệu trọng số này để tính toán ra % chẩn đoán cuối cùng.


![image13.png](assets/image13.png)

Hình 3.4. Bảng dữ liệu mẫu


# PHƯƠNG PHÁP KHAI PHÁ VÀ TRIỂN KHAI THUẬT TOÁN


## Chi tiết Thuật toán Khớp triệu chứng có trọng số

Thuật toán khớp triệu chứng có trọng số do nhóm tự thiết kế và tối ưu. Thuật toán này giải quyết bài toán cốt lõi: Làm sao để định lượng chính xác khả năng mắc bệnh khi bệnh nhân chỉ khai báo một phần nhỏ triệu chứng trong toàn bộ bệnh cảnh lâm sàng.

Thay vì chỉ đếm số lượng triệu chứng trùng khớp một cách cơ học, thuật toán đánh giá mức độ đóng góp của từng triệu chứng dựa trên thuộc tính Trọng số đã được chuẩn hóa từ trước.

Công thức toán học tính toán độ tin cậy cho một căn bệnh cụ thể như sau:


![image14.png](assets/image14.png)

Trong đó:

Confidence(D) là phần trăm độ tin cậy của bệnh lý D.

Tử số là tổng các giá trị trọng số W của k triệu chứng mà người dùng khai báo có trùng khớp thực tế với bệnh D trên đồ thị.

Mẫu số là tổng tất cả các giá trị trọng số W của toàn bộ n triệu chứng đặc trưng cấu thành nên bệnh D lưu trữ trong cơ sở dữ liệu.


![image15.png](assets/image15.png)


![image16.png](assets/image16.png)


## Triển khai mã nguồn thuật toán bằng ngôn ngữ Cypher

Để thuật toán chạy với hiệu năng cao nhất nhóm không kéo toàn bộ dữ liệu về python để tính toán mà lập trình thuật toán thực thi trực tiếp trên động cơ của Neo4j bằng ngôn ngữ truy vấn Cypher.

Thuật toán được triển khai trong phương thức của lớp giao tiếp cơ sở dữ liệu. Câu lệnh Cypher được chia làm 4 giai đoạn xử lý:

Giai đoạn quét đồ thị: Sử dụng mệnh đề MATCH để tìm tất cả các bộ ba gồm nút bệnh, nút triệu chứng và cạnh HAS_SYMPTOM.

Giai đoạn đối chiếu trọng số: Dùng cấu trúc điều kiện CASE WHEN kiểm tra xem tên triệu chứng trên đồ thị có nằm trong danh sách đầu vào của người dùng hay không. Nếu có hệ thống lấy trọng số của cạnh đó, ngược lại gán bằng 0.

Giai đoạn gom cụm và tính tổng: Mệnh đề WITH kết hợp các hàm tập hợp thực hiện tính toán tổng trọng số khớp để tạo thành tử số và tổng trọng số gốc để tạo thành mẫu số. Đồng thời thu thập tên các triệu chứng đã khớp vào một mảng danh sách minh bạch.

Giai đoạn lọc và xuất kết quả: Mệnh đề WHERE loại bỏ ngay lập tức các bệnh không có bất kỳ triệu chứng nào khớp để tối ưu bộ nhớ. Cuối cùng trả về ID ICD-10, tên bệnh, độ tin cậy đã nhân 100 và danh sách triệu chứng, sắp xếp nghiêm ngặt theo thứ tự độ tin cậy giảm dần.


![image17.png](assets/image17.png)

Hình 4.1. Truy vấn cypher trong file app.py


## Ứng dụng GraphRAG làm phương thức biểu diễn tri thức

Sau khi hàm Cypher hoàn tất thuật toán và trả về danh sách các bệnh lý xếp hạng, hệ thống python sẽ trích xuất duy nhất bản ghi có độ tin cậy cao nhất đứng ở vị trí đầu tiên. Cấu trúc dữ liệu rời rạc bao gồm mã ICD-10, tên bệnh chuẩn bộ y tế Việt Nam, tỷ lệ phần trăm và các triệu chứng khớp được định dạng lại thành một khối văn bản ngữ cảnh.

Khối ngữ cảnh tri thức này được cấy ghép vào một khung prompt thiết kế sẵn bắt buộc mô hình AI cục bộ Gemma 3 phải tuân theo. Nhờ thuật toán khai phá đồ thị ở bước trước AI giờ đây được trang bị một phác đồ y khoa để trả lời các câu hỏi chuyên sâu của bệnh nhân làm giảm rủi ro bịa đặt thông tin y tế nguy hiểm.

Quy trình xử lý diễn ra như sau:

Truy vấn: Người dùng nhập triệu chứng hoặc câu hỏi.

Truy xuất: Hệ thống thực hiện các câu lệnh truy vấn vào đồ thị Neo4j để tìm kiếm các mối quan hệ giữa triệu chứng và bệnh lý đã được chuẩn hóa theo dữ liệu Bộ Y Tế.

Tăng cường ngữ cảnh: Những thông tin thô như: bệnh A có triệu chứng X, bệnh B có triệu chứng Y,… được trích xuất từ đồ thị và truyền vào AI làm ngữ cảnh.

Tạo câu trả lời: mô hình Gemma3 chạy cục bộ qua Ollama nhận lệnh: "Hãy dựa trên thông tin Đồ thị tri thức y khoa chuẩn xác sau đây để trả lời câu hỏi của bệnh nhân, không được bịa đặt".


# TRIỂN KHAI PHẦN MỀM VÀ KẾT QUẢ THỰC NGHIỆM


## Module giao diện người dùng tương tác Streamlit

Ứng dụng được triển khai giao diện trực quan hóa thông qua framework Streamlit trong file app.py. Giao diện được phân bổ thành hai phân vùng chức năng chính.

Phân vùng điều khiển và hội thoại chat bố trí tại cột bên trái: Tích hợp thành phần hộp chọn đa mục, tự động nạp toàn bộ danh mục triệu chứng lâm sàng hiện có trong đồ thị tri thức. Người dùng có thể tìm kiếm và chọn nhiều triệu chứng cùng lúc. Ngay phía dưới là hệ thống khung chat tương tác thời gian thực. Khung chat này cho phép người dùng nhập các câu hỏi thắc mắc chuyên sâu và hiển thị các phản hồi tư vấn y khoa của bác sĩ AI.

Phân vùng hiển thị kết quả khai phá đồ thị bố trí tại cột bên phải: đảm nhiệm vai trò trực quan hóa tri thức thu được từ cơ sở dữ liệu. Khi danh sách triệu chứng được chọn, hệ thống lập tức cập nhật danh mục các bệnh lý khả nghi nhất. Mỗi bản ghi bệnh tật hiển thị rõ ràng mã ICD-10 và tên bệnh bằng chữ in đậm, đi kèm một thanh tiến trình đồ họa thể hiện tỷ lệ phần trăm độ tin cậy. Hệ thống cũng liệt kê chi tiết các triệu chứng nào của người dùng đã trùng khớp.


![image18.png](assets/image18.png)

Hình 5.1. Lệnh khởi tạo 2 cột


![image19.png](assets/image19.png)

Hình 5.2. Cột 1 (cột bên trái)


![image20.png](assets/image20.png)

Hình 5.3. Cột 2 (cột bên phải)


## Giao diện website của hệ thống


![image21.png](assets/image21.png)

Hình 5.4. Giao diện website hệ thống


## Chức năng chuẩn đoán bệnh


![image22.png](assets/image22.png)

Hình 5.5. Giao diện các chức năng lựa chọn chẩn đoán bệnh


## Chức năng trò truyện với trợ lý AI


![image23.png](assets/image23.png)

Hình 5.6. Giao diện trò chuyện với trợ lý AI


![image24.png](assets/image24.png)

Hình 5.7. Giao diện trò chuyện với trợ lý AI (tiếp)


# ĐÁNH GIÁ HIỆU NĂNG VÀ KẾT QUẢ THỬ NGHIỆM

Để đánh giá khoa học hiệu năng của hệ thống chẩn đoán GraphRAG, nhóm nghiên cứu đã tích hợp framework đánh giá RAGAS và xây dựng một tập dữ liệu kiểm thử gồm 25 ca bệnh lâm sàng thực tế thuộc 5 chương bệnh. Quá trình đánh giá được thực hiện hoàn toàn ngoại tuyến và cục bộ sử dụng LLM local gemma3 làm cả LLM Judge và Embeddings Generator thông qua Ollama.


## Vấn đề trùng lặp triệu chứng

Khi đánh giá hệ thống chẩn đoán bằng truy vấn đồ thị thuần túy, tỷ lệ khớp chính xác mã bệnh chỉ đạt 24.0% (6/25 ca).

Nguyên nhân cốt lõi:

Sự tương đồng về mặt lâm sàng: Nhiều bệnh lý khác nhau trong danh mục ICD-10 chia sẻ bộ triệu chứng giống nhau hoàn toàn trong đồ thị tri thức. Ví dụ: I10 (Tăng huyết áp vô căn) và I11 (Bệnh tim do tăng huyết áp) cùng có chung triệu chứng nhức đầu, hoa mắt, ù tai.

Sắp xếp thô ngẫu nhiên: Khi điểm số khớp triệu chứng bằng nhau tuyệt đối, Neo4j sẽ trả về kết quả theo thứ tự lưu trữ ngẫu nhiên, dẫn đến việc chọn sai mã bệnh mong đợi.

Thống kê phân tích sâu: Mặc dù tỷ lệ Exact Match thấp, phân tích chi tiết cho thấy:

84.0% số ca kiểm thử có mã bệnh kỳ vọng nằm trong nhóm có điểm chẩn đoán cao nhất.

96.0% số ca kiểm thử chẩn đoán đúng chương/nhóm bệnh y khoa cấp lớn.


## Giải pháp chuẩn đoán lai ghép

Để khắc phục điểm yếu trên, hệ thống đã được nâng cấp lên kiến trúc Hybrid GraphRAG Reranking:

Giai đoạn 1: Truy vấn đồ thị Neo4j để lọc ra top 15 bệnh ứng viên có điểm số triệu chứng cao nhất.

Giai đoạn 2: Chuyển danh sách 15 ứng viên này kèm theo nội dung mô tả triệu chứng chi tiết của người bệnh vào mô hình ngôn ngữ lớn gemma3 . LLM đóng vai trò là Bác sĩ hội chẩn phân tích các sắc thái ngữ nghĩa tinh tế từ câu chữ của người bệnh để chọn ra duy nhất 1 mã bệnh chính xác nhất.

Giai đoạn 3: Đẩy bệnh được chọn lên vị trí số 1, hiển thị nhãn "Bác sĩ AI Khuyên Dùng" cùng lý do lập luận chi tiết.


## Cơ chế ReRanking

Một trong những cải tiến quan trọng nhất là việc tích hợp cơ chế Reranking, đóng vai trò như một bộ lọc tinh nhuệ cho hệ thống.

Tinh lọc ngữ cảnh: Thay vì bị quá tải bởi các triệu chứng phổ quát, cơ chế này giúp đánh giá và sắp xếp lại thứ tự ưu tiên lâm sàng của các bệnh lý từ cơ sở dữ liệu Neo4j trước khi chuyển đến mô hình AI.

Tối ưu tốc độ: Nhờ việc tinh gọn dữ liệu đầu vào cho mô hình Gemma3, tốc độ xử lý được cải thiện rõ rệt với thời gian phản hồi trung bình chỉ 4.06 giây, nhanh nhất đạt 2.27 giây, đáp ứng hoàn hảo tiêu chuẩn của một trợ lý y khoa thời gian thực.


## Xây dựng chuẩn đối chứng

Hệ thống được thử nghiệm dựa trên bộ dữ liệu test_dataset.json gồm 25 kịch bản lâm sàng độc lập. Bộ dữ liệu này được thiết kế chặt chẽ, bao quát 5 nhóm bệnh lý ICD-10 trọng yếu bao gồm: Máu (Nhóm D), Tuần hoàn (Nhóm I), Hô hấp (Nhóm J), Tiêu hóa (Nhóm K) và Nguyên nhân ngoại sinh (Nhóm X). Mỗi ca bệnh đều có đầy đủ câu hỏi tự nhiên, danh sách triệu chứng và đáp án chuẩn từ chuyên gia.


![image25.png](assets/image25.png)

Hình 6.1. Thành phần của mỗi test case


![image26.png](assets/image26.png)

Hình 6.2. Bảng so sánh độ chính xác chuẩn đoán


## Kết quả đánh giá theo framework RAGAS

Theo ghi nhận ngày 10/06/2026, hệ thống đạt được những chỉ số ấn tượng thông qua phương pháp chấm điểm chéo RAGAS:

Context Precision (95.83%): Khẳng định độ chính xác cực cao của ngữ cảnh được truy xuất. Sự kết hợp giữa Neo4j và Reranking đã cung cấp nguồn thông tin đầu vào gần như hoàn hảo.

Context Recall (91.30%): Cho thấy khả năng bao phủ thông tin tốt, không bỏ sót các dữ liệu thiết yếu để giải quyết ca bệnh.

Faithfulness (66.09%): Đạt mức trung bình khá. Chỉ số này phản ánh việc AI đôi khi vẫn tự suy diễn dựa trên kiến thức sẵn có thay vì bám sát hoàn toàn vào dữ liệu cứng từ đồ thị.


![image27.png](assets/image27.png)

Hình 6.3. Bảng chỉ số đánh giá chất lượng câu trả lời bằng RAGAS Framework


## Hiệu năng Chẩn đoán Thực tế

Trong điều kiện xử lý song song 25 kịch bản, hệ thống cho thấy sự ổn định với tỷ lệ phản hồi 100% và độ tin cậy trung bình đạt 99%.


![image28.png](assets/image28.png)

Hình 6.4. Thông số kết quả xử lý 25 kịch bảng song song

Tuy nhiên, hiệu quả có sự phân hóa theo nhóm bệnh:

Nhóm dẫn đầu: Bệnh tiêu hóa và bệnh về máu đạt độ chính xác rất cao nhờ dữ liệu đồ thị được thiết lập trọng số chuẩn xác và triệu chứng có tính phân loại rõ rệt.

Nhóm cần cải thiện: Nhóm bệnh ngoại sinh chỉ đạt 33%. Nguyên nhân chủ yếu là do các triệu chứng như “buồn nôn" hay "chóng mặt" quá chung chung, khiến thuật toán dễ nhầm lẫn với các bệnh lý thông thường khác.


![image29.png](assets/image29.png)

Hình 6.5. Bảng minh họa hiệu quả chẩn đoán từng mảng y khoa


# KẾT QUẢ NGHIÊN CỨU


## Những kết quả đạt được

Nghiên cứu của nhóm chúng em đã giải quyết thành công bài toán khai phá dữ liệu y khoa phức tạp bằng việc ứng dụng kiến trúc đồ thị tri thức linh hoạt kết hợp dữ liệu chuẩn mực từ Bộ Y tế Việt Nam. Nhóm đã xây dựng hoàn chỉnh chuỗi module tự động từ khâu thu thập dữ liệu thô, tiền xử lý thông minh triệt để các khoảng nhiễu dữ liệu, lưu trữ mạng lưới thực thể trên Neo4j, khai phá tri thức bằng thuật toán Cypher, cho đến khâu tích hợp AI tư vấn an toàn bảo mật. Hệ thống thể hiện tính năng công nghệ vượt trội nhờ cơ chế GraphRAG, giúp hiện thực hóa một trợ lý y khoa thông minh, có tính giải thích cao.


## Những hạn chế còn tồn tại

Mặc dù đạt được những kết quả khả quan, hệ thống vẫn tồn tại một số điểm hạn chế kỹ thuật cần khắc phục.

Phạm vi tri thức số hóa mới được kiểm định chuyên sâu trên 5 phân nhóm bệnh.

Các hệ số trọng số thiết lập trên cạnh quan hệ giữa bệnh và triệu chứng hiện tại vẫn mang tính chất tĩnh, được định hình từ hệ thống dữ liệu mẫu ban đầu chứ chưa sở hữu cơ chế học tập, cập nhật hay tinh chỉnh tự động từ các hồ sơ bệnh án biến thiên liên tục trong thực tế lâm sàng.


# KẾT LUẬN

Khai phá dữ liệu với phương pháp Graph-based CDSS là một phương pháp còn khá mới mẻ nhưng mang tính ứng dụng và hiệu quả thực tiễn cao hơn vượt trội so với phương pháp phân lớp truyền thống và sẽ còn phát triển mạnh mẽ hơn trong tương lai.

Sau khi hoàn thành đề tài “Nghiên cứu và xây dựng hệ thống hỗ trợ chẩn đoán bệnh lý dựa trên khai phá đồ thị tri thức y khoa”, nhóm em đã đạt được kết quả sau:

Tìm hiểu tổng quan về khám phá tri thức, khai phá dữ liệu, bài toán dò đường và tính toán lan truyền trọng số trên đồ thị cùng thuật toán GraphRAG để xây dựng mô hình suy luận y khoa GraphRAG.

Thu thập dữ liệu đánh giá, tiền xử lý dữ liệu với các công cụ phần mềm như Excel.

So sánh kết quả giữa phương pháp RAG và GraphRAG để làm nổi bật khả năng của GraphRAG.

Trong quá trình hoàn thành đề tài, dù nhóm em đã cố gắng tìm hiểu và thực hiện bài toán nhưng vẫn không thể tránh những thiếu sót, khiếm khuyết. Do vậy, rất mong nhận được sự đóng góp ý kiến của thầy cô để chúng em rút kinh nghiệm, cải thiện kỹ năng và tích lũy kiến thức trong môn học.


# TÀI LIỆU THAM KHẢO

TS.Đặng Thị Thu Hiền, Nguyễn Tu Trung, Bài giảng Khai phá dữ liệu

GRAG: Graph Retrieval-Augmented Generation, Yuntong Hu, Zhihan Lei, Zheng Zhang, Bo Pan, Chen Ling, Liang Zhao, 2025

Graph Retrieval-Augmented Generation: A Survey, ACM.

Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, Patrick Lewis, Ethan Perez, Aleksandra Piktus, Fabio Petroni, Vladimir Karpukhin, Naman Goyal, Heinrich Küttler, Mike Lewis, Wen-tau Yih, Tim Rocktäschel, Sebastian Riedel, và Douwe Kiela, 2020.
