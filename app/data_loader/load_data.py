import json
import asyncio
import asyncpg
from uuid import UUID
from datetime import datetime

DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/bot_analyzer"


def parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


async def load_data():
    conn = await asyncpg.connect(DATABASE_URL)

    with open("videos.json", "r", encoding="utf-8") as f:
        data = json.load(f)["videos"]

    for video in data:
        await conn.execute(
            """
            INSERT INTO videos (
                id, creator_id, video_created_at,
                views_count, likes_count, comments_count, reports_count,
                created_at, updated_at
            )
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)
            ON CONFLICT (id) DO NOTHING
            """,
            UUID(video["id"]),
            UUID(video["creator_id"]),
            parse_ts(video["video_created_at"]),
            video["views_count"],
            video["likes_count"],
            video["comments_count"],
            video["reports_count"],
            parse_ts(video["created_at"]),
            parse_ts(video["updated_at"]),
        )

        for snap in video["snapshots"]:
            await conn.execute(
                """
                INSERT INTO video_snapshots (
                    id, video_id,
                    views_count, likes_count, comments_count, reports_count,
                    delta_views_count, delta_likes_count,
                    delta_comments_count, delta_reports_count,
                    created_at, updated_at
                )
                VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12)
                ON CONFLICT (id) DO NOTHING
                """,
                UUID(snap["id"]),
                UUID(snap["video_id"]),
                snap["views_count"],
                snap["likes_count"],
                snap["comments_count"],
                snap["reports_count"],
                snap["delta_views_count"],
                snap["delta_likes_count"],
                snap["delta_comments_count"],
                snap["delta_reports_count"],
                parse_ts(snap["created_at"]),
                parse_ts(snap["updated_at"]),
            )

    await conn.close()


if __name__ == "__main__":
    asyncio.run(load_data())
