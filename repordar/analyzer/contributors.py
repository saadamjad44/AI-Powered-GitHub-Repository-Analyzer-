from repordar.utils.github_client import safe_request


def analyze_contributors(repo) -> dict:
    try:
        contributors_data = safe_request(repo.get_contributors)
        contributors = []
        total_contributions = 0

        if contributors_data:
            for c in contributors_data:
                contributors.append({
                    "login": c.login,
                    "contributions": c.contributions,
                    "type": c.type,
                    "role": "Owner" if c.login == repo.owner.login else "Collaborator",
                })
                total_contributions += c.contributions

        weekly_activity = []
        stats_data = safe_request(repo.get_stats_contributors)
        if stats_data:
            for s in stats_data[:10]:
                if s.weeks:
                    recent = sum(w.c for w in s.weeks[-8:])
                    weekly_activity.append({
                        "author": s.author.login if s.author else "unknown",
                        "recent_4weeks_commits": recent,
                    })

        return {
            "contributors": contributors,
            "total_count": len(contributors),
            "total_contributions": total_contributions,
            "weekly_activity": weekly_activity,
        }

    except Exception as e:
        return {
            "contributors": [],
            "total_count": 0,
            "total_contributions": 0,
            "error": str(e),
            "weekly_activity": [],
        }
