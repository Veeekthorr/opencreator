"""Dependency-free creator analytics helpers."""

def engagement_rate(likes: int, comments: int, shares: int, impressions: int) -> float:
    if impressions <= 0:
        return 0.0
    interactions = max(0, likes) + max(0, comments) + max(0, shares)
    return round(interactions / impressions * 100, 2)

def campaign_summary(rows: list[dict]) -> dict:
    keys = ("impressions", "likes", "comments", "shares", "clicks")
    totals = {key: sum(max(0, int(row.get(key, 0) or 0)) for row in rows) for key in keys}
    totals["engagement_rate"] = engagement_rate(totals["likes"], totals["comments"], totals["shares"], totals["impressions"])
    return totals
