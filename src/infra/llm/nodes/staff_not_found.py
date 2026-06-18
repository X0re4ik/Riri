from src.infra.llm.state import GiviState


async def staff_not_found(state: GiviState) -> dict:
    """
    [0d04] Сотрудник не найден в системе.

    Формирует ответ с просьбой перепроверить т.н. или ФИО.

    LLM: ❌ (шаблонный ответ)
    Переходы: → __END__
    """
    return {
        "message_to_user": None,
        "error_message_to_user": {
            "code": "STAFF_NOT_FOUND",
            "error_message": "Извините, к сожалению я не располагаю информацией по данному сотруднику",
        },
    }
