# TTS 易错读音规则库（`tts_rules/pronunciation.md`）

> 适用范围：`E:\Repository\video-code` 下所有视频制作任务（MiniMax `speech-2.8-hd` / `male-qn-jingying` 中文配音）。
> **使用要求**：
> 1. 每次编写旁白脚本与 `minimax_client.py` 前，必须先检索本文件，提前配置对应的 `TTS_REPLACEMENTS` 或 `TONES_ALL`（`--pronunciation`）规则。
> 2. **口播与字幕分离**：用于校准读音的中文数字/音译替换（如 `114GB` → `一百一十四 G B`、`Qwen4-35B-A3B` → `千问四 三十五 B A 三 B`）**只能作用在送给 TTS 的文本上**，视频烧录的 ASS/SRT 字幕必须保持原始阿拉伯数字与规范英文名。
> 3. **闭环维护**：若视频交付后又被指出新的读音错误，修复成片后必须同步将新条目追加到本文件对应分类中。

---

## 一、全局读音原则（高优先级）

1. **存储单位统一英文读音，禁用二进制前缀**：
   - 统一使用 `GB`、`MB`、`KB`、`TB`，**旁白、字幕、画面、封面一律不出现 `GiB` / `MiB`**。
   - 必须通过 `pronunciation_dict` 或 TTS 预处理读作英文字母 **`G B` / `M B` / `K B` / `T B`**，避免引擎读成“吉字节 / 兆字节 / xx字节”。
2. **模型型号与参数量数字统一用中文读音**：
   - `Qwen` 统一读作 **“千问”**。
   - 模型型号中的数字统一按中文读，不读英文数字（如 `A3B` → `A三B`、`Qwen4-35B-A3B` → `千问四 三十五B A三B`、`3.8` → `三点八`）。
3. **版本号两位数不可拆成单个一位数**：
   - 如 `4.46.3` 应读作 **“四点四十六点三”**，而不是逐位读成“四点四六点三”；`0.29.18` 读作“零点二十九点十八”。
4. **切勿对引擎原生会读的常见英文词强行音节拆分**：
   - 反面教训：`Ubuntu/U bun tu`、`Linux/Li nux`、`Ada Lovelace/Ada Love lace` 会导致严重误读（如“优笨图”“李纳克斯”）。`Ubuntu`、`Linux`、`NVIDIA` 等直接交由引擎原生朗读，或用经过验证的自然读法。
5. **代码工具/版本号简化原则**：
   - `llama.cpp` 不读中间点号 → `llama C P P`；其后冗长构建分支号（如 `b12833`、`prism-b12232`）口播中无需念出。
6. **禁止宽泛单字规则误伤常用词组**：
   - 严禁写入孤立单字 `得/(dei3)`，否则会把 `装得下`、`经得起`、`值得` 等词错误覆盖；必须按完整词组标注。

---

## 二、中文多音字与易错词表

