
import os
import gradio as gr
from google import genai
from google.genai import types

# Подключение Gemini
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

client = genai.Client(api_key=API_KEY) if API_KEY else None

# Роль ИИ-агента
SYSTEM_INSTRUCTION = (
    "Ты Python-наставник 2026. "
    "Помогай студентам изучать Python. "
    "Отвечай по-русски простыми словами. "
    "Приводи короткие примеры кода. "
    "Учитывай предыдущие сообщения пользователя. "
    "Если не уверен в ответе, честно скажи об этом."
)


# Обработка вопросов
def reply_to_user(message, chat_memory):
    question = (message or "").strip()
    chat_memory = list(chat_memory or [])

    if not question:
        return chat_memory, chat_memory, ""

    if client is None:
        answer = "Не настроен GEMINI_API_KEY."
    else:
        try:
            # История предыдущих сообщений
            contents = []

            for item in chat_memory[-12:]:
                role = item["role"]
                text = item["content"]

                contents.append(
                    types.Content(
                        role="model" if role == "assistant" else "user",
                        parts=[types.Part(text=text)]
                    )
                )

            # Новый вопрос пользователя
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=question)]
                )
            )

            # Запрос к Gemini
            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION
                )
            )

            answer = response.text or "Нет ответа от Gemini."

        except Exception as error:
            print("Ошибка Gemini:", repr(error))
            answer = (
                "Не удалось получить ответ. "
                "Проверьте подключение Gemini API."
            )

    # Сохраняем вопрос и ответ в память
    new_memory = chat_memory + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer}
    ]

    # Обновляем чат, память и поле ввода
    return new_memory, new_memory, ""


# Очистка всей переписки
def clear_chat():
    return [], [], ""


# Создание интерфейса
with gr.Blocks(title="Python-наставник 2026") as demo:

    gr.Markdown("# 🐍 Python-наставник 2026")
    gr.Markdown("ИИ-помощник для изучения Python")

    chat = gr.Chatbot(
        label="Диалог с наставником",
        height=400
    )

    # Отдельная память текущего диалога
    memory = gr.State(value=[])

    message = gr.Textbox(
        label="Ваш вопрос",
        placeholder="Спроси меня о Python...",
        lines=2
    )

    with gr.Row():
        send = gr.Button("Отправить", variant="primary")
        clear = gr.Button("Очистить диалог")

    send.click(
        reply_to_user,
        inputs=[message, memory],
        outputs=[chat, memory, message]
    )

    message.submit(
        reply_to_user,
        inputs=[message, memory],
        outputs=[chat, memory, message]
    )

    clear.click(
        clear_chat,
        outputs=[chat, memory, message]
    )


# Запуск сайта на Render
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "10000"))
    )
