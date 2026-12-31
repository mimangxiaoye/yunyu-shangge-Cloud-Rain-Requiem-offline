## 12/31 对了对了，我忘了一件事，我从来都没适配过战帆的dlc，因为我没有dlc我把这件事给忘记了，后面会修复。突然发现烤肉社更新了，但是更新了啥啊，修复一点点bug还要端上来，也就是只有一两个真有用(例如修复了骑兵冲锋的bug)，为何不来个大更新，我看看需要适配吗，最近不怎么玩了，可能适配新版慢一点

## 12/24 当前进度：已适配最新 Bannerlord `v1.5.7`（buildid 26566465），可下载 `v1.5.7` 补丁直接覆盖游玩

## 12/31 当前进度：已适配最新 Bannerlord `v1.5.8`（buildid 27601196），可下载 `v1.5.8` 补丁直接覆盖游玩

### 更新日志（`v1.2.12` → `v1.5.8`）
- **合并说明**：本 `v1.5.8` 补丁已完整覆盖此前 `v1.4.8` 与 `v1.5.7` 适配的全部内容，无需再单独安装旧版补丁；原 `v1.2.12` 基础包用户直接覆盖本补丁即可升级至 `v1.5.8`。
- **`v1.5.7` → `v1.5.8` 阶段修复（本版新增）**：
  - **`CaptivityEvents.dll`（修复 Harmony/反射失效目标）**：`IncidentsCampaignBehaviour` 已将事件冷却与结算逻辑迁移至 `TaleWorlds.CampaignSystem.Incidents.IncidentManager`，原 `CEIncidentsCampaignBehaviourPatch` 在 `harmony.PatchAll()` 阶段找不到 `OnIncidentResolved`。已使用 `scripts/v158/PatchCe158.cs` 将 `[HarmonyPatch]`、`_incidentsOnCooldown`、`_lastGlobalIncidentCooldown`、`GetCooldownTimeDelegate`、`Prefix` 参数及 `.cctor` 中的 `AccessTools` 反射全部重定向至 `IncidentManager`（`IncidentResolved` / `GetCooldownTime`）。
  - **Harmony 目标复扫**：`CheckHarmony158b.exe` 静态校验由 `OK=22, MISS=1` 变为 **`OK=23, MISS=0`**。
  - **注释同步**：`Modules\HFor1.2\SubModule.xml` 中禁用 `HighHeels.dll` / `MixAndMatchWeaponPack.dll` 的注释更新为 `v1.5.8`。
- **`v1.4.8` → `v1.5.7` 阶段修复（已包含）**：
  - **`YunyuDiag.dll`（`zCENaoxiaoqi` / `HFor1.2`）**：`TaleWorlds.ModuleManager.ModuleHelper.GetModules()` 无参重载已移除，改为 `ModuleHelper.GetActiveModules()` 并重新编译部署。
  - **`CaptivityEvents.dll`（`v1.4.5.1400` 兼容补丁）**：修复 6 处 `v1.5.7` 破坏性 API 变更（`CEIncidentHandler::RegisterIncident`、`GetOccurableEventsForTrigger`、`CECaptivityLeave`、`ConsequenceTeleportPlayer`、`CEBrothelClanFinanceItemVM`）。
- **`v1.2.12` → `v1.4.8` 阶段修复（已包含）**：
  - 补齐 `Modules\zCENaoxiaoqi\Settings\CEModuleCustom.xml`（注册 75 个自定义 `CESkill`，修复新版 CaptivityEvents 跳过自定义模组弹窗的问题）。
  - 合并 38 张加载插图至 `Modules\zCENaoxiaoqi\AssetPackages\pack0.tpac`，并新增 `YunyuLoadingRandom.dll` 实现随机加载图。
  - `HFor1.2\SubModule.xml` 禁用不兼容新版本的 `HighHeels.dll` 与 `MixAndMatchWeaponPack.dll`。
  - 修复多处事件 XML XSD 校验、重名事件、断链跳转、`'One Handed'` 技能拼写与缺失背景图占位符引用。
