# Mihomo / Clash 白名单规则与订阅工具

面向 `Mihomo`、`Clash Verge` 和 `FlClash` 的白名单模式规则与订阅合并工具。

设计目标：

- 国内站点与明确指定的服务直连
- 其余未命中流量统一交给代理组
- 规则、生成器和订阅合并流程可复现
- 不在仓库中保存节点凭据或订阅令牌
- 规则来源清晰，便于长期维护

## 项目结构

- `rules/custom-direct.txt`
  - 默认自定义直连与代理例外规则
- `rules/custom-direct.private.txt`
  - 可选的本地扩展规则，默认不提交
- `dist/whitelist-overlay.yaml`
  - 根据默认规则生成的 Mihomo 覆写片段，使用现有订阅的 `节点选择` 组
- `example/base-subscription.yaml`
  - 合并脚本示例输入
- `scripts/build_overlay.py`
  - 从自定义规则生成覆写文件
- `scripts/merge_subscription.py`
  - 把白名单逻辑合并到现有订阅
- `scripts/sync_loyalsoldier.ps1`
  - 同步上游规则集
- `THIRD_PARTY.md`
  - 第三方来源说明
- `CHANGELOG.md`
  - 变更记录

## 当前白名单策略

默认规则的匹配顺序是：

1. `private`、`lancidr`、`GEOIP,LAN` 优先直连
2. 自定义直连规则与 Google Play 代理例外按顺序匹配
3. Loyalsoldier 规则集命中后分别直连或交给 `节点选择`
4. `GEOSITE,CN`、`cncidr`、`GEOIP,CN` 直连
5. 其余流量 `MATCH,节点选择`

合并脚本会生成 `GLOBAL`、`节点选择` 和 `自动故障转移` 三个策略组；故障转移组默认每 60 秒检查一次 Cloudflare HTTP 204。

## 使用方式

使用 Python 3.10 或更高版本。在仓库根目录安装 YAML 解析依赖。

```powershell
python -m pip install -r requirements.txt
```

### 1. 仅维护规则

直接编辑：

- `rules/custom-direct.txt`
- 需要私有规则时，额外创建 `rules/custom-direct.private.txt`

然后执行：

```powershell
python .\scripts\build_overlay.py
```

默认只读取公开规则，生成可提交的 `dist/whitelist-overlay.yaml`。如需同时使用本地规则，运行 `python .\scripts\build_overlay.py --private`，输出到 Git 已忽略的 `dist/whitelist-overlay.private.yaml`。已有私有规则的用户请把本地覆写路径切换到该文件。

### 2. 合并到现有订阅

```powershell
python .\scripts\merge_subscription.py `
  --base .\example\base-subscription.yaml `
  --output .\dist\subscription-merged.yaml
```

合并时自动包含本地扩展规则。输入可以提供 `proxies`、`proxy-providers` 或两者，支持行内节点和任意顶层键顺序。脚本会重建 `proxy-groups` 和 `rules`，更新同名白名单规则源，保留其他配置。原配置中引用旧策略组的自定义字段需要自行核对。

输入输出需使用不同文件。输出含原订阅中的凭据，请仅在本地使用。示例输出路径已加入 `.gitignore`，改用其他路径时请避免提交成品。

### 3. 同步 Loyalsoldier 白名单规则集

```powershell
.\scripts\sync_loyalsoldier.ps1 -OutputDir .\public\rules\loyalsoldier
```

## 验证

```powershell
python -m unittest discover -s tests -v
```

CI 会检查合并行为、私有规则隔离、公开产物与源文件是否一致，并运行示例合并。测试使用本地示例，未连接实际节点。部署前仍需使用目标 Mihomo 版本检查配置与规则源的兼容性。

## 后续方向

如果后面要继续长期维护，这几个方向最值得继续做：

- 增加 Mihomo 内核加载测试
- 增加发布到自托管规则源的辅助脚本
- 把自定义规则按主题继续拆分，例如：
  - `ai-services`
  - `china-sites`
  - `local-processes`

## 已采用的上游规则集

当前接入适合白名单模式的部分：

- `icloud`
- `apple`
- `proxy`
- `direct`
- `private`
- `cncidr`
- `lancidr`
- `applications`

未接入：

- `gfw`
- `google`
- `telegramcidr`
- `tld-not-cn`

原因很简单：这套仓库只服务于白名单模式，不额外维护“强制代理名单”。

## 安全说明

项目公开包含默认直连规则、代理例外、客户端进程兼容规则和构建脚本。使用前请根据实际网络环境审查 `rules/custom-direct.txt`。仓库仍然不包含：

- 实际节点地址
- UUID / 密码 / Reality 公钥
- 真实订阅链接中的敏感字段
- 使用者未提交的本地扩展规则

环境相关的扩展规则可以放在：

- `rules/custom-direct.private.txt`
- 本地或 VPS 环境中的私有规则源地址

真实节点配置与最终订阅发布应在私有运行环境中维护。

## 上游致谢

- Loyalsoldier: [clash-rules](https://github.com/Loyalsoldier/clash-rules)

## 许可证与来源说明

- 本仓库中的自编脚本、说明文档与自定义规则整理方式，采用 [MIT License](./LICENSE)。
- 本仓库默认不直接提交上游规则文件内容。
- `scripts/sync_loyalsoldier.ps1` 下载的上游规则文件，仍然遵循其原始项目许可证与发布条款。
- 如果你将下载后的上游规则文件继续分发、镜像或修改，请自行遵循对应上游项目的许可证要求。

更详细的第三方来源说明见：

- [THIRD_PARTY.md](./THIRD_PARTY.md)
