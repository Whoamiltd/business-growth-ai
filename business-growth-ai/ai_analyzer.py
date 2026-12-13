import requests


def get_ai_analysis(api_key, model, data, result):
    if not api_key or not model:
        raise RuntimeError("Настройте подключение OpenRouter в .env.")
    prompt = {"business": data, "calculated_metrics": result}
    payload = {"model": model, "temperature": 0.4, "max_tokens": 1800, "messages": [
        {"role": "system", "content": "Ты осторожный консультант малого бизнеса. Отвечай по-русски. Используй только переданные факты; не выдумывай цифры и не обещай результат. При недостатке данных скажи об этом. Прибыль называй расчётной до налогов и неучтённых расходов. Для каждой рекомендации укажи действие, почему, как, показатель и приоритет. Дай оценку, 3 точки роста, 3 действия, повторные продажи, средний чек, маржинальность, гипотезы партнёрств и риски."},
        {"role": "user", "content": "Проанализируй входные данные JSON: " + str(prompt)}]}
    try:
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "X-Title": "Business Growth AI"}, json=payload, timeout=(5, 25))
        response.raise_for_status()
        content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "")
        if not content:
            raise RuntimeError("Сервис вернул пустой ответ.")
        return content
    except requests.Timeout as exc:
        raise RuntimeError("OpenRouter не ответил вовремя. Повторите попытку.") from exc
    except requests.RequestException as exc:
        code = getattr(getattr(exc, "response", None), "status_code", None)
        raise RuntimeError(f"Не удалось связаться с OpenRouter{f' (HTTP {code})' if code else ''}. Проверьте подключение и настройки.") from exc
