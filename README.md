# 多设备分流规则

此仓库仅发布路由策略。各设备自行导入节点，节点选择、登录状态、设备权限和模块分别管理。不要上传节点订阅地址、凭据或客户端数据备份。

## Mac、iPhone、iPad

在 Shadowrocket 的「配置」页点 +，粘贴下面的远程地址，下载后选择「使用配置」。首页全局路由选「配置」。保留原本地文件作回退。

https://raw.githubusercontent.com/feesonsu-glitch/device-routing-rules/main/routing.conf

进入「设置 → 更新 → 配置」，打开「自动后台更新」。Mac 实测间隔可选 1 天或 7 天，建议选 1 天。重启设备或强制退出后，重新打开应用。iOS/iPadOS 允许后台刷新。系统可能延后执行，需要立即刷新时点远程配置的「更新」。本地导入或隔空投送的副本需重新按网址添加。节点订阅的更新开关单独管理。

## Windows

Clash Verge Rev 导入 Clash Meta 订阅后，先备份旧扩展。右键该订阅 → 编辑扩展配置（Merge），复制 [windows.yaml 全文](https://raw.githubusercontent.com/feesonsu-glitch/device-routing-rules/main/windows.yaml)，保存并使用规则模式。此扩展替换分组和路由，保留订阅提供的节点。首次使用检查全部 40 个规则集已加载，原始文件域名需能访问。每 21600 秒检查一次。改变分组、规则集名称、顺序或策略时需重新粘贴扩展。

## 策略与检查

AI办公默认新加坡 03，若名称与订阅不符，手动选择有效的普通倍率节点。海外协作和影音娱乐默认跟随主节点。Apple TV 的 download-ap-aoc.tv.apple.com 和 vod-ap-aoc.tv.apple.com 优先使用影音娱乐。Windows 上 LINE 使用进程名匹配，未移植 Apple URL 重写。各设备首次启用后应核对实际节点与访问结果。

## 维护与回退

只改 src/rules.txt 对应分段的域名或 IP 条目，保持分段头及顺序不变。一个分段对应一个 Windows 远程规则集。发布到 main 后由 GitHub Actions 构建，校验成功后提交两端产物。也可以在仓库根目录运行 python3 build.py 和 ruby verify.rb 后一并提交。自动化需要允许 Actions 写入仓库。发布前检查改动，不要将私有信息写进公开仓库。

回退时在 GitHub 历史中找到上一个正常版本，恢复该版本的 src/rules.txt 并提交，等待构建完成后刷新客户端。紧急回退可直接选用原本地配置或恢复原 Merge 内容。不同客户端的缓存刷新时间可能不同。
