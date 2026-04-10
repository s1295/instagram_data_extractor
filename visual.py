import json
import re
from statistics import mean
from collections import Counter
import matplotlib.pyplot as plt
import os

def analyze_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    profile = data.get("profile", {})
    posts = data.get("raw_data", {}).get("posts", [])

    username = profile.get("username", "unknown")
    followers = profile.get("followers", 0)

    # --- Engagement ---
    likes = [p.get("likes", 0) for p in posts]
    comments = [p.get("comments", 0) for p in posts]

    avg_likes = mean(likes) if likes else 0
    avg_comments = mean(comments) if comments else 0
    engagement_rate = ((avg_likes + avg_comments) / followers * 100) if followers else 0

    # --- Hashtags ---
    captions = [p.get("caption", "") for p in posts]
    hashtags = []
    for cap in captions:
        hashtags.extend(re.findall(r"#\w+", cap.lower()))

    top_tags = Counter(hashtags).most_common(5)

    # --- Structured Output ---
    result = {
        "username": username,
        "followers": followers,
        "avg_likes": round(avg_likes, 2),
        "avg_comments": round(avg_comments, 2),
        "engagement_rate_%": round(engagement_rate, 2),
        "top_hashtags": top_tags
    }

    return result


def plot_graph(result):
    username = result["username"]

    # Create output folder
    os.makedirs("analysis_output", exist_ok=True)

    # --- Bar Graph ---
    plt.figure()
    plt.bar(
        ["Followers", "Avg Likes", "Avg Comments"],
        [result["followers"], result["avg_likes"], result["avg_comments"]]
    )
    plt.title(f"{username} - Basic Metrics")
    plt.tight_layout()
    plt.savefig(f"analysis_output/{username}_metrics.png")

    # --- Hashtag Graph ---
    if result["top_hashtags"]:
        tags, counts = zip(*result["top_hashtags"])

        plt.figure()
        plt.bar(tags, counts)
        plt.title(f"{username} - Top Hashtags")
        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.savefig(f"analysis_output/{username}_hashtags.png")

    print(f"✅ Graphs saved in 'analysis_output/' folder")


def main():
    file_path = input("Enter JSON file path: ")

    result = analyze_json(file_path)

    print("\n📊 Structured Analysis:\n")
    for k, v in result.items():
        print(f"{k}: {v}")

    plot_graph(result)


if __name__ == "__main__":
    main()