| 词条 | 正确读音 / `pronunciation` 写法 | 说明 / 历史踩坑来源 |
|---|---|---|
| 值得 | `值得/(zhi2)(de2)` | 曾被误读，必须整词标 `zhide`（`ac665e68`） |
| 装得下 | `装得下/(zhuang1)(de5)(xia4)` | “得”读轻声 `de`，不可被 `dei3` 覆盖（`ac665e68`） |
| 经得起 | `经得起/(jing1)(de5)(qi3)` | “得”读轻声 `de` |
| 得先 / 得把 / 得拿 / 都得 / 得自己 | `得先/(dei3)(xian1)`、`都得/(dou1)(dei3)` 等 | 仅按词组标注 `dei3`，禁标单字 |
| 栅格 | `栅格/(shan1)(ge2)` | 读 `shan格`，勿读 `zha格`（`db492edf`） |
| 去重 / 重新 / 重跑 / 重测 / 重放 / 重排 / 重做 / 重连 / 重用 / 重绘 / 重验 | `去重/(qu4)(chong2)`、`重新/(chong2)(xin1)` 等 | `chong2` 组 |
| 重度 / 重型 / 重要 / 笨重 | `重度/(zhong4)(du4)`、`重型/(zhong4)(xing2)` | `zhong4` 组 |
| 调优 / 调试 / 调整 / 调过 | `调优/(tiao2)(you1)`、`调试/(tiao2)(shi4)` | `tiao2` 组；注意 `调优` 必须整词连读（`ac665e68`） |
| 调度 / 调用 | `调度/(diao4)(du4)`、`调用/(diao4)(yong4)` | `diao4` 组 |
| 省掉 / 省去 | `省掉/(sheng3)(diao4)`、`省去/(sheng3)(qu4)` | 整词连读，勿拆字（`ac665e68`） |
| 通用 | 保持原词整词朗读，不加会拆词的标点或规则 | 整词连读（`ac665e68`） |
| 还是 / 还有 / 还没 / 还能 / 还在 / 还把 / 还剩 / 还要 / 还支持 / 还带来 / 还提供 / 还专门 / 还补上 / 还附带 / 还顺带 / 还比较 / 还不能 | `还是/(hai2)(shi4)` 等 | 避免误读 `huan2` |
| 只能 / 只是 / 只有 / 只取 / 只把 / 只做 / 只用 / 只留 / 只剩 / 只占 / 只发 / 只拿 / 只提 / 只放 / 只放出 / 只暴露 / 只激活 / 只读 / 只负责 / 只跑 / 只盯 / 只写 / 只喂 / 只专心 / 只开放 | `只能/(zhi3)(neng2)` 等 | 避免误读 `zhi1` |
| 差距 / 差异 / 差不 / 差不多 / 差哪个 | `差距/(cha1)(ju4)`、`差不多/(cha4)(bu4)(duo1)` | 区分 `cha1` / `cha4` |
| 卡片 / 卡死 / 卡住 / 单卡 / 多卡 | `卡片/(ka3)(pian4)`、`单卡/(dan1)(ka3)` | 避免误读 `qia3` |
| 命令行 / 一行 / 跨行 / 行检测 / 行里 / 银行 | `命令行/(ming4)(ling4)(hang2)`、`银行/(yin2)(hang2)` | 避免误读 `xing2` |
| 执行 | `执行/(zhi2)(xing2)` | 避免误读 `hang2` |
| 数量 / 数据 / 星数 / 数里 | `数量/(shu4)(liang4)`、`星数/(xing1)(shu4)` | 避免误读 `shu3` |
| 加载 / 侧载 | `加载/(jia1)(zai4)`、`侧载/(ce4)(zai3)` | 区分 `zai4` / `zai3` |
| 校验 | `校验/(jiao4)(yan4)` | 避免误读 `xiao4` |
| 压测 / 压轴 | `压测/(ya1)(ce4)`、`压轴/(ya1)(zhou4)` | 避免误读 `ya4` |
| 复测 / 抽检 / 倒退 / 倒手 | `复测/(fu4)(ce4)`、`倒退/(dao4)(tui4)`、`倒手/(dao3)(shou3)` | 区分 `dao4` / `dao3` |
| 占比 / 占了 / 占三成 | `占比/(zhan4)(bi3)` | 避免误读 `zhan1` |
| 量化 / 分层 / 分片 / 切分 / 几分 / 九分之一 | `量化/(liang4)(hua4)`、`分片/(fen1)(pian4)` | 避免误读 `liang2` / `fen4` |
| 一笔带过 / 长程 / 长成 / 长在 / 长在一起 | `一笔带过/(yi4)(bi3)(dai4)(guo4)`、`长程/(chang2)(cheng2)`、`长成/(zhang3)(cheng2)` | 区分 `chang2` / `zhang3` |
| 强混响 / 码本 / 吃力 / 铺出 / 铺展 / 薄入口 / 藏着 / 落下 / 落到 / 打平 / 准确率 / 超分 / 供应链 / 种子 / 朝上 / 回答 / 答对 / 答不了 | `强混响/(qiang2)(hun4)(xiang3)`、`薄入口/(bo2)(ru4)(kou3)`、`准确率/(zhun3)(que4)(lv4)` | 高频技术词保底 |

---

## 三、硬件、系统、存储单位与数值读音表

