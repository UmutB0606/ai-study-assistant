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

    metin = ""
    with pdfplumber.open(dosya) as pdf:
        for sayfa in pdf.pages:
            metin += sayfa.extract_text()

    if gorev == 'ozet':
        prompt = f"Sen sadece {dil} dilinde cevap veren bir asistansın. Başka dil kullanman kesinlikle yasaktır. Aşağıdaki metni {dil} dilinde detaylı özetle. Konuyu hiç bilmeyen biri anlayacak şekilde açıkla:\n\n" + metin
    elif gorev == 'noktalar':
        prompt = f"Sen sadece {dil} dilinde cevap veren bir asistansın. Başka dil kullanman kesinlikle yasaktır. Aşağıdaki metnin en önemli noktalarını {dil} dilinde madde madde listele. Her maddeyi detaylıca açıkla:\n\n" + metin
    elif gorev == 'sorular':
        prompt = f"Sen sadece {dil} dilinde cevap veren bir asistansın. Başka dil kullanman kesinlikle yasaktır. Aşağıdaki metni okuyan bir öğrenciyi sınavda test etmek için {dil} dilinde 5 soru üret. Her sorunun cevabını da yaz:\n\n" + metin

    cevap = requests.post("http://localhost:11434/api/generate", json={
        "model": "llama3",
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": 2048
        }
    })

    sonuc = cevap.json()
    return jsonify({ "mesaj": sonuc["response"] })

if __name__ == '__main__':
    app.run(debug=True)