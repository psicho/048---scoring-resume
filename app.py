from flask import Flask, render_template, request
import requests
import openai
from bs4 import BeautifulSoup
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Получаем API ключи из переменных окружения
api_key = os.getenv("OPENAI_API_KEY")  # Устанавливаем ключ OpenAI из переменной окружения
base_url = os.getenv("OPENAI_BASE_URL", "https://api.proxyapi.ru/openai/v1")


def fetch_text_from_url(url):
    try:
        response = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
            },
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        # Простейшая логика выбора основного текста:
        text = ' '.join(p.get_text() for p in soup.find_all(['p', 'li', 'h1', 'h2', 'h3']))
        return text
    except Exception as e:
        return f'Ошибка при получении текста: {e}'


def score_resume(vacancy_text, resume_text):
    prompt = (
        "Оцени, насколько резюме кандидата соответствует этой вакансии. "
        "Дай краткое заключение и выставь оценку от 1 до 10.\n"
        f"Вакансия: {vacancy_text}\n"
        f"Резюме: {resume_text}\n"
    )
    try:
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
        # ""
    except Exception as e:
        return f'Ошибка OpenAI: {e}'


@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    if request.method == 'POST':
        vacancy_url = request.form.get('vacancy_url', '')
        resume_url = request.form.get('resume_url', '')
        vacancy_text = fetch_text_from_url(vacancy_url)
        resume_text = fetch_text_from_url(resume_url)
        result = score_resume(vacancy_text, resume_text)
    return render_template('index.html', result=result)


if __name__ == '__main__':
    app.run(debug=True)
