import time
from datetime import datetime, timezone
from github import Github, GithubException, RateLimitExceededException
from github.GithubException import BadCredentialsException, UnknownObjectException
from repordar.utils.config import get


_client = None


def get_client() -> Github:
    global _client
    if _client is not None:
        return _client
    token = get("GITHUB_TOKEN")
    if token:
        _client = Github(token, per_page=100)
    else:
        _client = Github(per_page=100)
    return _client


def reset_client():
    global _client
    _client = None


def check_rate_limit():
    client = get_client()
    try:
        rate = client.get_rate_limit()
        core = rate.core
        remaining = core.remaining
        reset_time = core.reset
        return {
            "remaining": remaining,
            "limit": core.limit,
            "reset": reset_time,
            "reset_seconds": (reset_time - datetime.now(timezone.utc)).total_seconds(),
        }
    except Exception:
        return {"remaining": 0, "limit": 0, "reset": None, "reset_seconds": 0}


def wait_if_needed():
    info = check_rate_limit()
    if info["remaining"] < 10 and info["reset_seconds"] > 0:
        wait = min(info["reset_seconds"] + 5, 60)
        time.sleep(wait)


def safe_request(func, *args, **kwargs):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            wait_if_needed()
            return func(*args, **kwargs)
        except RateLimitExceededException:
            info = check_rate_limit()
            sleep_time = min(info.get("reset_seconds", 60) + 2, 60)
            time.sleep(sleep_time)
        except BadCredentialsException:
            raise
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(2 ** attempt)
    return None


def get_repo(repo_string: str):
    client = get_client()
    try:
        return client.get_repo(repo_string)
    except UnknownObjectException:
        raise ValueError(f"Repository '{repo_string}' not found. Check the owner/repo format.")
    except BadCredentialsException:
        raise PermissionError("Invalid GitHub token. Check your GITHUB_TOKEN.")
    except Exception as e:
        raise RuntimeError(f"Failed to fetch repository: {e}")
