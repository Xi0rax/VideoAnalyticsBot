METRIC_TO_COLUMN = {
    "views": "views_count",
    "likes": "likes_count",
    "comments": "comments_count",
    "reports": "reports_count"
}


def postprocess_llm_query(query):
    if query.metric == "videos":
        query.use_delta = False

    if query.aggregation == "count_distinct" and query.metric == "videos":
        query.table = "videos"

    if query.metric != "videos" and query.use_delta:
        query.table = "video_snapshots"

    if query.table == "videos":
        query.use_delta = False

    return query


def build_sql(query) -> str:
    query = postprocess_llm_query(query)

    conditions = []

    if query.filters.creator_id:
        conditions.append(f"creator_id = '{query.filters.creator_id}'")

    if query.filters.min_value is not None:
        if query.metric == "videos":
            column = "views_count"
        else:
            column = METRIC_TO_COLUMN.get(query.metric)
            if not column:
                raise ValueError(f"Unknown metric for min_value: {query.metric}")

        if query.use_delta and query.table == "video_snapshots":
            delta_column = f"delta_{column}"
            conditions.append(f"{delta_column} >= {query.filters.min_value}")
        else:
            conditions.append(f"{column} >= {query.filters.min_value}")

    date_from = query.date_range.from_
    date_to = query.date_range.to
    date_col = "video_created_at" if query.table == "videos" else "created_at"

    if date_from and date_to:
        conditions.append(f"{date_col}::date BETWEEN '{date_from}' AND '{date_to}'")
    elif date_from:
        conditions.append(f"{date_col}::date >= '{date_from}'")
    elif date_to:
        conditions.append(f"{date_col}::date <= '{date_to}'")

    conditions = [c for c in conditions if c]
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    if query.aggregation == "count":
        select = "COUNT(*)"
    elif query.aggregation == "count_distinct":
        select = "COUNT(DISTINCT video_id)"
    elif query.aggregation == "sum":
        if query.metric == "videos":
            select = "SUM(views_count)" if not query.use_delta else "SUM(delta_views_count)"
        else:
            column = METRIC_TO_COLUMN.get(query.metric)
            if not column:
                raise ValueError(f"Unknown metric for sum: {query.metric}")
            select = f"SUM(delta_{column})" if query.use_delta else f"SUM({column})"
    else:
        raise ValueError(f"Unknown aggregation: {query.aggregation}")

    sql = f"""
        SELECT {select}
        FROM {query.table}
        {where_clause}
    """
    return sql
