# 原神语音整理升级
## 索引路径统一 — COMPLETED
用户确认将四语 JSON 从 Indexs/all 移到 Indexs 并提交。已核对四份文件 Git 对象 ID 一致。main 分支，提交后核对远端。test_pck 样本不提交。
## 整理脚本 — IN_PROGRESS
统一入口 Voice_Sorting.py，参数与星铁保持一致，使用 CHS EN JP KR。验证四语真实 PCK 后移除旧 Sorting.py 和七个编号脚本。验证日志写入 build.log。

## 新版整理脚本 — COMPLETED
main，索引迁移 f96cd98 已核对远端。新增 Voice_Sorting.py 和 requirements.txt，更新 README.md。PASS Ruff、832700 条分类检查、10476 对实包输出核对与续跑、12 条 PCM 对照及本机中文七类实际导出。31 条索引缺路径或正文，遇到时跳过。脚本运行日志在 build.log，核对日志在同级 Game_Voice_Index_Creator/Index_Creator/ZenlessZeroZone/build.log。提交推送后按用户要求移除旧入口和编号脚本。test_pck/ 和 build.log 不提交。

## 旧脚本移除 — COMPLETED
新版 fae3164 已推送验证。按用户要求删除 Sorting.py 及 1 至 7 号旧脚本（含旧 WAV 统计脚本），保留模板。PASS 根目录仅 Voice_Sorting.py，语法检查通过。main 提交后核对远端。仅保留未跟踪的 test_pck/ 与 build.log。MANUAL/PENDING 用户使用 --pck-dir .\test_pck --lang CHS --output .\Data\acceptance_CHS -j 16 验收，预期 2619 对。

## 原神 7.3 索引与整理 — COMPLETED
main，以 29d5ba5 的 Indexs 整合 7.3。提交 Voice_Sorting.py、README.md、Indexs 四语 JSON 和本记录，按流程推送并比对 origin/main。原有未跟踪 build.log 和 test_pck/ 排除，未提交游戏资源。生成器 b681c89 和合并权限修正 cc3fb03 已核对远端。
PASS 本机四语言键并集与 SHA256，新增路径一致且各新增 5362。合并后 CHS 213539、EN 213537、JP 与 KR 各 213536。安娜丝塔夏 +674 共 1238，达妮卡 +569 共 987。仅使用 name、path、text，沿用排序和人工修正。Ruff、854148 条分类与跳过检查通过，历史条目中 832615 条目录不变，54 条随新发言名或台本修正改变，31 条原缺路径或正文仍跳过。
PASS 四语 1015.pck 各匹配 2619 条。7.3.0 中文 180 个包匹配 5361 个新增键，1048.pck 真实导出 772 对 FLAC/LAB，逐条验收并抽核 5 条 PCM 一致。日志和 CSV 在同级 Game_Voice_Index_Creator/Index_Creator/Genshin 下的 build.log、refs/73/build.log、refs/73/export/sort.log、refs/73/7.3-*.csv。
已知限制为 333d3460f2509026 未命中当前中文包，部分实包动作音等缺可靠台本。MANUAL/PENDING 未作人工听审或在完整 7.3 外语包逐条转码。无剩余实现步骤，更新时按生成器 README 保留旧版索引再合并。

## 手动整理和索引迁移 — IN_PROGRESS
用户确认三套整理脚本采用相同的子命令。首次 PCK 导出并分类成功后记录实际目录。手动整理 ？？？ 后可用 index 更新本次扫描到的角色和分类，保留历史记录。classify 单独处理已导出文件。两个子命令只需根目录与语言。
独立功能验证后再将语音索引和整理索引换为带中文表头的 XLSX，验证回读后移除对应 JSON。游戏源数据和诊断报告不改。

### 独立整理命令 — COMPLETED
main，Voice_Sorting.py、sorted_index.py、README.md 和本记录。首次导出按语言补录新文件，手动 index 更新已有记录，classify 只在当前角色目录中移动成对文件。按阶段提交并推送至 origin/main，核验远端后继续 XLSX 迁移。
PASS 中文实包测试副本导出 2619 对，保留 173102 条旧目录记录。实测首次写入、手动改目录、原包复用、同名冲突、语言隔离、FLAC/WAV 和缺少配对，Ruff 通过。测试目录未写入正式索引。日志见 Game_Voice_Index_Creator/Index_Creator/StarRail/3.1/refs/index-fields/commands/Genshin 下的 build.log 与 sort.log。原有未跟踪项不提交。

### 原神角色归并决策
用户指定“公子”与“达达利亚”归并为“达达利亚”。四语索引、后续生成、增量更新和整理目录采用统一名称，保留语音键、源路径、台词内容及原有子目录。

### 原神 7.3 中文表头 XLSX 和达达利亚合并 — COMPLETED

main，独立子命令 56d63e9 及生成器 e477c59 已推送并核验。本阶段包括 Voice_Sorting.py、sorted_index.py、index_xlsx.py、requirements.txt、README.md、四语 Indexs 和 Data/Sorted.xlsx。清除对应的 JSON，保留游戏源配置、诊断结果和旧版本备份。旧目录中的“公子”和“「公子」”通过 classify 合并到“达达利亚”，保留已有子目录，目标冲突或缺少唯一配对时不移动。

