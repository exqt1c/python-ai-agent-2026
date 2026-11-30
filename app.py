
# Создание веб-страницы
with gr.Blocks(title="Python-наставник 2026") as demo:

    gr.Markdown("# 🐍 Python-наставник 2026")

    gr.Markdown(
        "ИИ-помощник для изучения программирования"
    )

    chat = gr.Chatbot(
        label="Диалог с наставником",
        height=400
    )

    message = gr.Textbox(
        label="Ваш вопрос",
        placeholder="Спроси меня о Python...",
        lines=2
    )

    with gr.Row():
        send = gr.Button(
            "Отправить",
            variant="primary"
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
