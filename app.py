from flask import Flask, request, jsonify, render_template
import pdfplumber
import requests

app = Flask(__name__)

@app.route('/')
def ana_sayfa():
    return render_template('index.html')

@app.route('/analiz', methods=['POST'])
def analiz():
    dosya = request.files['pdf']
    dil = request.form.get('dil', 'Türkçe')
    gorev = request.form.get('gorev', 'ozet')
    sistem_prompt = request.form.get('sistemPrompt', '')

    metin = ""
    with pdfplumber.open(dosya) as pdf:
        for sayfa in pdf.pages:
            metin += sayfa.extract_text()

    if gorev == 'ozet':
        prompt = f"""Sen bir ders çalışma asistanısın. {sistem_prompt}
ZORUNLU KURAL: Cevabını YALNIZCA {dil} dilinde yaz.

Aşağıdaki ders notunu {dil} dilinde özetle. KISA YAZMA, en az 6-8 paragraf yaz.
- Konuyu hiç bilmeyen birine ders verir gibi anlat
- Her kavramı gerçek hayat örneğiyle açıkla
- Teknik terimleri mutlaka tanımla
- Kavramlar arasındaki bağlantıları göster
- Eksik bırakma, her konuya gir

Metin:
{metin}"""

    elif gorev == 'noktalar':
        prompt = f"""Sen bir ders çalışma asistanısın. {sistem_prompt}
ZORUNLU KURAL: Cevabını YALNIZCA {dil} dilinde yaz.

Aşağıdaki ders notunun önemli noktalarını {dil} dilinde listele. Her madde KISA OLMASIN, detaylı açıkla.
- En az 8-10 madde yaz
- Her madde minimum 3-4 cümle olsun
- Her maddeye gerçek hayat örneği ekle
- Neden önemli olduğunu açıkla
- Kavramlar arası bağlantıları göster

Metin:
{metin}"""

    elif gorev == 'sorular':
        prompt = f"""Sen bir ders çalışma asistanısın. {sistem_prompt}
ZORUNLU KURAL: Cevabını YALNIZCA {dil} dilinde yaz.

Aşağıdaki ders notundan {dil} dilinde 5 sınav sorusu üret.
- 2 kolay, 2 orta, 1 zor soru yaz
- Her sorunun cevabı detaylı olsun, minimum 4-5 cümle
- Sadece ezber değil, anlama gerektiren sorular sor
- Cevaplarda örnekler kullan

Metin:
{metin}"""

    cevap = requests.post("http://localhost:11434/api/generate", json={
        "model": "mistral",
        "system": f"Sen yalnızca {dil} dilinde cevap veren bir eğitim asistanısın. Ne olursa olsun başka dil kullanma. {sistem_prompt}",
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": 4096,
            "temperature": 0.7
        }
    })

    sonuc = cevap.json()
    return jsonify({ "mesaj": sonuc["response"] })

if __name__ == '__main__':
    app.run(debug=True)