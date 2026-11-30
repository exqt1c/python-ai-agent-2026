
import os
import gradio as gr
from google import genai
from google.genai import types

# Настройки Gemini
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

client = genai.Client(api_key=API_KEY) if API_KEY else None

# Роль агента
SYSTEM_INSTRUCTION = (
    "Ты Python-наставник для студентов. "
    "Объясняй Python простыми словами и приводи короткие примеры. "
    "Отвечай по-русски. Если не уверен, скажи об этом."
)


# Получение ответа от Gemini
def reply_to_user(message, history):
    question = (message or "").strip()
    history = list(history or [])

    if not question:
        return history, ""

    if client is None:
        answer = "Не задан GEMINI_API_KEY в настройках Render."
    else:
        try:
            contents = []

            # Передаём историю переписки

for item in history[-12:]:
    role = item.get("role")
    content = item.get("content", "")

    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        text = "\n".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )
    else:
        text = ""

    if role in ("user", "assistant") and text.strip():
        contents.append(
            types.Content(
                role="model" if role == "assistant" else "user",
                parts=[types.Part(text=text)]
            )
        )


            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=question)]
                )
            )

            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION
                )
            )

            answer = response.text or "Gemini не вернул текст ответа."

        except Exception as error:
            print("Ошибка Gemini:", repr(error))
            answer = (
                "Не удалось получить ответ. "
                "Проверьте ключ и модель Gemini."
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


# Интерфейс сайта
with gr.Blocks(title="Python-наставник 2026") as demo:

    gr.Markdown("# 🐍 Python-наставник 2026")
    gr.Markdown("ИИ-помощник для изучения Python")

    chat = gr.Chatbot(
        label="Диалог с наставником",
        height=400
    )

    message = gr.Textbox(
        label="Ваш вопрос",
        placeholder="Спроси о Python...",
        lines=2
    )

    with gr.Row():
        send = gr.Button("Отправить", variant="primary")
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


# Запуск приложения на Render
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "10000"))
    )
