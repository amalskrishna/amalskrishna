
import os
import json
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime, timedelta, timezone

USERNAME = "amalskrishna"
TOKEN = os.getenv("GH_STATS_TOKEN")

REST_URL = "https://api.github.com"
GRAPHQL_URL = "https://api.github.com/graphql"

if not TOKEN:
    raise RuntimeError("GH_STATS_TOKEN environment variable is missing.")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

retry_strategy = Retry(
    total=5,
    connect=5,
    read=5,
    status=5,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=frozenset(["GET", "POST"]),
    respect_retry_after_header=True
)

adapter = HTTPAdapter(max_retries=retry_strategy)

SESSION = requests.Session()
SESSION.headers.update(HEADERS)
SESSION.mount("https://", adapter)

def get_profile():
    response = SESSION.get(
        f"{REST_URL}/user",
        headers=HEADERS,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def get_repositories():
    repositories = []
    page = 1

    while True:
        response = SESSION.get(
            f"{REST_URL}/user/repos",
            headers=HEADERS,
            params={
                "visibility": "public",
                "affiliation": "owner",
                "per_page": 100,
                "page": page
            },
            timeout=30
        )
        response.raise_for_status()

        batch = response.json()

        if not batch:
            break

        repositories.extend(batch)
        page += 1

    return repositories


def get_contributions():
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=365)

    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                color
              }
            }
          }
        }
      }
    }
    """

    variables = {
        "login": USERNAME,
        "from": start_date.isoformat(),
        "to": end_date.isoformat()
    }

    response = SESSION.post(
        GRAPHQL_URL,
        headers=HEADERS,
        json={
            "query": query,
            "variables": variables
        },
        timeout=30
    )
    response.raise_for_status()

    result = response.json()

    if "errors" in result:
        raise RuntimeError(result["errors"])

    calendar = result["data"]["user"][
        "contributionsCollection"
    ]["contributionCalendar"]

    days = []

    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            days.append({
                "date": day["date"],
                "count": day["contributionCount"],
                "color": day["color"]
            })

    return calendar["totalContributions"], days


def calculate_streaks(days):
    active_days = sum(
        1 for day in days
        if day["count"] > 0
    )

    longest_streak = 0
    current_run = 0

    for day in days:
        if day["count"] > 0:
            current_run += 1
            longest_streak = max(
                longest_streak,
                current_run
            )
        else:
            current_run = 0

    current_streak = 0
    index = len(days) - 1

    if days and days[index]["count"] == 0:
        index -= 1

    while index >= 0 and days[index]["count"] > 0:
        current_streak += 1
        index -= 1

    return active_days, current_streak, longest_streak


def main():
    print("Fetching GitHub profile...")
    profile = get_profile()

    print("Fetching repositories...")
    repositories = get_repositories()

    own_repositories = [
        repo for repo in repositories
        if not repo["fork"]
    ]

    total_stars = sum(
        repo["stargazers_count"]
        for repo in own_repositories
    )

    print("Fetching contribution calendar...")
    total_contributions, days = get_contributions()

    active_days, current_streak, longest_streak = (
        calculate_streaks(days)
    )

    stats = {
        "username": USERNAME,
        "repositories": profile["public_repos"],
        "stars": total_stars,
        "followers": profile["followers"],
        "contributions": total_contributions,
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "contribution_days": days,
        "last_updated": datetime.now(
            timezone.utc
        ).isoformat()
    }

    os.makedirs("data", exist_ok=True)

    with open("data/stats.json", "w") as file:
        json.dump(stats, file, indent=4)

    print("\nStatistics collected successfully!")

    for key, value in stats.items():
        if key != "contribution_days":
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
