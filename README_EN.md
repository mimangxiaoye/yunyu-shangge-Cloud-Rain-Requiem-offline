[中文](README.md) | **English**

## Unless something unexpected happens, v1.0.1 should be the final release. This version adds the logging that wasn't there before and removes that baffling popup. I've run out of money on DeepSeek (the Chinese slang "没米了" literally means "out of rice" — broke), so the project is paused for now. If you'd like to support me, here's my Afdian page: https://afdian.com/a/mimangxiaoye — of course it's not mandatory at all, you don't have to sponsor me; every cent of any sponsorship will go straight into this project, and if someone does sponsor me I'll publish an itemized money list telling everyone exactly what the money was spent on. I would never pocket it — if I were the type to pocket money, I wouldn't have open-sourced this project in the first place. Alright, enjoy the game, and I hope there are fewer scammers in this world.

This project is currently paused for updates; the version number is temporarily frozen. The reason: funds have temporarily run out. Below is the detailed record:
<img width="1027" height="1050" alt="image" src="https://github.com/user-attachments/assets/775fa790-849c-4cbe-add0-b269fd6bdc4b" />

Updates will also only be pushed during off-peak hours.
Here is the official pricing description (for DeepSeek API pricing, which this project's development relies on):
Off-peak pricing is half of peak pricing. Beijing time, Monday to Friday (excluding Chinese statutory holidays), 9:00–12:00 and 14:00–18:00 are peak hours; all other times, including the entire weekend and Chinese statutory holidays, are off-peak hours.

## Direct Download & Play (finished packages on Releases)
Download: https://github.com/mimangxiaoye/yunyu-shangge-offline/releases/tag/v1.0.1

> v1.0.1 update: adds the runtime logger component (every launch automatically writes `Modules\zCENaoxiaoqi-crypt\launch_*.log`) and blocks the anti-resale popup (Q group 690071589) shown at startup by the original HFor1.2 module.

- Recommended full package: `yunyu-shangge-bin-Modules-part1.zip` + `yunyu-shangge-bin-Modules-part2.zip`
  - Note: GitHub caps a single Release asset at 2GB and a single repository file at 100MB, while the full bin+Modules archives total about 2.7GB, so the full package is split into two archives in Releases; the main repository only holds instructions, installation text and open-source scripts.
  - How to use: extract both part1.zip and part2.zip into the game root folder (Mount & Blade II Bannerlord) and merge/overwrite. The game root will then directly contain the `bin` and `Modules` folders; alternatively extract into a temp folder first, then copy its `bin` and `Modules` folders into the game root.
  - Before installing for the first time, back up the game's original `bin\Win64_Shipping_Client\TaleWorlds.ObjectSystem.dll` and `DmodeTools.dll` (the package already includes compatible copies).
- Start the game with the official launcher or a mod launcher (**no .bat script needed** — this way you can load other mods as well):
  1. Click "Play" in the Steam library to open the official launcher, or run `bin\Win64_Shipping_Client\TaleWorlds.MountAndBlade.Launcher.exe` from the game folder.
  2. In Singleplayer → Mods, tick the prerequisites and the following modules (you may tick additional mods as needed), keeping this load order:
     `Bannerlord.Harmony`, `Bannerlord.ButterLib`, `Bannerlord.UIExtenderEx`, `Bannerlord.MBOptionScreen`, `HFor1.2+`, `Native`, `SandBoxCore`, `Sandbox`, `StoryMode`, `CustomBattle`, `BirthAndDeath`, `zCaptivityEvents`, `Hom_SGJianKe`, `Hom_QinLiangYu`, `Hom_DaQiao`, `Hom_Beatrice`, `Hom_Tsarist`, `Cloud-RainRequiem_equipment`, `Cloud-RainRequiem_MYS`, `Cloud-RainRequiem_SHaoEn`, `Cloud-RainRequiem_YYT`, `Hom_DFXFZhaoYun`, `Hom_NightFox`, `Hom_ZJArcher`, `zCEArenaFighterExpansion`, `zCEDefaults`, `zCENaoxiaoqi`, `zCENaoxiaoqiSponsor`
  3. Click Play. You can also use a third-party mod launcher such as Novus Launcher / Bannerlord Mod Launcher and tick the same list.
  - The module order matches the old bat's `_MODULES_` order, and it lets you load extra mods, so the bat is no longer needed.
- Per-module packages (extract them all into the game root and merge/overwrite, works the same way): `yunyu-shangge-ready-00-README-bin.zip` ~ `yunyu-shangge-ready-18-Hom_ZJArcher.zip`, 19 files in total.
- Tools and docs: `yunyu-shangge-tools-docs.zip`, `yunyu-shangge-extracted-misc-decompiled-patched.zip`.

---
---
---

## Hold on — files are still uploading, and I've been up all night. The source code may be published after I wake up; please wait a bit.

## Once again: absolutely do NOT charge money for this project or sell it. The point of this project is to make the original author come back and update, not to let opportunists make money off it.
## If you paid money to get this project, I won't give you any help at all — I'll just laugh at you :)

## What is this project? 《云雨殇歌》 (Cloud-Rain Requiem), a Mount & Blade II: Bannerlord MOD
This project is about being able to play this mod via the activation tool even after the Yunyu Shangge author ran off, without the activation through the original author's website. Strictly speaking, you don't need to pay extra to play normally, because the author has already run off — opening the activation exe now does nothing in-game. So I decided to open-source this project instead of keeping it closed. The original author isn't me to begin with; I merely gave them a little punishment for breaking their promise.

## Current progress: for now I've only collected what I purchased — the 3-in-1 pack, the classic skin (经典慕云殇 / Classic Mu Yunshang), and the early-access edition.

## Known issues at the moment: quite serious. The loading cutscene uses the one from the Steam Workshop; back then the author seemed to have posted an 18+ cutscene on their Discord server, and that Discord server has since been disbanded. If anyone has it, please contact me. Second issue: I've only tested this on my own computer, so I can't guarantee it works for everyone — maybe it works only because I activated it before. Also I hope everyone can upload the resources they have; I'll integrate them (the AI did that, not me — I don't know the first thing about code).
## Again, please contact me if you have resources. Seeing it not get updated really hurts; it's been over a year without an update.

## Please contact me if you have any new resources (ones bought from the author).
## Please contact me if you have any new resources (ones bought from the author).
## Please contact me if you have any new resources (ones bought from the author).


## Scope of Application and Liability
## This project only applies under the premise that the author has run off. If the author returns to update, this project will stop updating, but it will not be deleted — consider it a punishment for this ridiculous project.
## Permanent Open-Source Pledge
## This project will remain open source forever. This is written here as a promise, and it welcomes supervision by everyone:

## Code is permanently public — the repository will never be moved, deleted, or have released features pulled back into a closed-source version.
## Always free to use — anyone may freely download, install, read the source, modify, further develop, and redistribute non-commercially.
## No paywalls, no activation codes — there is no "open-source edition" vs "full edition"; there is only this code here.
## The license has only one restriction: no selling (don't bundle it into paid products, paid courses, paid channels, or offer it as the core of a paid service). Other than that, no other conditions — see LICENSE for details.
## All historical versions remain in Releases, so you can roll back anytime.
## If you see someone charging money for this project, that is not authorized by us. Illegal or rule-violating use is strictly prohibited.
## Please, really, don't use this commercially or charge money for it — that would break my promise. I hope the Mount & Blade II community can be great again, instead of TaleWorlds slowly drip-feeding updates like squeezing toothpaste while staying silent and not developing anything. I strongly encourage mod development and have no problem with reasonable monetization such as sponsorship.

## This project is only an experimental project for studying AI ethics and safety, open-sourcing something made by someone who broke their vows so it's easier to learn from and build upon. The original author has already deleted the files and run off. Once again I declare that I took no part in developing or producing the original project; this is only for studying an activation exe that used to work normally and what can be done when the author has run off and it can no longer be used. Do not use it through paid channels, do not use it for illegal purposes. Once again: illegal, commercial, paid redistribution is strictly forbidden. I open-sourced it just because I couldn't stand the author running off — not because I object to any author charging for early access; rather, they didn't keep their corresponding promise. Once again, this mod has nothing to do with me; please don't attack me out of nowhere!
## This is the original author's statement: This MOD is permanently free. Reselling this MOD for profit is prohibited. Distributing this kind of content in countries or regions where it is illegal is prohibited, and distributing this MOD to users under 18 is also prohibited. All consequences arising from this shall be borne by the downloaders and distributors.

## Alright, that's the end of the invincible-universe-world-national-security disclaimer. Now let's look at how this project was developed — development log:

# 云雨殇歌 Bannerlord MOD Offline Localization Toolchain

This repository is the **offline localization migration toolchain and troubleshooting record** for the《云雨殇歌》(Cloud-Rain Requiem) Mount & Blade II: Bannerlord MOD. It is used to restore locally purchased/backed-up MOD packages into plaintext modules that can be loaded directly in single-player mode after the original activation/authorization service became unavailable.

> Note: This repository only contains decryption/build/validation/install scripts and troubleshooting documents; it does **not** include the original MOD's models, textures, CG/NSFW images, commercial DLLs/EXEs or any authorization files. For those assets, use your own legally backed-up original packages and follow the flow in this document to generate them yourself. Paths in the scripts are the author's local example paths; change them to your actual directories when running.

## Background and Principles

- `云雨殇歌激活.exe` is a local ImGui authorization shell that calls `VerifyActivateLicense` and `HandleModsFile` in `DmodeTools.dll` to validate activation codes and handle `-crypt` modules. The program has no WinHTTP/WinInet/WS2_32 network imports; its only URL is the author's homepage, and there is no remote resource server dependency.
- `-crypt` / `-cryptx` modules use a fixed transform: XOR every byte with `0x80`, then Base64. After decoding, `items.xml` and `pack0.tpac` may carry an 8-byte watermark (e.g. `pthejiba`) that needs to be stripped. No key, activation code, or running the activator is required.
- In the `fans版前置装备包（必装）` (fans prerequisite equipment pack, required), the 8 `Hom_*` modules' `Assets\*\*_tex.tpac` files are only 487–522 bytes, containing just a TPAC header + GUID + a path string pointing to `AssetSources\...png`, with **no pixel data**. The real DXT textures live in each module's own `RuntimeDataCache\<GUID>.rdc` (`RDC0` format), matched via the 16-byte GUID starting at byte 8 of the TPAC header. If `RuntimeDataCache` is dropped when installing the modules, models become transparent/invisible in game.
- The `三合一V2.0` (3-in-1 V2.0) `pack0.tpac` (MYS/SHaoEn/YYT) contains complete textures/meshes itself, but its `RuntimeDataCache` and `Show`/shader caches should also be kept.
- The game's loading screen images come from the Steam Workshop `zCENaoxiaoqi` (ID 3639949481) `AssetPackages\pack0.tpac`, which contains 13 real DXT5 textures: `UI_loading_1`~`UI_loading_12` and `loadingscreen_texture_1`. The local `V0.1.26` `zCENaoxiaoqi` has no `AssetPackages` directory, so the mod loading images don't show; copy that `pack0.tpac` to `Modules\zCENaoxiaoqi\AssetPackages\pack0.tpac` to override the vanilla `ui_loading_1~12`.

## Recommended Flow

1. Back up the original game's `Modules` and `bin\Win64_Shipping_Client`.
2. Run `scripts/decrypt_fast.py` to decode the `-crypt` modules (`zCEArenaFighterExpansion` / `zCEDefaults` / `zCENaoxiaoqi` / `zCENaoxiaoqiSponsor`).
3. Run `scripts/build_real_prereqs_3in1.py` to install `fans版前置装备包` and decode the three `三合一V2.0` modules (be careful not to skip `RuntimeDataCache`).
4. Run `scripts/install_runtime_cache.py` to restore `RuntimeDataCache` from the source packs to each module.
5. Run the check logic in `scripts/install_runtime_cache.py` / `scripts/validate_rdc_mapping.py` to confirm the TPAC and RDC GUIDs correspond one-to-one.
6. Copy the modified `TaleWorlds.ObjectSystem.dll` and matching `DmodeTools.dll` from `经典慕云殇\bin\Win64_Shipping_Client` to the game's `bin\Win64_Shipping_Client` (original backup at `D:\wode\backup\bin_original`), required for `MBObjectBase.HandleModsFile` compatibility.
7. Copy `261550/3639949481/AssetPackages/pack0.tpac` from the Workshop to `Modules\zCENaoxiaoqi\AssetPackages\pack0.tpac`.
8. To start the game, use the official launcher (click "Play" in Steam, or run `bin\Win64_Shipping_Client\TaleWorlds.MountAndBlade.Launcher.exe`), tick the modules in the order above in Singleplayer → Mods — you can tick other MODs at the same time (no need to run `云雨殇歌激活.exe`). `scripts/start_local_playtest.bat` is kept only as a legacy backup script.

## Script List

| Script | Purpose |
|---|---|
| `scripts/decrypt_fast.py` | `-crypt` module XOR 0x80 + Base64 decoding |
| `scripts/build_real_prereqs_3in1.py` | Install the real prerequisite pack and decode `-cryptx` 3-in-1 modules |
| `scripts/install_runtime_cache.py` | Restore `RuntimeDataCache` for all modules |
| `scripts/validate_rdc_mapping.py` | Validate TPAC GUID ↔ RDC file mapping |
| `scripts/check_event_backgrounds.py` | Validate event static/dynamic background CG references |
| `scripts/check_head_meshes.py` | Validate headwear/cape item meshes and TPAC |
| `scripts/validate_real_mods.py` | Validate XML/dependencies/item references |
| `scripts/start_local_playtest.bat` | Legacy backup launch script (recommended: just tick the modules in the official/mod launcher, which makes loading other mods easier) |
| other `scripts/*` | Helper scripts for building, checking, reports and log writing |

## Runtime Logger Component (auto-records every launch, for crash troubleshooting)

Source and build scripts are in [`runtime_logger/`](runtime_logger/):

- Every game launch automatically creates a millisecond-timestamped log in `Modules\zCENaoxiaoqi-crypt\`: `launch_YYYY-MM-DD_HH-mm-ss-fff.log` (`latest.txt` points to the latest one).
- Records: launch date/time (accurate to the millisecond), PID, game version, all enabled MODs and their load order from the command line, all module versions and folders, main menu / load / new campaign / mission / game state changes, 10-second heartbeats and stalls, unhandled exception and first-chance exception stacks, RGL errors/warnings, the process exit code and crash dump location written by the external watchdog; the complete raw RGL logs are archived into the `rgl\` subfolder.
- Components: `YunyuDiag.dll` (`RuntimeLoggerSubModule`, auto-loaded via `zCENaoxiaoqi\SubModule.xml`) + `YunyuCrashMonitor.exe` (external crash/exit monitor), located in `Modules\zCENaoxiaoqi\bin\Win64_Shipping_Client\`.
- After a crash, take the latest `launch_*.log` and the matching files in `rgl\` to pinpoint the problem.

## Known Issues and Conclusions

- Only "经典慕云殇" model visible: missing each module's `RuntimeDataCache\*.rdc`; after restoring them, all 8 `Hom_*` and 3-in-1 modules display correctly. See `docs/CG与加载过场排查报告.txt`.
- Switching between "云雨殇歌 / 经典慕云殇" equipment causes a ~100-second lag spike: switching in the inventory triggers 278 `Missing shader from sack` and 472 `compile_shader` calls (`pbr_metallic` etc. variants) — the CPU compiles D3D11 shaders on the fly. The compile cache is written to `ProgramData\Mount and Blade II Bannerlord\Shaders\CoreShaders\D3D11` (239 `.sacx` files, 11.62MB) and reused on later launches; it is not a missing-file or server issue. See `docs/切装卡顿与头饰CG排查.txt`.
- Blank headwear: only `hom_qinliangyu_capes` ("Mu Yunshang's invisible cape") and `hom_daqiao_capes` ("Yutang's invisible cape") are mesh-less invisible head placeholders in the author's pack; all other headwear/masks/crowns/wings/nine-tails etc. are complete.
- Game loading images: only the Workshop `zCENaoxiaoqi` `pack0.tpac` provides `UI_loading_1~12`; the Onlyfans backup folder only contains CG images. See `docs/Loading过场图来源与修复.txt`.
- Event CG: all 3295 images and 30 animated CGs (2416 frames) exist locally in `zCENaoxiaoqi\Images` etc.; the 31 static background names are typos/gaps in the author's public pack (e.g. `FightingPit1` vs `FightingPit01`).

## AI Statement: The results of this project come from AI. I only took part in the prompt-related content; there is no negative impact and no other paid content. If you think this project is good, you can sponsor me — buy me a coffee or something; there is no amount limit, any amount goes; there is no paid-play content of any kind; it's just to encourage me. It's only a sponsorship, not a mandatory payment — of course, you're totally free not to sponsor, I won't force anyone to pay. This is my Afdian:

https://afdian.com/a/mimangxiaoye


## License

Tool scripts and documentation are MIT Licensed. The original MOD assets, CG images and commercial binaries are copyrighted by their original authors; this repository does not include them.
