import argparse
import io
from pathlib import Path

from ruamel.yaml import YAML, YAMLError

from build_overlay import load_custom_rules, rule_providers, whitelist_rules


def build_proxy_groups(names: list[str], providers: list[str]) -> list[dict]:
    selection = {
        "name": "节点选择",
        "type": "select",
        "proxies": ["自动故障转移", *names, "DIRECT"],
        "default-selected": "自动故障转移",
    }
    fallback = {
        "name": "自动故障转移",
        "type": "fallback",
        "url": "https://cp.cloudflare.com/generate_204",
        "interval": 60,
        "timeout": 5000,
        "lazy": False,
        "expected-status": 204,
        "max-failed-times": 3,
    }
    if names:
        fallback["proxies"] = names
    if providers:
        selection["use"] = providers.copy()
        fallback["use"] = providers
    return [
        {
            "name": "GLOBAL",
            "type": "select",
            "proxies": ["自动故障转移", "节点选择", "DIRECT", "REJECT"],
            "default-selected": "自动故障转移",
        },
        selection,
        fallback,
    ]


def merge(base_path: Path, output_path: Path, rules_base_url: str) -> None:
    if output_path.exists() and output_path.samefile(base_path):
        raise SystemExit("Use a different output file to keep the original subscription.")

    yaml = YAML(typ="rt")
    yaml.width = 4096
    yaml.preserve_quotes = True
    yaml.indent(mapping=2, sequence=4, offset=2)
    try:
        config = yaml.load(base_path.read_text(encoding="utf-8-sig"))
    except YAMLError as exc:
        # Parser exceptions may include a line containing a subscription token.
        mark = getattr(exc, "problem_mark", None)
        where = f" at line {mark.line + 1}" if mark else ""
        raise SystemExit(f"Invalid subscription YAML{where}.") from None
    if not isinstance(config, dict):
        raise SystemExit("Expected a subscription mapping.")

    proxies = config.get("proxies", [])
    providers = config.get("proxy-providers", {})
    if not isinstance(proxies, list) or not isinstance(providers, dict):
        raise SystemExit("Expected a proxies list and/or a proxy-providers mapping.")
    if not proxies and not providers:
        raise SystemExit("No proxies or proxy-providers found.")

    names = []
    seen = {"GLOBAL", "节点选择", "自动故障转移", "DIRECT", "REJECT"}
    for index, proxy in enumerate(proxies, 1):
        name = proxy.get("name") if isinstance(proxy, dict) else None
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise SystemExit(f"Missing, duplicate or reserved proxy name at entry {index}.")
        names.append(name)
        seen.add(name)
    if any(not isinstance(name, str) or not name.strip() for name in providers):
        raise SystemExit("Expected non-empty proxy-provider names.")

    existing = config.get("rule-providers", {})
    if not isinstance(existing, dict):
        raise SystemExit("Expected a rule-providers mapping.")
    config["rule-providers"] = {**existing, **rule_providers(rules_base_url)}
    config["proxy-groups"] = build_proxy_groups(names, list(providers))
    config["rules"] = whitelist_rules(load_custom_rules(include_private=True))

    result = io.StringIO()
    yaml.dump(config, result)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(result.getvalue(), encoding="utf-8", newline="\n")
    print(f"wrote {output_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, help="Base subscription yaml path")
    parser.add_argument("--output", required=True, help="Merged subscription yaml path")
    parser.add_argument(
        "--rules-base-url",
        default="https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release",
        help="Base URL for self-hosted Loyalsoldier rule files",
    )
    args = parser.parse_args()
    merge(Path(args.base), Path(args.output), args.rules_base_url)


if __name__ == "__main__":
    main()