- **ABI 静态扫描通过**：`CaptivityEvents.dll`、`YunyuDiag.dll`、`YunyuLoadingRandom.dll`、`ModderLords.CompatSync.dll`、`Bannerlord.ButterLib.dll`、`Bannerlord.UIExtenderEx.dll`、`MCMv5.dll` 均为 `UnresolvedAsm=0 / MissingTypes=0 / MissingMembers=0`。

### 前置依赖清单（v1.5.8 必装）
| 前置模块 | 模块 ID | 已验证版本 | 来源 |
| --- | --- | --- | --- |
| Harmony | `Bannerlord.Harmony` | `v2.4.3.251` | 创意工坊 / NexusMods |
| ButterLib | `Bannerlord.ButterLib` | `v2.12.0` | 创意工坊 `2859232415` |
| UIExtenderEx | `Bannerlord.UIExtenderEx` | `v3.0.3` | 创意工坊 `2859222409` |
| Mod Configuration Menu v5 | `Bannerlord.MBOptionScreen` | `v5.13.1` | 创意工坊 `2859238197` |
| Captivity Events | `zCaptivityEvents` | `v1.4.5.1400`（已打 `v1.5.8` 补丁） | 补丁包内含 |

> **v1.5.8 补丁用法**：先按下方 `v1.0.1` 安装基础整包，再将 Release `v1.5.8` 中的 `yunyu-shangge-v1.5.8-patch.zip` 解压覆盖到游戏根目录（`Mount & Blade II Bannerlord`）。

---

## 我创建了个交流群啊 (https://discord.gg/VbaA6EvTY ] 第一次创建，进群请参考规则，否则会被踢出

当然了，我所制作的开源指的是大家可以在不赞助的情况下免费游玩皮肤包和最新版（只有有本地文件才可以，当前我放出来的就是我本地的文件，买的 呜呜呜，我的大洋）（作者网站没了，你之前赞助了也玩不了），其他东西暂未开源，因为其他东西没什么好开源的，只能通过图片逆向去制作模型，但制作了模型好像也没什么用了。所以可以理解为最后一个版本吧，没什么好东西。。。。

## 12/20 当前进度：正在提取模型

## 12/22 当前进度：已找到之前作者提供的加载插图，本人已经将nsfw插图和sfw插图结合，但是进入游戏之后点击设置崩溃，正在寻找错误原因，找到了，是4前置的问题，我将升级此mod到1.4.8版本 
至此此mod将不适合工作场景，因为无法通过自己选择nsfw或sfw插图，可能后续会弄到设置当中，但不一定，说不准

## 12/23 当前进度已支持此mod升级到了本体版本1.4.8，现在下载最新版本即可游玩，支持1.4.8本体，同时图片已经被解密了，可以直接通过文件夹访问图片，而不是游戏内


**中文** | [English](README_EN.md)

## 不出意外的话 1.0.1版本应该就是最后一个版本了，这个版本加入了原来没有的日志，以及移除了莫名其妙的弹窗啊，因为本人在deepseek上花的没米了，所以先暂停了，如果你想支持我，这是我的爱发电 https://afdian.com/a/mimangxiaoye | https://www.patreon.com/c/mimangxiaoye/membership 当然，这并非强制，你完全可以不赞助，赞助的金额我会实打实的用在当前项目上，如果有人成功赞助了我会列一个金钱相关的清单，告诉大家这笔赞助到底用来干什么了，我绝不会私吞，如果说我会私吞的话我也不会去开源这个项目了。好了，祝大家游玩愉快，希望这个世界上少点骗人的人。
本项目已经暂停更新，版本号暂时停留 原因资金暂时无了，下面是具体的记录
<img width="1027" height="1050" alt="image" src="https://github.com/user-attachments/assets/775fa790-849c-4cbe-add0-b269fd6bdc4b" />|

## 中文特此说明：暂时尚未加入新版本适配，未来我会将此项目通过ai主导去适配最新的衣谷三国匹配的版本，因为当时本人最喜欢玩的就是这个加衣谷三国的了


更新的话也是会等到 不是高峰期的时候更新的啊
这是官网的介绍
空闲时段价格为高峰时段价格的一半。北京时间周一至周五（不含中国法定节假日）9:00 - 12:00、14:00 - 18:00 为高峰时段；其余时段，包括周末及中国法定节假日全天均为空闲时段。


## 直接下载即玩（Releases 成品包）

