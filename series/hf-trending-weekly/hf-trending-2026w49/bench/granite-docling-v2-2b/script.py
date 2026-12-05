"""ibm-granite/granite-docling-v2-2b 实测旁白脚本（含 vLLM 7.64 页/秒上限对比、中文读音校准、首尾简略独立）。"""
SCENES = {
    "S0_Intro": [
        "12月5日，实测 IBM 开源的 Granite Docling V2 2B 文档解析模型。",
        "整包 5.38 GB、Apache 2.0 协议，来看它在 Transformers 与 vLLM 双引擎下的显存红线、按需抽表提速与批量吞吐上限。",
    ],
    "S1_Hardware": [
        "测试环境：NVIDIA L4 显卡，23,034 MiB 显存，Ada Lovelace 架构，72 瓦功耗墙；12 核 Intel Xeon 处理器配 52 GiB 内存，Ubuntu 24.04 LTS 与 CUDA 13.0。",
        "部署依赖 Transformers 5.23 以上与 docling-core，BF16 空载显存只有 5.13 GiB。",
        "解码时务必显式传入 skip_special_tokens 等于 False，否则 DocLang 的结构标签和 512 网格坐标会被全部洗掉。",
    ],
    "S2_Prompts_Pages": [
        "在 Transformers 原生 BF16 下，全页解码稳定在每秒 28.4 到 29.0 token；代码页 4.09 秒，财务表格页 6.86 秒，综合报告页 10.09 秒。",
        "利用 DocLang 方括号按需提示词可以大幅剪枝：同一张综合报告页，全页输出 288 个 token、耗时 10.09 秒。",
        "只取纯文本和坐标降到 195 个 token、7.08 秒；纯文本降到 147 个 token、5.44 秒；仅抽表格砍到 98 个 token、3.90 秒，提速 2.59 倍，省掉 66% 无效解码。",
    ],
    "S3_Batch_vLLM": [
        "看引擎与批处理的极限吞吐：Transformers 下单页占 5.15 GiB，4 页并发仅涨到 5.31 GiB，吞吐从每秒 0.15 页提到 0.52 页、总速率 102.8 token 每秒。",
        "换上 vLLM 引擎后吞吐彻底释放：单页就达到每秒 0.33 页、66.8 token 每秒；8 页并发跃升到每秒 2.45 页；32 页并发更是冲上每秒 7.64 页、总解码 1,528.8 token 每秒，比 Transformers 单页暴涨 50 倍。",
        "实测也验证了一个细节：PyPI 稳定版 vLLM 暂未合并 MTP 投机接口，开启 MTP 需按官方说明安装 vLLM nightly 预发布版。",
    ],
    "S4_Quality_Outro": [
        "质量抽检方面，6 组输出全部通过 docling-core 无损转成 Markdown，财务表格的营收与同比增长率 100% 精准；同时记录了两处小瑕疵：代码页漏掉一处小数点，纯文本模式多补了一个 s。",
        "选型建议很清晰：6 到 8 GB 显卡用 Transformers 跑 5.15 GiB 轻量部署；16 GB 以上显卡批量转 PDF 直接上 vLLM，轻松跑到每秒 7.6 页。本期实测到此结束。",
    ],
}

ORDER = ["S0_Intro", "S1_Hardware", "S2_Prompts_Pages", "S3_Batch_vLLM", "S4_Quality_Outro"]
SAMPLE = {}
