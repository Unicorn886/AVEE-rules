"""Offline checks for the deliberately small YAML subset used in this repo."""
from collections import Counter
from ipaddress import ip_address, ip_network
from pathlib import Path
import re

FILE = Path(__file__).resolve().parents[1] / "AVEE-rules.yaml"
END = ["GEOIP,CN,DIRECT", "MATCH,AVEE"]
CASES = {
    "DIRECT": [
        "localhost", "nas.home.arpa", "192.168.1.1", "fd01::1", "::1",
        "cn.bing.com", "www.apple.com", "www.bilibili.com", "www.qq.com",
        "store.steamcontent.com", "www.example.cn", "login.microsoftonline.com",
    ],
    "AVEE": [
        "www.bing.com", "developer.apple.com", "testflight.apple.com",
        "apps.apple.com", "www.googleapis.cn", "chatgpt.com", "api.openai.com",
        "raw.githubusercontent.com", "store.steampowered.com", "8.8.8.8",
        "2001:67c:4e8::1", "203.208.40.1",
    ],
    "REJECT": ["adservice.google.com", "ads.doubleclick.net"],
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse(text):
    lines = text.splitlines()
    require(lines and lines[0] == "rules:", "Expected rules: on line 1")
    rows, seen = [], {}
    for n, line in enumerate(lines[1:], 2):
        require(not re.search(r"://|(?:token|secret|password|uuid|sid)\s*[:=]", line, re.I),
                f"Line {n}: possible link or credential")
        if not line.strip() or line.startswith("  #"):
            continue
        require(re.fullmatch(r"  - [a-zA-Z0-9.,:/-]+", line), f"Line {n}: unexpected YAML")
        rows.append((n, line[4:]))
    require([v for _, v in rows[-2:]] == END, "Restore the final GEOIP and MATCH rules")
    parsed = []
    for n, value in rows[:-2]:
        fields = value.split(",")
        require(len(fields) in (3, 4), f"Line {n}: invalid field count")
        kind, target, policy, *flags = fields
        require(policy in {"AVEE", "DIRECT", "REJECT"}, f"Line {n}: unknown policy")
        if kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
            require(not flags and len(target) <= 253 and all(
                re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                for label in target.split(".")), f"Line {n}: invalid domain or options")
        elif kind in {"IP-CIDR", "IP-CIDR6"}:
            require("/" in target and flags == ["no-resolve"], f"Line {n}: check CIDR and no-resolve")
            target = ip_network(target, strict=True)
            require(target.version == (6 if kind == "IP-CIDR6" else 4), f"Line {n}: wrong IP version")
        else:
            raise ValueError(f"Line {n}: unsupported rule type")
        key = (kind, target)
        require(key not in seen, f"Line {n}: duplicate or conflict with line {seen.get(key)}")
        seen[key] = n
        parsed.append((kind, target, policy))
    return parsed


def first_match(rules, host):
    # Test explicit matches only. Do not simulate DNS, GEOIP or the fallback.
    try:
        addr = ip_address(host)
    except ValueError:
        addr = None
    for kind, target, policy in rules:
        if kind == "DOMAIN" and host == target:
            return policy
        if kind == "DOMAIN-SUFFIX" and (host == target or host.endswith("." + target)):
            return policy
        if kind.startswith("IP-") and addr is not None and addr in target:
            return policy
    return None


def check(text):
    rules = parse(text)
    for expected, hosts in CASES.items():
        for host in hosts:
            actual = first_match(rules, host)
            require(actual == expected, f"{host}: expected {expected}, got {actual}")
    counts = Counter(policy for _, _, policy in rules)
    counts.update(row.split(",")[-1] for row in END)
    print(f"{len(rules)+2} rules {dict(counts)}, {sum(map(len, CASES.values()))} cases passed")


if __name__ == "__main__":
    check(FILE.read_text(encoding="utf-8"))
