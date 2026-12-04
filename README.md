# ProxyRules

为 Clash、Loon、Quantumult X 和 Shadowrocket 提供分流规则、重写规则、客户端配置和共用图标。

## 目录

- [`rule/`](rule/) 存放四个客户端的分流规则。
- [`rewrite/`](rewrite/) 存放 Loon 和 Quantumult X 的重写规则。
- [`config/Clash/`](config/Clash/) 存放 Clash 覆写配置。
- [`icon/`](icon/) 存放共用图标。
- [`script/`](script/) 存放分流规则生成脚本及测试。

## Google IP 规则

根据 [Google 官方 IP 地址清单](https://www.gstatic.com/ipranges/goog.json) 生成 IPv4 和 IPv6 分流规则，提供 [Clash](rule/Clash/GoogleIP.list)、[Loon](rule/Loon/Loon_GoogleIP.list) 和 [Quantumult X](rule/QuantumultX/QX_GoogleIP.list) 版本。

GitHub Actions 每周一 09:17（北京时间）自动同步，也可手动运行 **Sync Google IP rules**。

## AppleID、EHGallery、Picacg

| 规则 | Clash | Loon | Quantumult X |
| --- | --- | --- | --- |
| AppleID | [AppleID.list](rule/Clash/AppleID.list) | [Loon_AppleID.list](rule/Loon/Loon_AppleID.list) | [QX_AppleID.list](rule/QuantumultX/QX_AppleID.list) |
| EHGallery | [EHGallery.list](rule/Clash/EHGallery.list) | [EHGallery.list](rule/Loon/EHGallery.list) | [QX_EhViewer.list](rule/QuantumultX/QX_EhViewer.list) |
| Picacg | [Picacg.list](rule/Clash/Picacg.list) | [Picacg.list](rule/Loon/Picacg.list) | [QX_Picacg.list](rule/QuantumultX/QX_Picacg.list) |

- **AppleID**：原样保留 [blackmatrix7 的 AppleID](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Loon/AppleID) 三端规则及署名，是静态副本，不自动同步。切换订阅链接时，保留自己原来的策略组（例如 `iCloud`）；Clash 中如同时启用 `Clash_Sideload.list`，注意两个规则集都匹配 `gsa.apple.com`。QX 原文件内置策略名 `AppleID`，必要时用 `force-policy` 指向已有的策略组。[上游 GPL v2 文本](licenses/blackmatrix7-ios_rule_script-GPL-2.0.txt)
- **EHGallery**：取 [ACL4SSR 的 EHGallery 域名表](https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/EHGallery.list)，并加回本地补充的 `178.175.128.0/21`。Clash 和 Loon 带 `no-resolve`；QX 沿用原文件名、`EH` 策略和 IP 写法。
- **Picacg**：取 [v2fly 的 Picacg 数据](https://github.com/v2fly/domain-list-community/blob/master/data/picacg) 中不带 `@ads` 的规则，保留图床后缀 `diwodiwo.xyz`。未提供广告拦截；其广告子域仍可命中这个父域后缀。QX 默认策略为 `proxy`，可用 `force-policy` 指向自己的策略组。[上游 MIT 文本](licenses/v2fly-domain-list-community-MIT.txt)

Clash 的这些 `.list` 用 `behavior: classical` 和 `format: text`；Loon 按原用法在远程规则里指定 `policy`。

GitHub Actions 每周三 09:23（北京时间）检查 EHGallery 和 Picacg，也可在 **Actions → Sync service rules** 手动运行。两套上游通过校验后才生成，只有生成内容变化时才用 `GITHUB_TOKEN` 提交白名单内的六个规则文件。若默认分支禁止此令牌直推，工作流会报错，不会绕过分支保护。不会自动同步 AppleID，也不会更新完整配置或 Gist。

```sh
python3 -m unittest discover -s script -p test_update_service_rules.py
python3 script/update_service_rules.py
```