> v1.0.1 更新：新增运行时日志组件（每次启动自动写入 `Modules\zCENaoxiaoqi-crypt\launch_*.log`），并已屏蔽原 HFor1.2 模块启动时的反倒卖弹窗（Q群*****）。
下载地址：https://github.com/mimangxiaoye/yunyu-shangge-offline/releases/tag/v1.0.1

- 推荐整包：`yunyu-shangge-bin-Modules-part1.zip` + `yunyu-shangge-bin-Modules-part2.zip`
  - 说明：GitHub 单个 Release 附件上限 2GB、代码仓库单文件上限 100MB，而完整 bin+Modules 压缩包合计约 2.7GB，所以整包拆成 2 个压缩包放进 Releases；主页仓库只放说明、安装文本与开源脚本源码。
  - 用法：把 part1.zip 和 part2.zip 都解压到游戏根目录（Mount & Blade II Bannerlord）合并覆盖，解压后游戏根目录直接得到 `bin` 和 `Modules` 文件夹；也可以解压到临时目录后把里面的 `bin` 和 `Modules` 复制到游戏根目录。
  - 首次安装请先备份原游戏 `bin\\Win64_Shipping_Client\\TaleWorlds.ObjectSystem.dll` 和 `DmodeTools.dll`（包内已带兼容版）。
- 使用官方启动器或 MOD 启动器启动（**不需要 bat 脚本**，这样可以同时加载其他 MOD）：
  1. 在 Steam 库点「开始游戏」打开官方启动器，或运行游戏目录 `bin\Win64_Shipping_Client\TaleWorlds.MountAndBlade.Launcher.exe`。
  2. 在 Singleplayer → Mods 里勾选前置与以下模块（可按需额外勾选其他 MOD），并保持加载顺序：
     `Bannerlord.Harmony`、`Bannerlord.ButterLib`、`Bannerlord.UIExtenderEx`、`Bannerlord.MBOptionScreen`、`HFor1.2+`、`Native`、`SandBoxCore`、`Sandbox`、`StoryMode`、`CustomBattle`、`BirthAndDeath`、`zCaptivityEvents`、`Hom_SGJianKe`、`Hom_QinLiangYu`、`Hom_DaQiao`、`Hom_Beatrice`、`Hom_Tsarist`、`Cloud-RainRequiem_equipment`、`Cloud-RainRequiem_MYS`、`Cloud-RainRequiem_SHaoEn`、`Cloud-RainRequiem_YYT`、`Hom_DFXFZhaoYun`、`Hom_NightFox`、`Hom_ZJArcher`、`zCEArenaFighterExpansion`、`zCEDefaults`、`zCENaoxiaoqi`、`zCENaoxiaoqiSponsor`
  3. 点击 Play 启动。也可用 Novus Launcher / Bannerlord Mod Launcher 等第三方 MOD 启动器按同样列表勾选。
  - 官方启动器勾选的模块与之前 bat 的 `_MODULES_` 顺序一致，且能额外加载其他 MOD，因此不再需要运行 bat。
- 分模块包（全部解压到游戏根目录合并覆盖同样可玩）：`yunyu-shangge-ready-00-README-bin.zip` ~ `yunyu-shangge-ready-18-Hom_ZJArcher.zip`，共 19 个。
- 工具与文档：`yunyu-shangge-tools-docs.zip`、`yunyu-shangge-extracted-misc-decompiled-patched.zip`。

---
---
---

## 稍等一下，当前正在上传，同时本人熬了一个通宵了，可能等起床再发布源码，稍等稍等


## 再次声明，请绝对绝对不要拿本项目去收费，付费，本项目只是想让原来的作者滚回来更新，而不是让有心之人去收费。
## 如果你是花钱下载到的本项目，本人不会给你一点帮助，只会狠狠嘲笑你：）

## 本项目是干什么的？ 《云雨殇歌》骑马与砍杀2（Bannerlord）MOD
本项目是指在云雨殇歌的作者跑路的情况下依旧可以通过激活程序去游玩此mod，不通过原本作者的网站进行的激活，严格意义上说，不用去额外购买就可以正常游玩，因为作者已经跑路了，现在打开exe激活程序，游戏内是无反应的。所以本人决定开源此项目，并不作为一个闭源使用，因为作者本来就不是我，我只不过是给他了一点小小的违背诺言的惩罚。

