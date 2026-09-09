import argparse
from pathlib import Path

from build_overlay import load_custom_rules, render_rule_providers, render_rules


def fmt_list(items, indent):
    return "".join(f"{indent}- {item}\n" for item in items)


def build_proxy_groups(proxy_names: list[str]) -> str:
    groups = "proxy-groups:\n"
    groups += "  - name: GLOBAL\n"
    groups += "    type: select\n"
    groups += "    proxies:\n"
    groups += "      - 自动故障转移\n"
    groups += "      - 节点选择\n"
    groups += "      - DIRECT\n"
    groups += "      - REJECT\n"
    groups += "    default-selected: 自动故障转移\n\n"
    groups += "  - name: 节点选择\n"
    groups += "    type: select\n"
    groups += "    proxies:\n"
    groups += "      - 自动故障转移\n"
    groups += fmt_list(proxy_names + ["DIRECT"], "      ")
    groups += "    default-selected: 自动故障转移\n\n"
    groups += "  - name: 自动故障转移\n"
    groups += "    type: fallback\n"
    groups += "    proxies:\n"
    groups += fmt_list(proxy_names, "      ")
    groups += "    url: https://cp.cloudflare.com/generate_204\n"
    groups += "    interval: 60\n"
    groups += "    timeout: 5000\n"
    groups += "    lazy: false\n"
    groups += "    expected-status: 204\n"
    groups += "    max-failed-times: 3\n"
    return groups


def merge(base_path: Path, output_path: Path, rules_base_url: str) -> None:
    text = base_path.read_text(encoding="utf-8")

    proxy_start = text.find("\nproxies:\n")
    groups_start = text.find("\nproxy-groups:\n")
    rules_start = text.find("\nrules:\n", groups_start if groups_start != -1 else 0)
    if proxy_start == -1:
        raise SystemExit("expected proxies block not found")
    if groups_start == -1 or rules_start == -1:
        raise SystemExit("expected proxy-groups/rules blocks not found")

    prefix = text[:proxy_start]
    proxies_block = text[proxy_start + 1 : groups_start]

    proxy_names = []
    for line in proxies_block.splitlines():
        stripped = line.strip()
        if stripped.startswith("- name: "):
            proxy_names.append(stripped[len("- name: ") :])

    out = prefix
    if out and not out.endswith("\n"):
        out += "\n"
    out += proxies_block.rstrip() + "\n\n"
    out += render_rule_providers(rules_base_url) + "\n"
    out += build_proxy_groups(proxy_names) + "\n"
    out += render_rules(load_custom_rules())

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(out, encoding="utf-8")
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
