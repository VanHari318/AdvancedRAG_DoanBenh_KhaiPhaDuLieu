import requests
import pandas as pd

URL = "https://ccs.whiteneuron.com/api/ICD10/root?lang=vi"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print("🚀 Đang kết nối thẳng vào API của hệ thống...")
response = requests.get(URL, headers=headers)

if response.status_code == 200:
    json_data = response.json() 
    
    if json_data.get("status") == "success":
        raw_items = json_data.get("data", [])
        cleaned_list = []
        
        for item in raw_items:
            inner_data = item.get("data", {})
            cleaned_list.append({
                "Loại cấp độ": item.get("model"),          
                "Mã khoảng bệnh": item.get("id"),        
                "Đã là cấp cuối chưa": item.get("is_leaf"), 
                "Mã số chương": inner_data.get("code"),    
                "Tên chương tiếng Việt": inner_data.get("name") 
            })
            
        df = pd.DataFrame(cleaned_list)
        df.to_csv("icd10_cac_chuong_goc.csv", index=False, encoding="utf-8-sig")
        
        print(f"🎉 Thành công! Đã quét được {len(cleaned_list)} Chương gốc của Bộ Y Tế.")
        print("💾 File đã lưu: 'icd10_cac_chuong_goc.csv'")
        
    else:
        print("❌ API trả về trạng thái không thành công.")
else:
    print(f"❌ Không thể gọi tới API. Mã lỗi hệ thống: {response.status_code}")