## 当前进度：暂时只收集了我所购买的项目，三合一，经典皮，还有抢先体验版。

## 当前已知问题：非常严重，加载过场动画使用的是创意工坊中的，当时在dc服务器（discord）上作者好像发布了一个18+的过场，现在dc服务器已经被解散了。如果有人有的话请联系我，第二个问题，目前只在我的电脑上测试过所以不确保每个人都能用，或许因为我之前激活过也说不定，然后就是还是希望大家把有的资源传上来吧，我会整合一下的（虽然是ai不是我，我对代码一窍不通）
## 还是恳请大家如果有资源一定要联系我，看到这个不更新内心真的很难受的，已经超过一年没更新了。

## 恳请大家如果有新的资源（买的作者的）一定要联系我。
## 恳请大家如果有新的资源（买的作者的）一定要联系我。
## 恳请大家如果有新的资源（买的作者的）一定要联系我。


## 适用范围与责任
## 本项目仅支持在作者跑路的前提下，如果作者返回更新那么本项目会停止更新，但不会删除，就当作者对这个可笑的项目的一个惩罚。
## 永久开源承诺
## 这个项目永远开源，写在这里当承诺，也接受所有权监督：

## 代码永久公开——仓库不会转仓库、不会删除库、不会把已发布的功能接收闭源版本里。
## 永远可以自由使用——任何人可免费下载、安装、阅读源码、修改、二次开发、非商业转发。
## 不设置付费墙、不搞激活码——不存在“开源版”和“完整版”之分，这里只有一段代码。
## 协议只有一条限制：不许售卖（不压缩进付费产品、付费课程、付费频道，不以它为核心提供有偿服务）。除此之外没有其他条件——详见LICENSE。
## 历史上所有版本都留在Releases里，随时可退。
## 如果你看到有人拿这个项目收费，那不是我们授权的。严禁违法违规行为的使用。
## 请一定一定不要用于商业化和付费收费，这样就违背了我的诺言，我希望骑马与砍杀2的社区能够再次伟大，而不是一直不露面不进行开发，更新一点一点挤牙膏的烤肉社。本人非常鼓励开发mod，不排斥对应的收费项目如赞助等合理的。

## 本项目仅作为研究AI伦理与安全的实验项目，将某些违背誓言的人制作的东西作为开源方便二次开发使用，目前作者已经删文件跑路，本人再次声明不承担原本项目的任何参与开发和相关制作，只用于研究本来可以正常用的激活exe，在作者跑路没办法用的情况下的研究。请勿用于付费渠道，请勿用于违法用途。再次声明，严禁用于违法，商业，收费等二次传播，我开源只是看不惯作者跑路的行为。而不是不同意任何作者的收费提前游玩，而是他没有做到相应的承诺，再次声明，本mod和我没有任何关系，请不要随便就来攻击我！
## 这是原作者声明：此MOD永久免费。禁止以营利为目的转售此MOD，禁止在法律禁止的国家或地区分发此类内容，也禁止将此MOD分发给18岁以下的用户。由此产生的一切后果均由下载者和分发者承担。

## 好了，宇宙无敌世界国家安全免责声明结束了，让我们看看这个项目是怎么开发的，开发记录：

# 云雨殇歌 Bannerlord MOD 离线本地化工具链

本仓库是《云雨殇歌》骑马与砍杀2（Bannerlord）MOD 的**离线本地化迁移工具链与排查记录**，用于在原激活服务器/授权服务不可用后，将本地购买/备份的 MOD 包还原为可直接在单机模式下加载的明文模块。

> 说明：本仓库只包含解密/构建/校验/安装脚本与排查文档，**不包含**原 MOD 的模型贴图、CG/NSFW 图片、商业 DLL/EXE 或任何授权文件；这些素材请使用你本地合法备份的原包，按本文流程自行生成。脚本中的路径为作者本机示例路径，运行时请改成你的实际目录。

## 背景与原理

