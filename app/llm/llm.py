import json

from openai import AsyncOpenAI

from app.config import settings
from app.logger.logging_config import logger
from app.utils.string_cleaner import clean_json_string

client = AsyncOpenAI(
    api_key=settings.yandex_cloud_api_key,
    base_url="https://rest-assistant.api.cloud.yandex.net/v1",
    project=settings.yandex_cloud_folder,
)

SYSTEM_PROMPT = """
Ты парсер аналитических запросов к БД.

Верни ТОЛЬКО JSON строго по схеме.
Любой другой текст запрещён.

=== ДОСТУПНЫЕ ТАБЛИЦЫ ===

videos:
- id
- creator_id
- video_created_at
- views_count
- likes_count
- comments_count
- reports_count

video_snapshots:
- id
- video_id
- views_count
- likes_count
- comments_count
- reports_count
- delta_views_count
- delta_likes_count
- delta_comments_count
- delta_reports_count
- created_at

=== ПРАВИЛА ===

1. "Сколько видео" → table="videos", metric="videos", aggregation="count"
2. Итоговые значения за всё время → table="videos", use_delta=false
3. Рост / прирост / «выросли», «новые» → table="video_snapshots", use_delta=true
4. "Сколько разных видео" → aggregation="count_distinct"
5. Метрики:
   - «просмотры» → metric="views"
   - «лайки» → metric="likes"
   - «комментарии» → metric="comments"
   - «жалобы» → metric="reports"
   - «видео» → metric="videos" (специальный случай)
6. Фильтр по creator_id:
   - если явно указан id → filters.creator_id="uuid"
   - иначе → null
7. Фильтр по минимальному значению:
   - «больше N», «не меньше N» → filters.min_value=N
   - для metric="videos" min_value применяется к views_count
8. Даты:
   - одиночная дата: «28 ноября 2025» → from=to="2025-11-28"
   - диапазон: «с 1 по 5 ноября 2025» → from="2025-11-01", to="2025-11-05"
   - если дат нет → from=null, to=null
9. Если фильтров нет → creator_id=null, min_value=null, from=null, to=null
10. Защита:
    - use_delta=true только для table="video_snapshots"
    - aggregation="sum" применяется только к числовым метрикам (views, likes, comments, reports)
    - aggregation="count_distinct" только для «сколько разных видео»

=== СХЕМА JSON ===

{
  "table": "videos | video_snapshots",
  "metric": "videos | views | likes | comments | reports",
  "aggregation": "count | sum | count_distinct",
  "use_delta": true | false,
  "filters": {
    "creator_id": "uuid | null",
    "min_value": number | null
  },
  "date_range": {
    "from": "YYYY-MM-DD" | null,
    "to": "YYYY-MM-DD" | null
  }
}

Верни ТОЛЬКО JSON, без каких-либо пояснений, markdown или текста.
"""


async def ask_llm(user_text: str) -> dict:
    logger.info("Отправляем запрос LLM: %s", user_text)
    response = await client.responses.create(
        model=f"gpt://{settings.yandex_cloud_folder}/{settings.yandex_cloud_model}",
        temperature=0,
        max_output_tokens=500,
        instructions=SYSTEM_PROMPT,
        input=user_text,
    )

    text = clean_json_string(response.output_text)
    print(text)

    logger.debug("Ответ LLM: %s", text)

    return json.loads(text)
