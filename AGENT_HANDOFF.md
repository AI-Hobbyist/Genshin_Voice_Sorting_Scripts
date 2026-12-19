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
