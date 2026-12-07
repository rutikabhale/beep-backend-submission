"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Return a consistently cased city name, applying known aliases."""
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove common tracking parameters when comparing job URLs."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    tracking_prefixes = ("utm_",)
    tracking_names = {"gclid", "fbclid", "ref", "source"}
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith(tracking_prefixes)
        and key.lower() not in tracking_names
    ]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(query), ""))


def dedupe(jobs):
    """Remove duplicate posts by normalized company, title and city."""
    seen, seen_urls, out = set(), set(), []
    for j in jobs:
        key = (
            str(j.get("company", "")).strip().casefold(),
            str(j.get("title", "")).strip().casefold(),
            normalize_city(str(j.get("city", ""))).casefold(),
        )
        canonical_url = _canonical_url(j.get("url", ""))
        if key in seen or (canonical_url and canonical_url in seen_urls):
            continue
        seen.add(key)
        if canonical_url:
            seen_urls.add(canonical_url)
        out.append(j)
    return out


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role, returning newest posts first."""
    results = dedupe(jobs)
    if fresher_only:
        results = [job for job in results if is_fresher(job)]

    if city:
        wanted_city = normalize_city(city).casefold()
        results = [
            job for job in results
            if normalize_city(str(job.get("city", ""))).casefold() == wanted_city
        ]

    if role_contains:
        needle = role_contains.strip().casefold()
        results = [
            job for job in results
            if needle in str(job.get("title", "")).casefold()
        ]

    results = [dict(job, city=normalize_city(str(job.get("city", "")))) for job in results]
    return sorted(results, key=lambda job: str(job.get("posted_on", "")), reverse=True)
