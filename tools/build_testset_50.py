"""
tools/build_testset_50.py
Script mở rộng và chuẩn hóa bộ Benchmark Testset từ 25 lên 50 ca lâm sàng độc lập.
Bao quát 5 chương bệnh ICD-10 trọng điểm của Bộ Y tế:
- Chương J: Bệnh hệ hô hấp
- Chương I: Bệnh hệ tuần hoàn / Tim mạch
- Chương K: Bệnh hệ tiêu hóa
- Chương D: Bệnh máu và cơ quan tạo máu
- Chương X / T / A: Bệnh nhiễm trùng và nguyên nhân ngoại sinh
"""

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def main():
    base_dir = Path(__file__).resolve().parent.parent
    ref_testset_path = base_dir / "TaiLieuThamKhao" / "evaluation" / "test_dataset.json"
    output_path = base_dir / "data" / "test_dataset_50.json"

    # 1. Đọc 25 ca gốc
    with open(ref_testset_path, "r", encoding="utf-8") as f:
        original_cases = json.load(f)

    print(f"[INFO] Da nap {len(original_cases)} ca benh goc tu {ref_testset_path.name}")

    # 2. Xây dựng 25 ca bệnh lâm sàng mới bổ sung (TC26 -> TC50)
    additional_cases = [
        # Nhóm J - Hô hấp (5 ca mới)
        {
            "id": "TC26",
            "category": "J",
            "question": "Tôi bị khó thở kịch phát về đêm, thở rít, thở khò khè và tức nặng ngực từng cơn. Bệnh gì?",
            "symptoms": ["Khó thở kịch phát về đêm", "Thở rít khò khè", "Tức nặng ngực từng cơn", "Ho có đờm trong"],
            "expected_disease_id": "J45",
            "expected_disease_name": "Hen (suyễn)",
            "ground_truth": "Triệu chứng khó thở kịch phát về đêm, tiếng thở rít khò khè và tức nặng ngực từng cơn gợi ý cơn Hen phế quản cấp (mã ICD-10: J45). Bệnh nhân cần dùng thuốc giãn phế quản và tránh tiếp xúc dị nguyên."
        },
        {
            "id": "TC27",
            "category": "J",
            "question": "Bệnh nhân đau rát họng khi nuốt, sốt nhẹ, niêm mạc họng đỏ rực và ho khan. Chẩn đoán sơ bộ là gì?",
            "symptoms": ["Đau rát họng khi nuốt", "Sốt nhẹ", "Niêm mạc họng đỏ rực", "Ho khan"],
            "expected_disease_id": "J02",
            "expected_disease_name": "Viêm họng cấp",
            "ground_truth": "Các biểu hiện đau rát họng khi nuốt, sốt nhẹ và niêm mạc họng xung huyết là dấu hiệu điển hình của Viêm họng cấp (mã ICD-10: J02), đa phần do virus hoặc liên cầu khuẩn gây ra."
        },
        {
            "id": "TC28",
            "category": "J",
            "question": "Tôi bị nghẹt mũi chảy dịch nhầy đục màu vàng xanh, đau nhức vùng trán và gò má, sốt nhẹ kéo dài. Bệnh gì?",
            "symptoms": ["Nghẹt mũi chảy dịch đục vàng xanh", "Đau nhức vùng trán và gò má", "Sốt nhẹ kéo dài", "Giảm khứu giác"],
            "expected_disease_id": "J01",
            "expected_disease_name": "Viêm xoang cấp",
            "ground_truth": "Chảy dịch mũi nhầy đục màu vàng xanh kết hợp đau nhức vùng hốc mắt, trán và gò má là triệu chứng điển hình của Viêm xoang cấp (mã ICD-10: J01)."
        },
        {
            "id": "TC29",
            "category": "J",
            "question": "Bệnh nhân ho khạc đờm kéo dài nhiều tháng, khó thở tăng dần khi gắng sức, tiền sử hút thuốc lá nhiều năm. Chẩn đoán gì?",
            "symptoms": ["Ho khạc đờm mạn tính", "Khó thở tăng dần khi gắng sức", "Tiền sử hút thuốc lá", "Lồng ngực hình thùng"],
            "expected_disease_id": "J44",
            "expected_disease_name": "Bệnh phổi tắc nghẽn mạn tính khác",
            "ground_truth": "Ho đờm mạn tính kéo dài và khó thở tiến triển khi gắng sức ở người hút thuốc lá gợi ý Bệnh phổi tắc nghẽn mạn tính COPD (mã ICD-10: J44). Cần đo chức năng hô hấp để khẳng định."
        },
        {
            "id": "TC30",
            "category": "J",
            "question": "Khàn tiếng kéo dài, mất tiếng, cảm giác vướng rát thanh quản và ho khan kích ứng. Bệnh gì?",
            "symptoms": ["Khàn tiếng kéo dài", "Mất tiếng", "Cảm giác vướng rát thanh quản", "Ho khan"],
            "expected_disease_id": "J37.0",
            "expected_disease_name": "Viêm thanh quản mãn tính",
            "ground_truth": "Khàn tiếng kéo dài và ho khan rát thanh quản là biểu hiện của Viêm thanh quản mạn tính (mã ICD-10: J37.0). Cần nội soi tai mũi họng để loại trừ polyp hoặc hạt xơ dây thanh."
        },

        # Nhóm I - Tuần hoàn (5 ca mới)
        {
            "id": "TC31",
            "category": "I",
            "question": "Đau thắt ngực dữ dội sau xương ức lan lên vai trái và hàm dưới, vã mồ hôi lạnh, khó thở nghẹt thở. Cấp cứu gì?",
            "symptoms": ["Đau thắt ngực dữ dội sau xương ức", "Lan lên vai trái và hàm dưới", "Vã mồ hôi lạnh", "Khó thở nghẹt thở"],
            "expected_disease_id": "I21",
            "expected_disease_name": "Nhồi máu cơ tim cấp",
            "ground_truth": "Đau ngực dữ dội như bóp nghẹt sau xương ức lan lên vai trái kèm vã mồ hôi lạnh là cơn Nhồi máu cơ tim cấp (mã ICD-10: I21). Đây là tình trạng cấp cứu khẩn cấp đe dọa tính mạng."
        },
        {
            "id": "TC32",
            "category": "I",
            "question": "Tôi bị hồi hộp đánh trống ngực, tim đập loạn nhịp không đều, cảm giác hụt hơi và chóng mặt nhẹ. Bệnh gì?",
            "symptoms": ["Hồi hộp đánh trống ngực", "Tim đập loạn nhịp không đều", "Cảm giác hụt hơi", "Chóng mặt nhẹ"],
            "expected_disease_id": "I48",
            "expected_disease_name": "Rung nhĩ và cuồng nhĩ",
            "ground_truth": "Biểu hiện tim đập loạn nhịp hoàn toàn, đánh trống ngực kèm chóng mặt gợi ý tình trạng Rung nhĩ (mã ICD-10: I48). Bệnh nhân cần đo điện tâm đồ ECG ngay."
        },
        {
            "id": "TC33",
            "category": "I",
            "question": "Bệnh nhân khó thở khi gắng sức, khó thở phải ngồi dậy về đêm, phù hai chi dưới và mệt mỏi suy nhược. Bệnh gì?",
            "symptoms": ["Khó thở khi gắng sức", "Khó thở kịch phát về đêm phải ngồi", "Phù hai chi dưới", "Mệt mỏi suy nhược"],
            "expected_disease_id": "I50",
            "expected_disease_name": "Suy tim",
            "ground_truth": "Các dấu hiệu khó thở kịch phát về đêm, phù hai chân và giảm khả năng gắng sức là hội chứng Suy tim ứ huyết (mã ICD-10: I50)."
        },
        {
            "id": "TC34",
            "category": "I",
            "question": "Đau thắt ngực xuất hiện khi leo cầu thang hoặc xúc động, giảm đi sau khi nghỉ ngơi khoảng 5 phút. Chẩn đoán gì?",
            "symptoms": ["Đau thắt ngực khi gắng sức", "Giảm khi nghỉ ngơi", "Kéo dài vài phút", "Cảm giác đè nặng ngực"],
            "expected_disease_id": "I20",
            "expected_disease_name": "Cơn đau thắt ngực",
            "ground_truth": "Cơn đau đè nặng sau xương ức khởi phát khi gắng sức và dịu đi khi nghỉ ngơi là Cơn đau thắt ngực ổn định (mã ICD-10: I20) do thiếu máu cơ tim."
        },
        {
            "id": "TC35",
            "category": "I",
            "question": "Chân sưng to một bên, đau tức bắp chân khi đi lại, da bắp chân ấm và căng bóng. Có phải tắc mạch máu không?",
            "symptoms": ["Sưng phù chân một bên", "Đau nhức bắp chân khi đi lại", "Da bắp chân căng bóng ấm", "Nổi tĩnh mạch nông"],
            "expected_disease_id": "I80",
            "expected_disease_name": "Viêm tĩnh mạch và viêm tắc tĩnh mạch",
            "ground_truth": "Sưng phù chân một bên kèm đau tức bắp chân gợi ý Viêm tắc tĩnh mạch sâu chi dưới (mã ICD-10: I80). Cần siêu âm Doppler mạch máu cấp cứu."
        },

        # Nhóm K - Tiêu hóa (5 ca mới)
        {
            "id": "TC36",
            "category": "K",
            "question": "Bệnh nhân ợ chua, nóng rát vùng sau xương ức lan lên cổ họng sau bữa ăn, cảm giác đắng miệng và vướng họng. Chẩn đoán gì?",
            "symptoms": ["Ợ chua ợ nóng", "Rát sau xương ức lan lên họng", "Cảm giác đắng miệng", "Khó nuốt vướng họng"],
            "expected_disease_id": "K21",
            "expected_disease_name": "Bệnh trào ngược dạ dày - thực quản",
            "ground_truth": "Cảm giác ợ chua, nóng rát sau xương ức trào ngược lên họng là biểu hiện điển hình của Trào ngược dạ dày thực quản GERD (mã ICD-10: K21)."
        },
        {
            "id": "TC37",
            "category": "K",
            "question": "Đau thượng vị dữ dội lúc đói hoặc ban đêm, ăn vào đỡ đau, buồn nôn và ợ hơi chua. Bệnh gì?",
            "symptoms": ["Đau vùng thượng vị lúc đói", "Đau vào ban đêm", "Ăn vào dịu đau", "Ợ hơi chua"],
            "expected_disease_id": "K25",
            "expected_disease_name": "Loét dạ dày",
            "ground_truth": "Đau thượng vị có tính chu kỳ liên quan đến bữa ăn (đau lúc đói, ăn vào đỡ) gợi ý Loét dạ dày tá tràng (mã ICD-10: K25)."
        },
        {
            "id": "TC38",
            "category": "K",
            "question": "Đau bụng dữ dội vùng quanh rốn lan ra sau lưng sau bữa ăn nhiều dầu mỡ và rượu bia, nôn liên tục không đỡ đau bụng. Cấp cứu gì?",
            "symptoms": ["Đau bụng dữ dội lan ra sau lưng", "Khởi phát sau bữa ăn nhiều dầu mỡ rượu bia", "Nôn mửa liên tục", "Bụng chướng nhẹ"],
            "expected_disease_id": "K85",
            "expected_disease_name": "Viêm tụy cấp",
            "ground_truth": "Đau dữ dội thượng vị lan xuyên ra sau lưng kèm nôn mửa liên tục sau tiệc rượu là cơn Viêm tụy cấp (mã ICD-10: K85). Đây là cấp cứu nội ngoại khoa."
        },
        {
            "id": "TC39",
            "category": "K",
            "question": "Bệnh nhân vàng mắt vàng da, bụng chướng to có tuần hoàn bàng hệ, phù hai chân và mệt mỏi chán ăn. Bệnh gan gì?",
            "symptoms": ["Vàng da vàng mắt", "Bụng chướng cổ trướng", "Tuần hoàn bàng hệ", "Phù hai chân"],
            "expected_disease_id": "K74",
            "expected_disease_name": "Xơ hóa và xơ gan",
            "ground_truth": "Bụng chướng cổ trướng, tuần hoàn bàng hệ và vàng da là các dấu hiệu của hội chứng suy tế bào gan và tăng áp lực tĩnh mạch cửa trong Xơ gan (mã ICD-10: K74)."
        },
        {
            "id": "TC40",
            "category": "K",
            "question": "Đau quặn từng cơn vùng hạ sườn phải lan lên bả vai, kèm sốt rét run và vàng da vàng mắt. Hội chứng gì?",
            "symptoms": ["Đau quặn hạ sườn phải lan lên vai", "Sốt cao rét run", "Vàng da vàng mắt", "Nước tiểu sẫm màu"],
            "expected_disease_id": "K80",
            "expected_disease_name": "Sỏi mật",
            "ground_truth": "Tam chứng Charcot (Đau hạ sườn phải - Sốt rét run - Vàng da) là biểu hiện kinh điển của Sỏi đường mật gây tắc nghẽn và nhiễm trùng (mã ICD-10: K80)."
        },

        # Nhóm D - Bệnh máu (5 ca mới)
        {
            "id": "TC41",
            "category": "D",
            "question": "Tôi bị chóng mặt hoa mắt khi đứng dậy, da xanh xao niêm mạc nhợt, móng tay dẹt dễ gãy và rụng tóc. Bệnh máu gì?",
            "symptoms": ["Chóng mặt hoa mắt khi đứng dậy", "Da xanh niêm mạc nhợt", "Móng tay bẹt dễ gãy", "Rụng tóc mệt mỏi"],
            "expected_disease_id": "D50",
            "expected_disease_name": "Thiếu máu do thiếu sắt",
            "ground_truth": "Da xanh xao, niêm mạc nhợt nhạt kết hợp móng tay dẹt và rụng tóc là dấu hiệu điển hình của Thiếu máu do thiếu sắt (mã ICD-10: D50)."
        },
        {
            "id": "TC42",
            "category": "D",
            "question": "Xuất hiện nhiều chấm xuất huyết đỏ li ti dưới da không ngứa, chảy máu chân răng và bầm tím tự nhiên. Chẩn đoán gì?",
            "symptoms": ["Chấm xuất huyết đỏ dưới da", "Chảy máu chân răng", "Vết bầm tím tự nhiên", "Kinh nguyệt kéo dài"],
            "expected_disease_id": "D69",
            "expected_disease_name": "Ban xuất huyết và các tình trạng xuất huyết khác",
            "ground_truth": "Chấm xuất huyết dưới da tự nhiên kèm chảy máu niêm mạc gợi ý tình trạng Xuất huyết giảm tiểu cầu hoặc bệnh lý thành mạch (mã ICD-10: D69)."
        },
        {
            "id": "TC43",
            "category": "D",
            "question": "Trẻ nhỏ da xanh xao từ bé, vàng mắt nhẹ, lách to và chậm lớn, gia đình có người bị thiếu máu di truyền. Bệnh gì?",
            "symptoms": ["Da xanh xao từ nhỏ", "Vàng mắt nhẹ", "Lách to", "Chậm lớn biến dạng xương mặt"],
            "expected_disease_id": "D56",
            "expected_disease_name": "Bệnh Thalassemia",
            "ground_truth": "Thiếu máu tan máu mạn tính kết hợp lách to và yếu tố gia đình gợi ý Bệnh tan máu bẩm sinh Thalassemia (mã ICD-10: D56)."
        },
        {
            "id": "TC44",
            "category": "D",
            "question": "Bệnh nhân sốt cao nhiễm trùng tái diễn, thiếu máu nặng tiến triển và xuất huyết đa nơi dưới da. Tủy đồ giảm 3 dòng tế bào máu. Bệnh gì?",
            "symptoms": ["Nhiễm trùng tái diễn sốt cao", "Thiếu máu nặng tiến triển", "Xuất huyết dưới da và niêm mạc", "Mệt mỏi kiệt sức"],
            "expected_disease_id": "D61",
            "expected_disease_name": "Thiếu máu bất sản khác",
            "ground_truth": "Hội chứng giảm 3 dòng tế bào máu ngoại vi (hồng cầu, bạch cầu, tiểu cầu) là biểu hiện của Bệnh suy tủy / Thiếu máu bất sản (mã ICD-10: D61)."
        },
        {
            "id": "TC45",
            "category": "D",
            "question": "Người ăn chay trường bị tê bì dị cảm đầu ngón tay chân, đi đứng loạng choạng, lưỡi đỏ rát và da vàng rơm. Thiếu máu gì?",
            "symptoms": ["Tê bì dị cảm đầu chi", "Đi đứng loạng choạng", "Lưỡi đỏ trơn bóng", "Da vàng nhạt mệt mỏi"],
            "expected_disease_id": "D51",
            "expected_disease_name": "Thiếu máu do thiếu vitamin B12",
            "ground_truth": "Thiếu máu hồng cầu to kết hợp triệu chứng thần kinh (tê bì, thất điều) và viêm teo gai lưỡi ở người ăn chay là Thiếu máu do thiếu vitamin B12 (mã ICD-10: D51)."
        },

        # Nhóm X - Ngoại sinh & Chấn thương, Ngộ độc (5 ca mới)
        {
            "id": "TC46",
            "category": "X",
            "question": "Bệnh nhân uống nhầm hóa chất độc hại không rõ loại trong nhà kho, sau đó buồn nôn mửa, đau rát bỏng miệng họng và co giật. Chẩn đoán gì?",
            "symptoms": ["Uống nhầm hóa chất độc hại", "Buồn nôn nôn mửa", "Đau rát bỏng miệng họng", "Co giật khó thở"],
            "expected_disease_id": "X49",
            "expected_disease_name": "Tai nạn ngộ độc bởi và phơi nhiễm các chất hóa học và chất có hại khác không rõ đặc điểm",
            "ground_truth": "Phơi nhiễm và uống nhầm hóa chất độc hại trong sinh hoạt gây ngộ độc cấp tính đường tiêu hóa và thần kinh (mã ICD-10: X49)."
        },
        {
            "id": "TC47",
            "category": "X",
            "question": "Bệnh nhân uống quá liều thuốc an thần và dược chất không rõ nhãn mác, dẫn tới hôn mê sâu, thở chậm và đồng tử co nhỏ. Ngộ độc gì?",
            "symptoms": ["Uống quá liều thuốc", "Hôn mê sâu li bì", "Thở chậm suy hô hấp", "Đồng tử co nhỏ"],
            "expected_disease_id": "X44",
            "expected_disease_name": "Tai nạn ngộ độc do phơi nhiễm các thuốc và sinh chất không rõ đặc điểm",
            "ground_truth": "Tình trạng quá liều dược chất gây ức chế hệ thần kinh trung ương và suy hô hấp cấp (mã ICD-10: X44)."
        },
        {
            "id": "TC48",
            "category": "X",
            "question": "Bệnh nhân bị bỏng nặng vùng tay và ngực do dầu mỡ sôi bắn vào khi nấu ăn, da phồng rộp rỉ dịch và đau rát dữ dội. Chẩn đoán gì?",
            "symptoms": ["Bỏng da phồng rộp", "Đau rát dữ dội", "Tiếp xúc dầu mỡ sôi nóng", "Rỉ dịch huyết thanh"],
            "expected_disease_id": "X10",
            "expected_disease_name": "Tiếp xúc với đồ uống, thức ăn, mỡ và dầu ăn nóng",
            "ground_truth": "Tổn thương bỏng nhiệt độ cao do tiếp xúc trực tiếp với dầu mỡ sôi nóng (mã ICD-10: X10). Cần xử trí sơ cứu làm mát vết bỏng."
        },
        {
            "id": "TC49",
            "category": "X",
            "question": "Bị kẹt trong đám cháy lớn ở tòa nhà cao tầng, bệnh nhân bị bỏng da diện rộng, ngạt khói khó thở và ho sặc sụa. Chẩn đoán gì?",
            "symptoms": ["Bỏng da diện rộng", "Ngạt khí khói độc khó thở", "Phơi nhiễm đám cháy tòa nhà", "Ho sặc sụa"],
            "expected_disease_id": "X00",
            "expected_disease_name": "Phơi nhiễm cháy không kiểm soát được ở tòa nhà hay cấu trúc",
            "ground_truth": "Tổn thương kết hợp bỏng nhiệt và ngạt khí do mắc kẹt trong đám cháy tòa nhà (mã ICD-10: X00)."
        },
        {
            "id": "TC50",
            "category": "X",
            "question": "Bệnh nhân bị đâm bởi dao nhọn, có vết thương hở sâu ở ngực, chảy máu nhiều xối xả và sốc tụt huyết áp. Cấp cứu gì?",
            "symptoms": ["Vết thương hở sâu chảy máu", "Chảy máu dữ dội", "Sốc tụt huyết áp", "Tổn thương do vật sắc nhọn"],
            "expected_disease_id": "X99",
            "expected_disease_name": "Tấn công bằng vật nhọn, sắc",
            "ground_truth": "Vết thương thấu ngực do vật nhọn gây chảy máu ồ ạt và sốc mất máu cấp cứu ngoại khoa (mã ICD-10: X99)."
        }
    ]

    total_testset = original_cases + additional_cases
    print(f"[INFO] Da tong hop thanh cong bo de thi gom {len(total_testset)} ca benh.")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(total_testset, f, ensure_ascii=False, indent=2)

    print(f"[SUCCESS] Da luu thanh cong 50 ca benh vao '{output_path}'.")
    print("=" * 60)
    print("HOAN THANH BUOC 1.4: XAY DUNG GOLDEN TESTSET 50 CA BENH LAM SANG!")
    print("=" * 60)


if __name__ == "__main__":
    main()
