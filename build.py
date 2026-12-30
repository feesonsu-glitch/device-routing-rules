"""Build both clients offline using only Python 3.9+."""
import ipaddress
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "https://raw.githubusercontent.com/feesonsu-glitch/device-routing-rules/main/"
policies = {"DIRECT", "PROXY", "AI办公", "海外协作", "影音娱乐"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def parse():
    sections = {}
    seen = {}
    for i, line in enumerate((ROOT/"src/rules.txt").read_text().splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            m = re.fullmatch(r"\[([a-z0-9-]+) (\S+)( no-resolve)?\]", line)
            check(m and m[1] not in sections and m[2] in policies, i)
            name, policy, flag = m.groups()
            entries = []
            sections[name] = (policy, bool(flag), entries)
            continue
        check(sections and line.count(",") == 1, i)
        kind, value = line.split(",")
        if kind in ("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"):
            check(re.fullmatch(r"[a-zA-Z0-9_.-]+", value) and not flag, i)
        elif kind == "IP-CIDR":
            ipaddress.ip_network(value)
        elif kind == "IP-ASN":
            check(value.isdecimal() and flag, i)
        else:
            check(line == "USER-AGENT,Line*", i)
        key = line.lower()
        check(seen.setdefault(key, policy) == policy, "Conflicting rule: " + line)
        entries.append(line)
    return sections


def build():
    apple, windows, providers, output = [], [], [], {}
    for name, (policy, nr, entries) in parse().items():
        check(entries, name)
        suffix = ",no-resolve" if nr else ""
        target = "TAG主节点" if policy == "PROXY" else policy
        file = "sets/" + name + ".yaml"
        providers.append(f"""  route-{name}:
    type: http
    behavior: classical
    format: yaml
    url: {URL}{file}
    path: ./ruleset/device-routing/{name}.yaml
    interval: 21600""")
        windows.append(f"  - RULE-SET,route-{name},{target}{suffix}")
        payload = []
        for item in entries:
            apple.append(item + "," + policy + suffix)
            if item.startswith("IP-CIDR,") and ":" in item:
                item = item.replace("IP-CIDR,", "IP-CIDR6,")
            if item == "USER-AGENT,Line*":
                item = "PROCESS-NAME,LINE.exe"
            payload.append("  - " + item)
        output[file] = "payload:\n" + "\n".join(payload) + "\n"
    apple += ["GEOIP,CN,DIRECT", "FINAL,PROXY"]
    windows += ["  - GEOIP,CN,DIRECT", "  - MATCH,TAG主节点"]
    output["routing.conf"] = (ROOT/"src/apple.template").read_text().replace("{{RULES}}", "\n".join(apple))
    output["windows.yaml"] = (ROOT/"src/windows.template").read_text() + "rule-providers:\n" + "\n".join(providers) + "\nrules:\n" + "\n".join(windows) + "\n"
    checks = {
        "download-ap-aoc.tv.apple.com":"影音娱乐", "vod-ap-aoc.tv.apple.com":"影音娱乐",
        "apps.apple.com":"DIRECT", "icloud.com":"DIRECT", "www.jd.com":"DIRECT",
        "api.openai.com":"AI办公", "claude.ai":"AI办公", "gemini.google.com":"AI办公",
        "github.com":"海外协作", "youtubei.googleapis.com":"影音娱乐",
        "www.netflix.com":"影音娱乐", "seller.taobao.com":"DIRECT",
        "daily-cloudcode-pa.googleapis.com":"AI办公", "cloudcode-pa.googleapis.com":"AI办公",
        "antigravity.google":"AI办公", "antigravity.google.com":"AI办公",
        "accounts.google.com":"海外协作", "oauth2.googleapis.com":"海外协作"
    }
    for host, expected in checks.items():
        for rule in apple:
            kind, val, *parts = rule.split(",")
            if ((kind == "DOMAIN" and val == host) or
                (kind == "DOMAIN-SUFFIX" and ("."+host).endswith("."+val)) or
                (kind == "DOMAIN-KEYWORD" and val in host)):
                check(parts[0] == expected, host)
                break
        else:
            raise ValueError(host)
    for file, text in output.items():
        check(not re.search(r"(?i)(?:token=|password[:=]|ss://|/Users/|\[Proxy\]|private.key|terminal69\.win)", text), file)
        dest = ROOT/file
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    print(len(apple), "rules,", len(providers), "sets,", len(checks), "domain checks passed")


if __name__ == "__main__":
    build()
