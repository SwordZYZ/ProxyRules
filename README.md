# ProxyRules

为 Clash、Loon、Quantumult X 和 Shadowrocket 提供分流规则、重写规则、客户端配置和共用图标。

## 目录

- [`rule/`](rule/) 存放四个客户端的分流规则。
- [`rewrite/`](rewrite/) 存放 Loon 和 Quantumult X 的重写规则。
- [`config/Clash/`](config/Clash/) 存放 Clash 覆写配置。
- [`icon/`](icon/) 存放共用图标。
- [`script/`](script/) 存放 Google IP 规则生成脚本。

## Google IP 规则

根据 [Google 官方 IP 地址清单](https://www.gstatic.com/ipranges/goog.json) 生成 IPv4 和 IPv6 分流规则，提供 [Clash](rule/Clash/GoogleIP.list)、[Loon](rule/Loon/Loon_GoogleIP.list) 和 [Quantumult X](rule/QuantumultX/QX_GoogleIP.list) 版本。

GitHub Actions 每周一 09:17（北京时间）自动同步，也可手动运行 **Sync Google IP rules**。
