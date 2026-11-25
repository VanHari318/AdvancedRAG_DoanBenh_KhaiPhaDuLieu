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
    base_cases_path = base_dir / "data" / "raw" / "clinical_cases_base_25.json"
    output_path = base_dir / "data" / "test_dataset_50.json"

    # 1. Đọc 25 ca lâm sàng nền tảng từ tầng dữ liệu thô dự án (data/raw/)
    with open(base_cases_path, "r", encoding="utf-8") as f:
        original_cases = json.load(f)

    print(f"[INFO] Da nap {len(original_cases)} ca benh nen tang tu {base_cases_path.name}")

    # 2. Xây dựng 25 ca bệnh lâm sàng mới bổ sung (TC26 -> TC50) bám sát danh mục triệu chứng Bộ Y tế
    additional_cases = [
        # Nhóm J - Hô hấp (5 ca mới)
        {
            "id": "TC26",
            "category": "J",
            "question": "Tôi bị khó thở kịch phát, thở rít khò khè, ho về đêm và sáng sớm kèm nặng ngực. Có phải bệnh hen suyễn không?",
            "symptoms": ["Khó thở kịch phát", "Thở rít khò khè", "Ho về đêm và sáng sớm", "Nặng ngực"],
            "expected_disease_id": "J45",
            "expected_disease_name": "Hen [suyễn]",
            "ground_truth": "Triệu chứng khó thở kịch phát, thở rít khò khè, ho về đêm và sáng sớm kèm nặng ngực là biểu hiện điển hình của Hen [suyễn] (mã ICD-10: J45)."
        },
        {
            "id": "TC27",
            "category": "J",
            "question": "Bệnh nhân bị đau rát họng, nuốt vướng đau, sốt nhẹ và ho khan. Có phải viêm họng cấp không?",
            "symptoms": ["Đau rát họng", "Nuốt vướng đau", "Sốt nhẹ", "Ho khan"],
            "expected_disease_id": "J02",
            "expected_disease_name": "Viêm họng cấp",
            "ground_truth": "Các biểu hiện đau rát họng, nuốt vướng đau, sốt nhẹ và ho khan là dấu hiệu điển hình của Viêm họng cấp (mã ICD-10: J02)."
        },
        {
            "id": "TC28",
            "category": "J",
            "question": "Tôi bị đau nhức vùng mặt xoang, chảy dịch mũi đặc, nghẹt mũi và giảm khứu giác. Có phải viêm xoang cấp không?",
            "symptoms": ["Đau nhức vùng mặt xoang", "Chảy dịch mũi đặc", "Nghẹt mũi", "Giảm khứu giác"],
            "expected_disease_id": "J01",
            "expected_disease_name": "Viêm xoang cấp",
            "ground_truth": "Đau nhức vùng mặt xoang kết hợp chảy dịch mũi đặc, nghẹt mũi và giảm khứu giác là triệu chứng điển hình của Viêm xoang cấp (mã ICD-10: J01)."
        },
        {
            "id": "TC29",
            "category": "J",
            "question": "Bệnh nhân khó thở khi gắng sức, ho khạc đờm kéo dài, thở khò khè và nặng ngực. Có phải bệnh phổi tắc nghẽn mãn tính không?",
            "symptoms": ["Khó thở khi gắng sức", "Ho khạc đờm kéo dài", "Thở khò khè", "Nặng ngực"],
            "expected_disease_id": "J44",
            "expected_disease_name": "Các bệnh phổi tắc nghẽn mãn tính khác",
            "ground_truth": "Ho khạc đờm kéo dài, khó thở khi gắng sức, thở khò khè và nặng ngực gợi ý Các bệnh phổi tắc nghẽn mãn tính khác (mã ICD-10: J44)."
        },
        {
            "id": "TC30",
            "category": "J",
            "question": "Bệnh nhân bị khàn tiếng, ho khan ong óng, đau vùng thanh quản và khó thở thanh quản. Có phải viêm thanh quản mãn tính?",
            "symptoms": ["Khàn tiếng", "Ho khan ong óng", "Đau vùng thanh quản", "Khó thở thanh quản"],
            "expected_disease_id": "J37.0",
            "expected_disease_name": "Viêm thanh quản mãn tính",
            "ground_truth": "Khàn tiếng, ho khan ong óng, đau vùng thanh quản và khó thở thanh quản là biểu hiện của Viêm thanh quản mãn tính (mã ICD-10: J37.0)."
        },

        # Nhóm I - Tuần hoàn (5 ca mới)
        {
            "id": "TC31",
            "category": "I",
            "question": "Bệnh nhân đau ngực trái dữ dội, đau lan ra tay trái, khó thở và vã mồ hôi. Có phải nhồi máu cơ tim cấp không?",
            "symptoms": ["Đau ngực trái dữ dội", "Đau lan ra tay trái", "Khó thở", "Vã mồ hôi"],
            "expected_disease_id": "I21",
            "expected_disease_name": "Nhồi máu cơ tim cấp",
            "ground_truth": "Đau ngực trái dữ dội lan ra tay trái kèm khó thở và vã mồ hôi là cơn Nhồi máu cơ tim cấp (mã ICD-10: I21)."
        },
        {
            "id": "TC32",
            "category": "I",
            "question": "Tôi bị mạch không đều, hồi hộp đánh trống ngực, hụt hơi và chóng mặt. Có phải rung nhĩ và cuồng nhĩ không?",
            "symptoms": ["Mạch không đều", "Hồi hộp đánh trống ngực", "Hụt hơi", "Chóng mặt"],
            "expected_disease_id": "I48",
            "expected_disease_name": "Rung nhĩ và cuồng nhĩ",
            "ground_truth": "Biểu hiện mạch không đều, hồi hộp đánh trống ngực, hụt hơi và chóng mặt gợi ý tình trạng Rung nhĩ và cuồng nhĩ (mã ICD-10: I48)."
        },
        {
            "id": "TC33",
            "category": "I",
            "question": "Bệnh nhân khó thở khi nằm, phù chân, gan to và mệt mỏi kéo dài. Có phải suy tim không?",
            "symptoms": ["Khó thở khi nằm", "Phù chân", "Gan to", "Mệt mỏi kéo dài"],
            "expected_disease_id": "I50",
            "expected_disease_name": "Suy tim",
            "ground_truth": "Các dấu hiệu khó thở khi nằm, phù chân, gan to và mệt mỏi kéo dài là hội chứng Suy tim (mã ICD-10: I50)."
        },
        {
            "id": "TC34",
            "category": "I",
            "question": "Bệnh nhân bị đau thắt ngực khi gắng sức, đau đỡ khi nghỉ ngơi và cảm giác đè nặng ngực trái. Có phải cơn đau thắt ngực?",
            "symptoms": ["Đau thắt ngực khi gắng sức", "Đau đỡ khi nghỉ ngơi", "Cảm giác đè nặng ngực trái"],
            "expected_disease_id": "I20",
            "expected_disease_name": "Cơn đau thắt ngực",
            "ground_truth": "Đau thắt ngực khi gắng sức, đỡ khi nghỉ ngơi kèm cảm giác đè nặng ngực trái là Cơn đau thắt ngực (mã ICD-10: I20)."
        },
        {
            "id": "TC35",
            "category": "I",
            "question": "Chân bị sưng đau một bên chân, da vùng chân nóng đỏ và đau tăng khi đi lại. Có phải viêm tĩnh mạch và tắc tĩnh mạch?",
            "symptoms": ["Sưng đau một bên chân", "Da vùng chân nóng đỏ", "Đau tăng khi đi lại"],
            "expected_disease_id": "I80",
            "expected_disease_name": "Viêm tĩnh mạch và tắc tĩnh mạch",
            "ground_truth": "Sưng đau một bên chân, da vùng chân nóng đỏ và đau tăng khi đi lại gợi ý Viêm tĩnh mạch và tắc tĩnh mạch (mã ICD-10: I80)."
        },

        # Nhóm K - Tiêu hóa (5 ca mới)
        {
            "id": "TC36",
            "category": "K",
            "question": "Bệnh nhân thường xuyên bị khó tiêu, đầy bụng và ợ hơi sau bữa ăn. Có phải chứng khó tiêu chức năng không?",
            "symptoms": ["Khó tiêu", "Đầy bụng", "Ợ hơi"],
            "expected_disease_id": "K30",
            "expected_disease_name": "Khó tiêu chức năng",
            "ground_truth": "Biểu hiện khó tiêu, đầy bụng và ợ hơi kéo dài là triệu chứng điển hình của Khó tiêu chức năng (mã ICD-10: K30)."
        },
        {
            "id": "TC37",
            "category": "K",
            "question": "Tôi hay bị đau bụng, thay đổi thói quen đại tiện và đầy bụng. Có phải hội chứng ruột kích thích không?",
            "symptoms": ["Đau bụng", "Thay đổi thói quen đại tiện", "Đầy bụng"],
            "expected_disease_id": "K58",
            "expected_disease_name": "Hội chứng ruột kích thích",
            "ground_truth": "Đau bụng kèm thay đổi thói quen đại tiện và đầy bụng gợi ý Hội chứng ruột kích thích (mã ICD-10: K58)."
        },
        {
            "id": "TC38",
            "category": "K",
            "question": "Bệnh nhân bị đau bụng dữ dội, buồn nôn và sốt cao cấp tính. Có phải viêm tụy cấp không?",
            "symptoms": ["Đau bụng dữ dội", "Buồn nôn", "Sốt cao"],
            "expected_disease_id": "K85",
            "expected_disease_name": "Viêm tụy cấp",
            "ground_truth": "Đau bụng dữ dội kèm buồn nôn và sốt cao gợi ý tình trạng Viêm tụy cấp (mã ICD-10: K85)."
        },
        {
            "id": "TC39",
            "category": "K",
            "question": "Bệnh nhân có biểu hiện bụng to, vàng da và mệt mỏi suy giảm chức năng gan. Có phải gan xơ hóa và xơ gan không?",
            "symptoms": ["Bụng to", "Vàng da", "Mệt mỏi"],
            "expected_disease_id": "K74",
            "expected_disease_name": "Gan xơ hóa và xơ gan",
            "ground_truth": "Bụng to, vàng da và mệt mỏi là các dấu hiệu điển hình của Gan xơ hóa và xơ gan (mã ICD-10: K74)."
        },
        {
            "id": "TC40",
            "category": "K",
            "question": "Bệnh nhân bị đau hạ sườn phải, vàng da và buồn nôn. Có phải bệnh sỏi mật không?",
            "symptoms": ["Đau hạ sườn phải", "Vàng da", "Buồn nôn"],
            "expected_disease_id": "K80",
            "expected_disease_name": "Sỏi mật",
            "ground_truth": "Đau hạ sườn phải kèm vàng da và buồn nôn là biểu hiện kinh điển của Sỏi mật (mã ICD-10: K80)."
        },

        # Nhóm D - Bệnh máu (5 ca mới)
        {
            "id": "TC41",
            "category": "D",
            "question": "Tôi bị da xanh xao niêm mạc nhợt, mệt mỏi hoa mắt chóng mặt, móng tay khô dễ gãy và nhịp tim nhanh khi gắng sức. Có phải thiếu máu do thiếu sắt?",
            "symptoms": ["Da xanh xao niêm mạc nhợt", "Mệt mỏi hoa mắt chóng mặt", "Móng tay khô dễ gãy", "Nhịp tim nhanh khi gắng sức"],
            "expected_disease_id": "D50",
            "expected_disease_name": "Thiếu máu do thiếu sắt",
            "ground_truth": "Da xanh xao niêm mạc nhợt, mệt mỏi hoa mắt chóng mặt, móng tay khô dễ gãy và nhịp tim nhanh khi gắng sức là dấu hiệu của Thiếu máu do thiếu sắt (mã ICD-10: D50)."
        },
        {
            "id": "TC42",
            "category": "D",
            "question": "Xuất hiện chấm nốt xuất huyết dưới da, chảy máu chân răng mũi, thời gian chảy máu kéo dài và xuất huyết tiêu hóa. Có phải ban xuất huyết không?",
            "symptoms": ["Chấm nốt xuất huyết dưới da", "Chảy máu chân răng mũi", "Thời gian chảy máu kéo dài", "Xuất huyết tiêu hóa"],
            "expected_disease_id": "D69",
            "expected_disease_name": "Ban xuất huyết và các tình trạng xuất huyết khác",
            "ground_truth": "Chấm nốt xuất huyết dưới da kèm chảy máu chân răng mũi, thời gian chảy máu kéo dài là biểu hiện của Ban xuất huyết và các tình trạng xuất huyết khác (mã ICD-10: D69)."
        },
        {
            "id": "TC43",
            "category": "D",
            "question": "Trẻ bị da xanh xao niêm mạc nhợt, vàng da vàng mắt, nước tiểu sẫm màu và lách to. Có phải bệnh Thalassaemia không?",
            "symptoms": ["Da xanh xao niêm mạc nhợt", "Vàng da vàng mắt", "Nước tiểu sẫm màu", "Lách to"],
            "expected_disease_id": "D56",
            "expected_disease_name": "Bệnh Thalassaemia",
            "ground_truth": "Da xanh xao niêm mạc nhợt, vàng da vàng mắt, nước tiểu sẫm màu và lách to gợi ý Bệnh Thalassaemia (mã ICD-10: D56)."
        },
        {
            "id": "TC44",
            "category": "D",
            "question": "Bệnh nhân có da xanh xao niêm mạc nhợt, vàng da vàng mắt, nước tiểu sẫm màu và lách to. Có phải các thể suy tủy xương khác không?",
            "symptoms": ["Da xanh xao niêm mạc nhợt", "Vàng da vàng mắt", "Nước tiểu sẫm màu", "Lách to"],
            "expected_disease_id": "D61",
            "expected_disease_name": "Các thể suy tủy xương khác",
            "ground_truth": "Biểu hiện thiếu máu, da xanh xao niêm mạc nhợt, vàng da vàng mắt và lách to phù hợp với Các thể suy tủy xương khác (mã ICD-10: D61)."
        },
        {
            "id": "TC45",
            "category": "D",
            "question": "Người bệnh bị da xanh xao niêm mạc nhợt, mệt mỏi hoa mắt chóng mặt, móng tay khô dễ gãy và nhịp tim nhanh khi gắng sức. Có phải thiếu máu do thiếu vitamin B12?",
            "symptoms": ["Da xanh xao niêm mạc nhợt", "Mệt mỏi hoa mắt chóng mặt", "Móng tay khô dễ gãy", "Nhịp tim nhanh khi gắng sức"],
            "expected_disease_id": "D51",
            "expected_disease_name": "Thiếu máu do thiếu vitamin B12",
            "ground_truth": "Da xanh xao niêm mạc nhợt, mệt mỏi hoa mắt chóng mặt và nhịp tim nhanh khi gắng sức phù hợp với Thiếu máu do thiếu vitamin B12 (mã ICD-10: D51)."
        },

        # Nhóm X - Ngoại sinh & Chấn thương, Ngộ độc (5 ca mới)
        {
            "id": "TC46",
            "category": "X",
            "question": "Bệnh nhân bị co giật, nôn mửa, buồn nôn, đau bụng và chóng mặt do phơi nhiễm các chất hóa học và chất có hại khác. Chẩn đoán gì?",
            "symptoms": ["Co giật", "Nôn mửa", "Buồn nôn", "Đau bụng", "Chóng mặt"],
            "expected_disease_id": "X49",
            "expected_disease_name": "Tai nạn ngộ độc bởi và phơi nhiễm các chất hóa học và chất có hại khác không rõ đặc điểm",
            "ground_truth": "Co giật, nôn mửa, buồn nôn, đau bụng và chóng mặt sau phơi nhiễm hóa chất là Tai nạn ngộ độc bởi và phơi nhiễm các chất hóa học và chất có hại khác (mã ICD-10: X49)."
        },
        {
            "id": "TC47",
            "category": "X",
            "question": "Bệnh nhân bị co giật, nôn mửa, buồn nôn, đau bụng và chóng mặt do tai nạn ngộ độc phơi nhiễm các thuốc và sinh chất. Ngộ độc gì?",
            "symptoms": ["Co giật", "Nôn mửa", "Buồn nôn", "Đau bụng", "Chóng mặt"],
            "expected_disease_id": "X44",
            "expected_disease_name": "Tai nạn ngộ độc do phơi nhiễm các thuốc và sinh chất không rõ đặc điểm",
            "ground_truth": "Co giật, nôn mửa, buồn nôn, đau bụng và chóng mặt do thuốc là Tai nạn ngộ độc do phơi nhiễm các thuốc và sinh chất không rõ đặc điểm (mã ICD-10: X44)."
        },
        {
            "id": "TC48",
            "category": "X",
            "question": "Bệnh nhân bị bỏng da, phồng rộp da, đau rát và đỏ da do tiếp xúc với đồ uống, thức ăn, mỡ và dầu ăn nóng. Chẩn đoán gì?",
            "symptoms": ["Bỏng da", "Phồng rộp da", "Đau rát", "Đỏ da"],
            "expected_disease_id": "X10",
            "expected_disease_name": "Tiếp xúc với đồ uống, thức ăn, mỡ và dầu ăn nóng",
            "ground_truth": "Bỏng da, phồng rộp da, đau rát và đỏ da do tiếp xúc với đồ uống, thức ăn, mỡ và dầu ăn nóng (mã ICD-10: X10)."
        },
        {
            "id": "TC49",
            "category": "X",
            "question": "Bệnh nhân bị bỏng da, ngạt khí CO, khó thở và đau rát do phơi nhiễm cháy không kiểm soát được ở tòa nhà. Chẩn đoán gì?",
            "symptoms": ["Bỏng da", "Ngạt khí CO", "Khó thở", "Đau rát"],
            "expected_disease_id": "X00",
            "expected_disease_name": "Phơi nhiễm cháy không kiểm soát được ở tòa nhà hay cấu trúc",
            "ground_truth": "Bỏng da, ngạt khí CO, khó thở và đau rát do Phơi nhiễm cháy không kiểm soát được ở tòa nhà hay cấu trúc (mã ICD-10: X00)."
        },
        {
            "id": "TC50",
            "category": "X",
            "question": "Bệnh nhân có vết thương hở, chảy máu, sốc mất máu và đau dữ dội do bị tấn công bằng vật nhọn, sắc. Cấp cứu gì?",
            "symptoms": ["Vết thương hở", "Chảy máu", "Sốc mất máu", "Đau dữ dội"],
            "expected_disease_id": "X99",
            "expected_disease_name": "Tấn công bằng vật nhọn, sắc",
            "ground_truth": "Vết thương hở, chảy máu, sốc mất máu và đau dữ dội do Tấn công bằng vật nhọn, sắc (mã ICD-10: X99)."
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
