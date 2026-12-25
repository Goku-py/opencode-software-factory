"""Read-only Sentry issue triage. Live access requires an explicit --live flag."""
import argparse
import json
import os
from pathlib import Path
import re
import urllib.request

SLUG = re.compile(r"[A-Za-z0-9_-]+\Z")


def summarize(issues, mappings):
    groups = {}
    for issue in issues:
        # Never copy event messages, user data, stack locals or request payloads.
        key = str(issue.get("shortId", ""))
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", key):
            continue
        level = issue.get("level", "unknown")
        if level not in ("fatal", "error", "warning", "info", "debug"):
            level = "unknown"
        release = issue.get("release")
        version = release.get("version", "") if isinstance(release, dict) else ""
        version = version if re.fullmatch(r"[A-Za-z0-9._+-]{1,80}", version) else "unknown"
        source = mappings.get(key)
        if source and (Path(source).is_absolute() or ".." in Path(source).parts):
            source = None
        groups[key] = {"issue": key, "severity": level, "release": version,
                       "probable_source": source, "task": f"Investigate {key} using authorized issue access",
                       "regression_test": "Reproduce with a synthetic fixture and verify the corrected behavior"}
    return list(groups.values())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--fixture", type=Path)
    group.add_argument("--live", action="store_true")
    p.add_argument("--config", type=Path, required=True, help="Project JSON with organization, project and optional mappings")
    args = p.parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        if args.fixture:
            issues = json.loads(args.fixture.read_text(encoding="utf-8"))
        else:
            org, project = config["organization"], config["project"]
            token = os.environ.get("SENTRY_AUTH_TOKEN")
            if not SLUG.fullmatch(org) or not SLUG.fullmatch(project) or not token:
                raise ValueError("Configuration or token missing")
            url = f"https://sentry.io/api/0/projects/{org}/{project}/issues/?query=is%3Aunresolved"
            request = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
            # Refuse redirects to avoid forwarding the authorization header elsewhere.
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *a, **kw):
                    return None
            with urllib.request.build_opener(NoRedirect).open(request, timeout=20) as response:
                issues = json.loads(response.read(4 * 1024 * 1024))
        print(json.dumps(summarize(issues, config.get("mappings", {})), indent=2))
        return 0
    except Exception:
        print("Triage NOT_TESTED or failed. Check configuration and authorized access locally.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
