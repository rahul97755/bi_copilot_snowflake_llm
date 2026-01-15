from app.semantic.semantic_model import SEMANTIC_MODEL

def build_sql(intent, semantic_model):
    select_parts = []
    where_parts = []
    group_by_parts = []
    having_parts = []

    # -------------------------------------------------
    # METRICS (base + derived)
    # -------------------------------------------------
    for metric in intent["metrics"]:
        meta = semantic_model["metrics"][metric]

        # Derived metric
        if meta.get("type") == "derived":
            select_parts.append(
                f"{meta['expression']} AS {metric}"
            )

        # Base metric
        else:
            col = meta["column"]
            agg = meta["aggregation"]

            if agg == "COUNT_DISTINCT":
                select_parts.append(
                    f"COUNT(DISTINCT {col}) AS {metric}"
                )
            else:
                select_parts.append(
                    f"{agg}({col}) AS {metric}"
                )

    # -------------------------------------------------
    # GROUP BY (generic – supports any dimension)
    # -------------------------------------------------
    for dim in intent.get("group_by", []):
        dim_meta = semantic_model["dimensions"][dim]

        if "expression" in dim_meta:
            select_parts.append(
                f"{dim_meta['expression']} AS {dim}"
            )
            group_by_parts.append(dim)
        else:
            select_parts.append(
                f"{dim_meta['column']} AS {dim}"
            )
            group_by_parts.append(dim_meta["column"])

    # -------------------------------------------------
    # FILTERS (WHERE)
    # -------------------------------------------------
    filters = intent.get("filters", {})

    for fname, fval in filters.items():
        if fname not in semantic_model["filters"]:
            continue

        fmeta = semantic_model["filters"][fname]

        # Range filter (e.g. dpd_range)
        # if fmeta.get("type") == "range":
        #     col = fmeta["column"]
        #     where_parts.append(
        #         f"{col} BETWEEN {fval['from']} AND {fval['to']}"


        #     )
        # Range filter (e.g. dpd)
        if fmeta.get("type") == "range":
            col = fmeta["column"]

            op = fval.get("op")

        if op == "between":
            where_parts.append(
                f"{col} BETWEEN {fval['from']} AND {fval['to']}"
            )

        elif op == "<":
            where_parts.append(f"{col} < {fval['value']}")

        elif op == "<=":
            where_parts.append(f"{col} <= {fval['value']}")

        elif op == ">":
            where_parts.append(f"{col} > {fval['value']}")

        elif op == ">=":
            where_parts.append(f"{col} >= {fval['value']}")


        # Categorical filter (e.g. age_bucket)
        elif fmeta.get("type") == "categorical":
            expr = fmeta["expression"]
            if isinstance(fval, list):
                values = ", ".join(f"'{v}'" for v in fval)
                where_parts.append(f"({expr}) IN ({values})")
            else:
                where_parts.append(f"({expr}) = '{fval}'")

    # -------------------------------------------------
    # BASE SQL
    # -------------------------------------------------
    sql = f"""
    SELECT
        {', '.join(select_parts)}
    FROM {' '.join(semantic_model['joins'])}
    """

    if where_parts:
        sql += "\nWHERE " + " AND ".join(where_parts)

    if group_by_parts:
        sql += "\nGROUP BY " + ", ".join(group_by_parts)

    # -------------------------------------------------
    # HAVING (post-aggregation filters)
    # -------------------------------------------------
    having = intent.get("having", {})

    for metric, cond in having.items():
        if metric not in intent["metrics"]:
            continue

        if "gt" in cond:
            having_parts.append(f"{metric} > {cond['gt']}")
        if "lt" in cond:
            having_parts.append(f"{metric} < {cond['lt']}")
        if "gte" in cond:
            having_parts.append(f"{metric} >= {cond['gte']}")
        if "lte" in cond:
            having_parts.append(f"{metric} <= {cond['lte']}")

    if having_parts:
        sql += "\nHAVING " + " AND ".join(having_parts)

    # -------------------------------------------------
    # ORDER BY
    # -------------------------------------------------
    order_by = intent.get("order_by")
    order = intent.get("order", "DESC")

    if order_by:
        sql += f"\nORDER BY {order_by} {order}"

    # -------------------------------------------------
    # LIMIT (Top-N)
    # -------------------------------------------------
    limit = intent.get("limit")
    if isinstance(limit, int) and limit > 0:
        sql += f"\nLIMIT {limit}"

    return sql