- `云雨殇歌激活.exe` 是本地 ImGui 授权壳，调用 `DmodeTools.dll` 的 `VerifyActivateLicense` 校验激活码、`HandleModsFile` 处理 `-crypt` 模块。程序无 WinHTTP/WinInet/WS2_32 网络导入，唯一 URL 为作者主页；不存在远程资源服务器依赖。
- `-crypt` / `-cryptx` 模块使用固定变换：每字节 XOR `0x80` 后做 Base64；`items.xml` 与 `pack0.tpac` 解码后可能带 8 字节水印（如 `pthejiba`），需要截掉。无需密钥、激活码或运行激活器。
- `fans版前置装备包（必装）` 中 8 个 `Hom_*` 模块的 `Assets\*\*_tex.tpac` 只有 487~522 字节，仅包含 TPAC 头 + GUID + 指向 `AssetSources\...png` 的路径字符串，**没有像素数据**；真正的 DXT 纹理在模块自己的 `RuntimeDataCache\<GUID>.rdc`（`RDC0` 格式）中，按 TPAC 头第 8 字节起的 16 字节 GUID 对应。安装模块时如果丢弃 `RuntimeDataCache`，游戏里模型就会变透明/空气。
- `三合一V2.0`（MYS/SHaoEn/YYT）的 `pack0.tpac` 自身含完整纹理/网格，但其 `RuntimeDataCache` 与 `Show`/着色器缓存也应一并保留。
- 游戏 Loading 过场图来自创意工坊 `zCENaoxiaoqi`（ID 3639949481）的 `AssetPackages\pack0.tpac`，里面是 13 张真实 DXT5 贴图：`UI_loading_1`~`UI_loading_12` 与 `loadingscreen_texture_1`。本地 `V0.1.26` 的 `zCENaoxiaoqi` 没有 `AssetPackages` 目录，所以不会显示 mod 加载图；把该 `pack0.tpac` 复制到 `Modules\zCENaoxiaoqi\AssetPackages\pack0.tpac` 即可覆盖原版 `ui_loading_1~12`。

## 推荐流程

1. 备份原始游戏 `Modules` 与 `bin\Win64_Shipping_Client`。
2. 运行 `scripts/decrypt_fast.py` 解码 `-crypt` 模块（`zCEArenaFighterExpansion` / `zCEDefaults` / `zCENaoxiaoqi` / `zCENaoxiaoqiSponsor`）。
3. 运行 `scripts/build_real_prereqs_3in1.py` 安装 `fans版前置装备包` 并解码 `三合一V2.0` 三个模块（注意不要跳过 `RuntimeDataCache`）。
4. 运行 `scripts/install_runtime_cache.py` 把源包中的 `RuntimeDataCache` 恢复到每个模块。
5. 运行 `scripts/install_runtime_cache.py` 的检查逻辑/`scripts/validate_rdc_mapping.py` 确认 TPAC 与 RDC GUID 一一对应。
6. 将 `经典慕云殇\bin\Win64_Shipping_Client` 中改造版 `TaleWorlds.ObjectSystem.dll` 与配套 `DmodeTools.dll` 复制到游戏 `bin\Win64_Shipping_Client`（原版备份见 `D:\wode\backup\bin_original`），用于兼容 `MBObjectBase.HandleModsFile`。
7. 从创意工坊 `261550/3639949481/AssetPackages/pack0.tpac` 复制到 `Modules\zCENaoxiaoqi\AssetPackages\pack0.tpac`。
8. 启动游戏推荐使用官方启动器（Steam 点「开始游戏」或运行 `bin\Win64_Shipping_Client\TaleWorlds.MountAndBlade.Launcher.exe`），在 Singleplayer → Mods 按上面顺序勾选模块即可，可同时额外勾选其他 MOD（不需要运行 `云雨殇歌激活.exe`）。`scripts/start_local_playtest.bat` 仅作旧版备用脚本保留。

## 脚本清单

