# AVEE Rules

适用于 Clash Mi / mihomo 的分流覆写。只维护 [AVEE-rules.yaml](AVEE-rules.yaml) 中的 `rules` 列表，节点和策略组由各设备上的原订阅提供。

[查看规则](AVEE-rules.yaml) · [更新记录](CHANGELOG.md) · [提交历史](https://github.com/Unicorn886/AVEE-rules/commits/main/AVEE-rules.yaml)

## 在 Clash Mi 使用

**前提**　原配置中有名为 `AVEE` 的策略组，大小写一致。保留原订阅、已验证的 TUN 和 DNS 设置，使用规则模式。

1. 先备份当前可用的本地覆写。在一台设备上打开当前订阅对应的自定义覆写设置。
2. 若客户端支持从 URL 添加 YAML 覆写，使用下方链接。若只能选择本地文件，下载后按本地覆写方式导入，更新时需重新导入。
3. 将覆写应用到原订阅，重新加载配置。检查生效的规则列表，确保前面没有其他 `MATCH` 提前截断。内置覆写可能继续修改合并结果。
4. 新建连接，在面板中核对命中的规则和策略。确认正常后，再在其他设备上绑定同一份覆写。远程刷新时间取决于客户端设置。

**跟随 main 的链接**

```text
https://raw.githubusercontent.com/Unicorn886/AVEE-rules/main/AVEE-rules.yaml
```

这份文件没有节点，也没有 `payload`。请勿将它填入节点订阅或 `rule-providers`。更新失败时先保留原本可用的覆写，待网络恢复后重试。

## 检查分流

规则自上而下匹配。前面的特例有意覆盖后面的通用域名规则。

| 测试目标 | 预期策略 | 核对重点 |
| --- | --- | --- |
| `www.bilibili.com`、`www.qq.com` | DIRECT | 国内常用服务 |
| `chatgpt.com`、`raw.githubusercontent.com` | AVEE | AI 服务和规则下载 |
| `www.apple.com` / `developer.apple.com` | DIRECT / AVEE | 开发者站点优先 |
| `cn.bing.com` / `www.bing.com` | DIRECT / AVEE | 精确匹配优先 |
| `steamcontent.com` / `store.steampowered.com` | DIRECT / AVEE | 内容下载和商店分开 |
| `adservice.google.com` | REJECT | 广告规则优先于 Google 通用规则 |

显式域名和 IP 规则之后，`GEOIP,CN,DIRECT` 匹配中国 IP，`MATCH,AVEE` 处理剩余流量。如果面板完全看不到目标连接，先核对流量是否进入客户端。这个文件不控制 TUN。

## 维护与回退

1. 从 `main` 新建分支。只改与问题有关的条目，特例放在通用规则之前。不要整体排序。
2. 在 [scripts/check.py](scripts/check.py) 的 `CASES` 增加对应目标，运行 `python scripts/check.py`。脚本仅使用 Python 标准库，检查本项目限定的 YAML 写法、重复项、网段、兜底顺序和样例首条命中。它不查询 DNS 或 GEOIP，也不模拟完整内核。
3. 更新 [CHANGELOG.md](CHANGELOG.md)，提交 Pull Request。检查通过后用一台设备试用候选文件，核对面板再合入 `main`。合入后刷新其他设备。
4. 需要临时固定版本时，在提交历史中打开已知正常的版本并复制该文件的 Raw 链接。需要全设备回退时，用新提交恢复旧文件，再让各设备刷新原链接。

公开提交前查看全部差异。不要上传原始订阅、访问令牌、节点配置、面板密钥或原始日志。`.gitignore` 只能减少本地误提交，网页上传和已跟踪的文件仍需手动检查。

参考资料：[Clash Mi 覆写顺序](https://clashmi.app/guide/faq) · [mihomo 路由规则](https://wiki.metacubex.one/config/rules/)
