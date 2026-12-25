# 原神语音整理

使用 `Voice_Sorting.py` 从本地原神 PCK 直接导出按语言、角色和类型整理的 FLAC 与同名 UTF-8 台本。四语索引统一位于 `Indexs`，无需指定版本或单独执行二次整理。

请运行仓库根目录的 `Voice_Sorting.py` 整理语音。`libs/` 存放脚本依赖，复制脚本时请保留该目录。

语音和整理索引只支持 XLSX。`Indexs` 中的语音表按顺序使用“语音键、角色、语音路径、语音文本”作为表头。语音键为文本，保留前导零。`Data/Sorted.xlsx` 使用“台本文件名、相对目录”两列。请保留表头及列序。

“公子”和“「公子」”统一为“达达利亚”。每语种新增 115 条，合计 1,090 条。对已有导出执行 `classify` 时，这两个旧目录下的配对文件也会移到“达达利亚”，保留已有子目录。冲突时跳过，不覆盖文件。

## 7.3 索引

以 7.2 为基线，保留历史独有的语音键，同键采用 7.3 的角色、路径和台本。四语各新增 5,362 个键。安娜丝塔夏新增 674 条，累计 1,238 条。达妮卡新增 569 条，累计 987 条。详见[逐角色增量统计](https://github.com/AI-Hobbyist/Game_Voice_Index_Creator/blob/main/Index_Creator/Genshin/7.3增量统计.md)。

| 语种 | 合并后条目 | 仅旧版保留 | 缺路径或台本 |
|---|---:|---:|---:|
| CHS | 213,539 | 2,015 | 7 |
| EN | 213,537 | 2,016 | 8 |
| JP | 213,536 | 2,016 | 8 |
| KR | 213,536 | 2,016 | 8 |

请将脚本与同版本的 `Indexs` 一起使用。每个键只保留 `name`（发言人）、`path`（原始音源路径）、`text`（该语种台本）。未收录于当前游戏包的历史键仍可用于匹配旧包，缺路径或台本时跳过。

## 运行

在 Windows 上使用 Python 3.10 或更高版本。仓库 `tools` 目录已提供 vgmstream、FFmpeg 和配套 DLL。

```powershell
python -m pip install -r requirements.txt
python .\Voice_Sorting.py --pck-dir ".\test_pck" --lang CHS EN JP KR --output ".\Data\acceptance" -j 16
```

上述命令使用本地测试包，仓库不分发游戏文件。也可以指定游戏的语音目录，只导出中文。

```powershell
python .\Voice_Sorting.py --pck-dir "D:\Game\miHoYo\Genshin Impact Game\YuanShen_Data\StreamingAssets\AudioAssets\Chinese" --lang CHS -o "D:\Genshin_Voices"
```

| 参数 | 说明 |
|---|---|
| `--pck-dir`、`--audio` | 必填。递归查找单语言目录或游戏资源树中的 PCK。 |
| `--lang` | 可指定 CHS、EN、JP、KR，多选时用空格分隔。省略时按 Chinese、English(US)、Japanese、Korean 等目录名自动识别。平铺且无语言标记的目录必须指定一种语言。 |
| `--output`、`-o` | 必填。不同版本使用独立目录。 |
| `--jobs`、`-j` | 正整数，默认使用 CPU 逻辑核心数。实际并发受系统资源限制。 |

## 已导出文件的整理

首次成功导出到每个语言目录后，脚本将新台本的实际相对目录补入 `Data/Sorted.xlsx`，保留已有修正，并在该语言目录写入 `.sorted-indexed`。续跑不会重复记录。手动将 `？？？` 下的同名音频和 LAB 一起移到正确角色目录后，执行以下命令。`--root` 与导出时的 `--output` 相同，语言目录为 `中文 - Chinese`。

```powershell
python .\Voice_Sorting.py classify --root "D:\Voices" --lang CHS
python .\Voice_Sorting.py index --root "D:\Voices" --lang CHS
```

- `classify` 可单独执行，只对角色目录直属的 LAB 和同名 FLAC 或 WAV 分子目录。保留当前角色、已有子目录和文件内容。音频缺失、同时存在两种音频或目标已存在时静默跳过。结束时汇总已完成的配对数和已跳过的台本数，无需移动的普通台词不计入这两项。
- `index` 可单独执行，递归扫描该语言的 LAB，把文件名和相对目录更新到整理索引，供后续导出复用。未扫描到的旧记录保留，同一文件名出现在多个目录时跳过并报告。
- 两个子命令都只需根目录和一种语言，不读取 PCK，不转码。只改了角色且不需要分子目录时，直接运行 `index`。

## 命名和分类

按索引的 64 位十六进制键匹配外部 WEM。`path` 的最后一段提供原始文件名，扩展名改为 `.flac` 和 `.lab`。同一目录重名时后续文件追加双下划线与索引键。使用 `name` 确定角色，优先应用 `Data/Sorted.xlsx` 的人工修正。生成索引时已处理空和荧的身份，缺少角色信息时使用 `#Unknown`。

普通语音直接放在语言目录下的角色文件夹内。以下子目录在导出时创建。先识别纯符号，再应用已有的众人、多人、怪物与战斗分类，剩余条目按表中规则依次判断。

| 子目录 | 规则 |
|---|---|
| 其它语音 - Others | 清理后没有文字和数字 |
| 众人对话 - Together | 文件名含 together |
| 多人对话 - Conversation | 文件名含 fetter 或台词含角色名加冒号 |
| 带变量语音 - Placeholder | 含 `{NICKNAME}`、性别分支等动态变量 |
| 怪物语音 - Monster | 文件名含 monster 或来自 VO_monster |
| 战斗语音 - Battle | VO_gameplay 下文件名含独立的 battle 或 life 字段 |

去掉颜色、字号、斜体等排版标签，去掉 HTML 的 rt、rp 旁注和原神的 `{RUBY#…}` 注音。保留正文和动态变量，移除变量台词开头的控制符 #，将 `{NON_BREAK_SPACE}` 转为空格。不会改写原始索引。

## 进度与续跑

- 每批最多 256 条，使用多进程解包和转码，FLAC 压缩等级为 12。扫描、核对、解包、转码与整理各有 tqdm 进度条。
- 临时 WEM、WAV 在转码成功后删除。正常退出时清理输出目录中的临时工作目录。
- 重新运行时，已有 FLAC 通过文件头与大小基本检查且台本内容相同的条目会跳过。台本仍为索引原文且只需清理标签时，仅更新台本。不会重新校验整个音频。
- 输出目录的 `sort.log` 追加运行记录、分类统计、台本清理前后内容和错误。`*_missing.json` 列出未匹配或缺少必要字段的索引键。使用部分包测试时，大量索引没有对应音频属正常现象。

# 脚本开发/维护

[@Erythrocyte3803（红血球AE3803）](https://github.com/Erythrocyte3803)

[@Jared-02](https://github.com/Jared-02)

[@KOKOMI12345（花火）](https://github.com/KOKOMI12345)
