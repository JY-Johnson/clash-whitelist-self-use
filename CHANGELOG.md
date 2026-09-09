# Changelog

All notable changes to this repository will be documented in this file.

## 2026-09-10

### Changed

- Published the current 2026-09-05 custom routing rules and Google Play proxy exceptions.
- Updated the Mihomo DNS overlay to the validated local-listener and split-DNS configuration.
- Added the `icloud`, `apple`, and `proxy` upstream rule providers; all eight providers now use YAML payloads from the public Loyalsoldier release.
- Updated the merge and sync scripts to generate the current rule order and fallback-based proxy groups.
- Kept node addresses, credentials, subscription tokens, and private test artifacts out of the repository.

## 2026-07-04

### Added

- Initial public repository structure
- `rules/custom-direct.txt` for self-maintained direct rules
- `scripts/build_overlay.py` to generate the whitelist overlay
- `scripts/merge_subscription.py` to merge rules into an existing Mihomo subscription
- `scripts/sync_loyalsoldier.ps1` to fetch upstream whitelist rule sets
- `THIRD_PARTY.md` to document upstream rule sources
- `example/base-subscription.yaml` as a merge input example

### Changed

- Repository branding renamed to `Clash 白名单规则（自用）`
- GitHub repository renamed to `clash-whitelist-self-use`
- Repository visibility changed from private to public
- Public repository sanitized to remove real domains, private service rules, and local network specifics
