"""Aynı veriyi ilişkisel tablolardan ve JSONB'den okuma süresini karşılaştırır."""
import statistics
import time
import pandas as pd
from db import engine, sql

JSON_QUERY = "SELECT doc FROM customers_json ORDER BY customer_id"


def relational():
    return pd.read_sql(sql("features.sql"), engine)


def jsonb():
    return pd.json_normalize(pd.read_sql(JSON_QUERY, engine)["doc"].tolist())


for name, fn in [("İlişkisel (3 tablo JOIN)", relational), ("JSONB doküman", jsonb)]:
    fn()  # ısınma turu
    times = []
    for _ in range(30):
        start = time.perf_counter()
        fn()
        times.append((time.perf_counter() - start) * 1000)
    print(f"{name}: medyan {statistics.median(times):.1f} ms")

print(pd.read_sql("""
    SELECT t AS tablo, pg_size_pretty(pg_total_relation_size(t::regclass)) AS boyut
    FROM unnest(ARRAY['customers','services','contracts','customers_json']) AS t
""", engine).to_string(index=False))
