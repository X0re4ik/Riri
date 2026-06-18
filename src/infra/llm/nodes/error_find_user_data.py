from src.infra.llm.state import GiviState


async def error_find_user_data(state: GiviState) -> dict:
    """
    [205b] Ошибка при сборе данных о сотруднике.

    Срабатывает когда ReAct-агент зациклился (>5 итераций)
    или упал в ошибку. Сообщает пользователю, что агент не справился,
    и просит повторить вопрос или обратиться к сопровождению.

    LLM: ❌ (шаблонный ответ)
    Переходы: → __END__
    """
    return {
        "message_to_user": None,
        "error_message_to_user": {
            "code": "error_find_user_data",
            "error_message": "Не могу найти данные по пользователю в БД",
        }
    }
