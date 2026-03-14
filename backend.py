import os
import json
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

# ── Step 1: Load and validate CSV ─────────────────────────
def load_csv(file_bytes: bytes) -> pd.DataFrame:
    from io import BytesIO
    df = pd.read_csv(BytesIO(file_bytes))

    # Normalize column names
    df.columns = [c.strip().lower() for c in df.columns]

    required = ["username", "comment", "likes", "date"]
    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing column: '{col}'. CSV must have: username, comment, likes, date")

    df = df.dropna(subset=["comment"])
    df["comment"] = df["comment"].astype(str).str.strip()
    df["likes"] = pd.to_numeric(df["likes"], errors="coerce").fillna(0).astype(int)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    print(f"✅ Loaded {len(df)} comments")
    return df

# ── Step 2: Analyze sentiment per comment via GPT-4o ──────
def analyze_sentiments(df: pd.DataFrame) -> list:
    results = []

    for _, row in df.iterrows():
        prompt = f"""Analyze this social media comment and return ONLY a JSON object with these exact keys:
- sentiment: one of "positive", "negative", "neutral"
- emotion: one of "happy", "angry", "sad", "surprised", "neutral"
- score: a float from 0.0 (very negative) to 1.0 (very positive)
- reason: one short sentence explaining why

Comment: "{row['comment']}"

Return ONLY the JSON, no explanation, no markdown."""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        try:
            analysis = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError:
            analysis = {
                "sentiment": "neutral",
                "emotion": "neutral",
                "score": 0.5,
                "reason": "Could not analyze"
            }

        results.append({
            "username": row["username"],
            "comment": row["comment"],
            "likes": int(row["likes"]),
            "date": str(row["date"].date()) if pd.notna(row["date"]) else "Unknown",
            "sentiment": analysis.get("sentiment", "neutral"),
            "emotion": analysis.get("emotion", "neutral"),
            "score": round(float(analysis.get("score", 0.5)), 2),
            "reason": analysis.get("reason", "")
        })

    print(f"✅ Analyzed {len(results)} comments")
    return results

# ── Step 3: Build summary stats ───────────────────────────
def build_stats(results: list) -> dict:
    total = len(results)
    sentiments = {"positive": 0, "negative": 0, "neutral": 0}
    emotions = {"happy": 0, "angry": 0, "sad": 0, "surprised": 0, "neutral": 0}
    total_score = 0

    for r in results:
        sentiments[r["sentiment"]] = sentiments.get(r["sentiment"], 0) + 1
        emotions[r["emotion"]] = emotions.get(r["emotion"], 0) + 1
        total_score += r["score"]

    return {
        "total_comments": total,
        "sentiment_breakdown": {
            k: {"count": v, "percentage": round((v / total) * 100, 1)}
            for k, v in sentiments.items()
        },
        "emotion_breakdown": {
            k: {"count": v, "percentage": round((v / total) * 100, 1)}
            for k, v in emotions.items()
        },
        "average_score": round(total_score / total, 2),
        "most_liked_comment": max(results, key=lambda x: x["likes"]),
        "most_positive": max(results, key=lambda x: x["score"]),
        "most_negative": min(results, key=lambda x: x["score"]),
    }

# ── Step 4: Generate AI summary ───────────────────────────
def generate_summary(results: list, stats: dict) -> str:
    sample_comments = "\n".join([
        f"- [{r['sentiment'].upper()}] {r['comment'][:100]}"
        for r in results[:15]
    ])

    positive_pct = stats["sentiment_breakdown"]["positive"]["percentage"]
    negative_pct = stats["sentiment_breakdown"]["negative"]["percentage"]
    neutral_pct  = stats["sentiment_breakdown"]["neutral"]["percentage"]
    avg_score    = stats["average_score"]

    prompt = f"""You are a social media analyst. Analyze these comment stats and write a 3-4 sentence executive summary.

Stats:
- Total comments: {stats['total_comments']}
- Positive: {positive_pct}%
- Negative: {negative_pct}%
- Neutral: {neutral_pct}%
- Average sentiment score: {avg_score}/1.0

Sample comments:
{sample_comments}

Write an insightful summary that:
1. States the overall audience reaction
2. Highlights the dominant emotion/theme
3. Gives one actionable recommendation

Keep it professional and concise."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    summary = response.choices[0].message.content.strip()
    print("✅ Summary generated")
    return summary

# ── Main function called by app.py ────────────────────────
def analyze(file_bytes: bytes) -> dict:
    df = load_csv(file_bytes)
    results = analyze_sentiments(df)
    stats = build_stats(results)
    summary = generate_summary(results, stats)

    return {
        "stats": stats,
        "summary": summary,
        "comments": results
    }