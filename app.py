
import os
import gradio as gr
from google import genai
from google.genai import types

# Получаем ключ из настроек Render
API_KEY = os.getenv("GEMINI_API_KEY")

# Модель Gemini
MODEL = os.getenv(
    "GEMINI_MODEL", "gemini-3.5-flash-lite"
)

# Создаём подключение
client = genai.Client(api_key=API_KEY) if API_KEY else None

# Роль ИИ-агента
SYSTEM_INSTRUCTION = (
    "Ты Python-наставник 2026. "
    "Помогай студентам изучать Python. "
    "Объясняй темы простыми словами. "
    "Приводи короткие примеры кода. "
    "Отвечай на русском языке. "
    "Если не знаешь ответ, честно скажи об этом."
)

# Обработка сообщений
def reply_to_user(message, history):
    question = (message or "").strip()

    if not question:
        return history or [], ""

    history = list(history or [])

    if not client:
        answer = "Не настроен ключ GEMINI_API_KEY."
    else:
        try:
            # Передаём предыдущие сообщения модели
            contents = []

            for item in history[-12:]:
                role = item.get("role")
                text = item.get("content")

                if role not in ("user", "assistant"):
                    continue

                if not isinstance(text, str):
                    continue

                contents.append({
                    "role": (
                        "model" if role == "assistant"
                        else "user"
                    ),
                    "parts": [{"text": text}]
                })

            contents.append({
                "role": "user",
                "parts": [{"text": question}]
            })

            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.6
                )
            )

            answer = (
                response.text
                or "Нейросеть не вернула ответ."
            )

        except Exception as error:
            print("Ошибка Gemini:", error)
            answer = (
                "Не удалось получить ответ. "
                "Проверь настройки Gemini API."
            )

    history.append({
        "role": "user",
        "content": question
    })

    history.append({
        "role": "assistant",
        "content": answer
    })

    return history, ""


# Очистка переписки
def clear_chat():
    return [], ""


# Создание веб-страницы
with gr.Blocks(
    title="Python-наставник 2026"
) as demo:

    gr.Markdown("# 🐍 Python-наставник 2026")

    gr.Markdown(
        "ИИ-помощник для изучения программирования"
    )

    chat = gr.Chatbot(
        label="Диалог с наставником",
        type="messages",
        height=400
    )

    message = gr.Textbox(
        label="Ваш вопрос",
        placeholder="Спроси меня о Python...",
        lines=2
    )

    with gr.Row():
        send = gr.Button(
            "Отправить", variant="primary"
        )

        clear = gr.Button("Очистить диалог")

    send.click(
        reply_to_user,
        inputs=[message, chat],
        outputs=[chat, message]
    )

    message.submit(
        reply_to_user,
        inputs=[message, chat],
        outputs=[chat, message]
    )

    clear.click(
        clear_chat,
        outputs=[chat, message]
    )


# Запуск сайта на Render
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "10000"))
    )