| 脚本 | 用途 |
|---|---|
| `scripts/decrypt_fast.py` | `-crypt` 模块 XOR 0x80 + Base64 解码 |
| `scripts/build_real_prereqs_3in1.py` | 安装真实前置包并解码 `-cryptx` 三合一模块 |
| `scripts/install_runtime_cache.py` | 恢复所有模块 `RuntimeDataCache` |
| `scripts/validate_rdc_mapping.py` | 校验 TPAC GUID 与 RDC 文件对应 |
| `scripts/check_event_backgrounds.py` | 校验事件静态/动态背景 CG 引用 |
| `scripts/check_head_meshes.py` | 校验头饰/披风物品 mesh 与 TPAC |
| `scripts/validate_real_mods.py` | 校验 XML/依赖/物品引用 |
| `scripts/start_local_playtest.bat` | 旧版备用启动脚本（推荐直接用官方/MOD 启动器勾选模块，方便加载其他 MOD） |
| 其余 `scripts/*` | 构建、检查、报告与日志落盘辅助脚本 |

## 运行时日志组件（每次启动自动记录，排查崩溃用）

源码与构建脚本见 [`runtime_logger/`](runtime_logger/)：

- 每次游戏启动自动在游戏目录 `Modules\zCENaoxiaoqi-crypt\` 下新建毫秒级时间戳日志 `launch_YYYY-MM-DD_HH-mm-ss-fff.log`（`latest.txt` 指向最近一次）。
- 记录：启动日期/时间（精确到毫秒）、PID、游戏版本、命令行里启用的全部 MOD 及加载顺序、所有模块版本与目录、主菜单/读档/新战役/任务/游戏状态切换、每 10 秒心跳与卡顿、未处理异常与首次机会异常堆栈、RGL 报错/警告、外部看门狗记录的进程退出码与崩溃转储位置；完整 RGL 原始日志归档到 `rgl\` 子目录。
- 组件：`YunyuDiag.dll`（`RuntimeLoggerSubModule`，通过 `zCENaoxiaoqi\SubModule.xml` 自动加载）+ `YunyuCrashMonitor.exe`（外部崩溃/退出监控），位于 `Modules\zCENaoxiaoqi\bin\Win64_Shipping_Client\`。
- 崩溃后把最新的 `launch_*.log` 和 `rgl\` 对应文件拿出来即可定位问题。

## 已记录的问题与结论

- 模型只剩“经典慕云殇”可见：缺少各模块 `RuntimeDataCache\*.rdc`；恢复后全部 8 个 `Hom_*` 与三合一模块正常显示。详见 `docs/CG与加载过场排查报告.txt`。
- 切换「云雨殇歌 / 经典慕云殇」装备爆卡约 100 秒：背包切换触发了 278 条 `Missing shader from sack` 与 472 次 `compile_shader`（`pbr_metallic` 等变体），CPU 即时编译 D3D11 着色器。编译缓存写入 `ProgramData\Mount and Blade II Bannerlord\Shaders\CoreShaders\D3D11`（239 个 `.sacx`，11.62MB）后后续启动复用；不是缺文件或服务器问题。详见 `docs/切装卡顿与头饰CG排查.txt`。
- 头饰空白：只有 `hom_qinliangyu_capes`「慕云殇的隐形披风」与 `hom_daqiao_capes`「雨棠隐形披风」在作者包中本就是无网格的隐形头部占位件；其余头饰/面具/皇冠/羽翼/九尾等资源齐全。
- 游戏 Loading 图：只有创意工坊 `zCENaoxiaoqi` 的 `pack0.tpac` 提供 `UI_loading_1~12`；Onlyfans 备份目录只有 CG 图片。详见 `docs/Loading过场图来源与修复.txt`。
- 事件 CG：mod 全部 3295 张图片、30 段动态 CG（2416 帧）均在 `zCENaoxiaoqi\Images` 等目录本地存在；31 处静态背景名为作者公开包内笔误/缺口（如 `FightingPit1` vs `FightingPit01`）。

##ai声明，本项目成果来源于ai，本人只是参与提示词相关内容，无不良影响，无任何其他付费内容，如果你觉得本项目很好，可以为我赞助一下，请我喝杯咖啡什么的，无任何金额限制，多少都可以，无任何付费游玩相关内容，只是用于鼓励我，只是赞助而不是必须付费，当然你不想赞助也没有问题，本人不会强迫任何人付费什么的,这是我的爱发电

https://afdian.com/a/mimangxiaoye


## 许可

工具脚本与文档采用 MIT License。原 MOD 素材、CG 图片与商业二进制版权归原作者所有，本仓库不包含这些内容。
