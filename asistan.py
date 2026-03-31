import pdfplumber

import requests

pdf_yolu = "test.pdf"

with pdfplumber.open(pdf_yolu) as pdf:
    metin = ""
    for sayfa in pdf.pages:
        metin += sayfa.extract_text()

print("PDF okundu! Karakter sayısı:", len(metin))

dil = input("Özet hangi dilde olsun? (Örnek: Türkçe, İngilizce, Japonca, Arapça...): ")

url = "http://localhost:11434/api/generate"

istek = {
    "model": "llama3",
    "prompt": f"Aşağıdaki metni {dil} dilinde detaylı şekilde özetle. Metnin ana konusunu, önemli noktalarını ve kritik detayları açıkla. Yalnızca {dil} dilini kullan:\n\n" + metin[:3000],
    "stream": False
}

print("AI'ya gönderiliyor, lütfen bekle...")

cevap = requests.post(url, json=istek)

sonuc = cevap.json()
print("\nAI'nın özeti:")
print(sonuc["response"])