PASS Windows 原生四语共 854148 条语音与 173102 条目录记录，所有键、顺序、路径和台词一致，每语种 866 个别名及 32 个历史目录归并。语音索引中达达利亚每语种新增 115 条，累计 1090 条。复用旧目录修正后每语种有 1092 条归入该目录。对照全部四语导出路径，每语种仅 313 条旧目录更名，没有其他意外变化。31 条旧记录缺路径或台本，仍保留并跳过。五个文件从 201912395 字节降到 74854765 字节，缩小 62.93%。

PASS 中文实包导出 2619 对，测试副本验证首次记录、按规则分类、手动更新与复用、WAV、目录冲突、保留未扫描记录、语言隔离、别名目录合并。正式整理表未混入测试记录。新索引在本机 7.3 中文 180 包中命中 5361 个新增键，安娜丝塔夏 1238、达妮卡 987 全部命中。抽取两人和两个旧角色名各 1 条，4 条均通过 PCM 与台本比对。Ruff、工作簿格式及公式校验通过。

已知未命中项为沃雅妮莎 333d3460f2509026，保留配置。MANUAL/PENDING 未做完整外语包转码或人工听审。日志位于生成仓库 Index_Creator/StarRail/3.1/refs/index-fields/xlsx/Genshin 下的 build.log、sort.log、migration.log、style.log、verified.json、routes.log 和 live-73.log。提交后推送本阶段并核验 origin/main。原有 test_pck/ 与 build.log 保持未跟踪。

### 辅助模块移入 libs — IN_PROGRESS

用户要求将依赖与可直接执行的脚本分开。移动 index_xlsx.py 和 sorted_index.py，保留现有入口及命令行参数。整理记录仍使用仓库根目录下的 Data/Sorted.xlsx。

### 依赖目录调整 — COMPLETED

main，Voice_Sorting.py、README.md、交接记录及 libs 包。原入口和命令行参数保留，两个辅助模块移入 libs。Data/Sorted.xlsx、Indexs 和 tools 仍在仓库根目录。无正式索引改动。
PASS Windows 从仓库外执行，确认加载本地模块、读取完整中文索引，在隔离副本用真实 PCK 导出两对 FLAC 和 LAB，并验证首次记录、独立 classify、手动 index、保留旧目录记录和写入位置。实测旧别名归并至达达利亚。Ruff 和 git diff --check 通过。日志在生成仓库 Index_Creator/StarRail/3.1/refs/index-fields/libs/Genshin。本提交推送并核验 origin/main，无其他实施步骤。原有未跟踪项保持不变。

### classify 静默跳过 — COMPLETED

按用户要求，classify 跳过时不再逐条显示路径，结束时汇总已完成的音频和台本对数、已跳过的台本数。保留分类规则和进度条，index 及导出不变。
main，libs/sorted_index.py、README.md 及本记录随本次提交推送，随后核对 origin/main。未改正式索引或音频。原有未跟踪项保留。
PASS Windows 原生 CLI 隔离对照、Ruff 和 git diff --check。缺音频、双音频、目标重名均无逐条输出，进度保留，文件内容和目录正确。空目录、无需移动和仅跳过也已核验。达达利亚别名目录合并仍生效。日志见生成仓库 Index_Creator/Genshin/refs/classify-20261225/Genshin/build.log。无剩余开发步骤。

### Sorted.xlsx 只读保护 — COMPLETED

main 分支，README.md、libs/sorted_index.py、libs/index_xlsx.py 和本记录随本次提交推送。已有表禁止自动和手动写入，缺表才创建，建表目录需支持硬链接。PASS Windows 隔离 CLI 建表、手动及跨语言自动保护、重复发布拒绝、内容及修改时间核对、Ruff。日志在生成仓库 Index_Creator/Genshin/build.log。保留原有本地改动和未跟踪项，未操作正式数据。无剩余开发步骤。

### 手动补录问号角色 — COMPLETED

main 分支，README.md、libs/sorted_index.py、libs/index_xlsx.py 和本记录随本次提交推送。index 只用明确目录替换纯问号角色，自动记录保持只读。PASS Windows 隔离 CLI 补录两项、已知角色保护、冲突跳过、不追加、自动保护、Ruff 和 diff 检查。日志见生成仓库 Index_Creator/Genshin/build.log。保留原有工作区改动，正式数据未变，无剩余开发步骤。

### 分语言整理索引 — COMPLETED

main 分支，Voice_Sorting.py、libs/sorted_index.py、README.md、Data/Sorted/ 四语表及本记录随本次提交推送。原共享表每份 173102 条，四份与旧表逐字节一致。手动 index 按语言新增和替换，自动首次只补缺项，续跑尊重标记。PASS Windows 隔离 CLI、跨语言保护、首次记录函数、冲突及缺项保留、Ruff、diff 检查。日志见生成仓库 Index_Creator/Genshin/build.log。未重跑完整 PCK 转码。保留原有工作区改动，无剩余开发步骤。