| 原文 | 推荐规则 / 口播校准 | 注意事项 |
|---|---|---|
| `GB` / `MB` / `KB` / `TB` | `GB/G B`、`MB/M B`、`KB/K B`、`TB/T B` | 统一英文读音，禁用 `GiB`/`MiB`（`5a358dea`、`db492edf`） |
| `L4` / `T4` / `H100` / `H200` | `L4/L (si4)`、`T4/T (si4)`、`H100 → H一百`、`H200 → H两百` | 显卡型号数字按中文读（`5a358dea`） |
| `RTX` / `4060` / `4070` / `5090` / `Ti` | `RTX/R T X`、`4060/(si4)(ling2)(liu4)(ling2)`、`4070/(si4)(ling2)(qi1)(ling2)`、`5090/(wu3)(ling2)(jiu3)(ling2)`、`Ti/T I` | 避免读成“四千零六十 提”（`5a358dea`） |
| `CUDA` | 避免使用会误读的 `CUDA/Cuda`，优先交由引擎按英文自然拼读或在 TTS 输入层用经验证读音校准；版本号读中文（如 `CUDA 13 → CUDA 十三`） | 曾因 `CUDA/Cuda` 出现误读（`db492edf`） |
| `Ubuntu` / `Linux` / `NVIDIA` | **保持原词，不做音节拆分** | 禁写 `Ubuntu/U bun tu`、`Linux/Li nux`（`5a358dea`） |
| `Xeon` | `Xeon/(zhi4)(qiang2)`（至强） | 中文技术解说最自然（`5a358dea`） |
| `LTS` / `CPU` / `GPU` / `VRAM` / `NVMe` / `PC` | `LTS/L T S`、`CPU/C P U`、`GPU/G P U`、`VRAM/V RAM`、`NVMe/N V M e`、`PC/P C` | 逐字母读 |
| `128K` / `64K` / `32K` / `16K` | 口播层转 `一百二十八K` / `六十四K` / `三十二K` / `十六K`，字幕保持 `128K` | 口播与字幕分离（`30b5cc17`） |
| 多段版本号（如 `4.46.3`、`0.29.18`） | 中间/末尾两位数按整十读：`四点四十六点三`、`零点二十九点十八` | 禁止逐位拆成“四六”“二九”（`db492edf`） |

---

## 四、模型名、量化格式、开源项目与缩写词表

| 原文 | 推荐规则 / 口播校准 | 备注 |
|---|---|---|
| `Qwen` / `Qwen4-35B-A3B` / `Qwen3.8-27B` | `Qwen → 千问`、`Qwen4-35B-A3B → 千问四 三十五B A三B`、`Qwen3.8-27B → 千问三点八 二十七B` | 统一“千问”+ 中文数字（`30b5cc17`、`ac665e68`、`db492edf`） |
| `A3B` / `A55B` | `A三B` / `A五十五B` | 模型架构激活参数中文读音 |
| `llama.cpp` | `llama.cpp/llama C P P` | 不读中间点号；不念后面具体构建号（`5a358dea`、`db492edf`） |
| `PTQ1_0` / `PQ2_0` / `Q2_0` / `Q8_0` / `Q4_0` | `P T Q 一零` / `P Q 二零` / `Q 二零` / `Q 八零` / `Q 四零`（或 `P T Q one zero` 保持全片一致） | 量化打包格式 |
| `FP16` / `BF16` / `FP8` / `MXFP8` / `MXFP4` / `NVFP4` / `W4A8` / `INT8` | `F P 十六`、`B F 十六`、`M X F P 八`、`N V F P 四`、`W四A八`、`int八` | 精度缩写 |
| `f16` / `q8` / `q4` | `F十六` / `Q八` / `Q四` | KV Cache 量化档位 |
| `MCP` / `MTP` / `KV` / `GGUF` / `GRPO` / `MoE` / `PR` / `SSH` / `YAML` / `CSV` / `JSON` / `ETF` / `LCP` / `ADK` / `MDN` | 逐字母加空格（如 `M C P`、`M T P`、`K V`、`G G U F`、`M o E`） | 防止连读成怪词 |
| `AG-UI` / `A2A` / `A2UI` / `ComfyUI` / `SwiftUI` | `A G U I`、`A二A`（或 `A two A`）、`A二U I`、`Comfy U I`、`Swift U I` | 协议与 UI 框架 |
| `FFmpeg` / `ffprobe` / `ffmpeg-skill` | `F F mpeg`、`F F probe`、`F F mpeg skill` | 音视频工具 |
| `vLLM` / `Ollama` / `LM Studio` | `v L L M`、`O llama`、`L M Studio` | 推理引擎 |
| `SQLite` / `etcd` / `RocketMQ` / `WebDAV` / `musl` / `CrUX` / `SPEC` | `S Q Lite`、`e t c d`、`Rocket M Q`、`Web DAV`、`muscle`、`C r U X`、`spec` | 基础设施缩写 |
| `Logseq` / `pi-logseq` / `Defuddle` / `Plannotator` / `n8n` / `t8y2` / `DBX` / `OCRia` / `LiteParse` / `Unsloth` / `Antigravity` | `Log seek`、`pi log seek`、`De fuddle`、`Plan otator`、`n eight n`、`t eight y two`、`D B X`、`O C R ia`、`Lite Parse`、`Un sloth`、`Anti gravity` | 常见高频项目名 |

---

## 五、变更记录

- `2026-12-11`：汇总工作区 9 个历史会话反馈及全仓库 `minimax_client.py` 规则初始化建立本规则库。
