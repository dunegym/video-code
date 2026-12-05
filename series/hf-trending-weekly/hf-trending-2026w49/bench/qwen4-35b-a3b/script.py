"""Qwen4-35B-A3B 实测旁白脚本（含 Strata + MTP 对比、开启 128K 上下文窗口口径、中文读音校准与简洁独立首尾）。"""
SCENES = {
    "S0_Intro": [
        "12月5日，实测阿里通义开源的 Qwen4-35B-A3B。",
        "它拥有原生 1M 上下文窗口，这次在开启 128K 上下文窗口的情况下，系统对比 llama.cpp 与 Strata 双引擎的速度上限、显存红线与 MTP 投机加速。",
    ],
    "S1_Hardware": [
        "测试环境：NVIDIA L4 显卡，23,034 MiB 显存，Ada Lovelace 架构，300 GB 每秒带宽，72 瓦功耗墙；12 核 Intel Xeon 处理器与 52 GiB 内存，Ubuntu 24.04 LTS 与 CUDA 13.0。",
        "我们同时实测两套引擎：现场编译的最新版 llama.cpp CUDA sm_89，以及专门针对 Qwen4 稀疏专家优化的 Strata 0.2.28。",
        "两套方案都把 20B n-gram 词表放在主机内存查表，不挤占显卡显存，让消费级单卡得以承接 35B MoE 主干。",
    ],
    "S2_Quants": [
        "先看 llama.cpp 下的三档 Unsloth 量化：9.75 GB 的 UD-IQ1_S、11.88 GB 的 UD-IQ2_XXS 和 17.21 GB 的 UD-IQ3_XXS。",
        "这里藏着一个 15 倍差距的内核坑：UD-IQ2_XXS 预填充高达每秒 2,440 token、解码 71.19 token 每秒；而更小的 IQ1_S 和更大的 IQ3_XXS 预填充双双暴跌到 160 左右。",
        "原因是当前 CUDA 矩阵内核只对 IQ2_XXS 命中了高速路径，另外两档触发了慢速回退。16 GB 显卡首选 UD-IQ2_XXS。",
    ],
    "S3_Params_128K": [
        "在 UD-IQ2_XXS 上看核心调优：开启 Flash Attention 让 2048 预填充从 1,442 暴涨到 2,359 token 每秒，提速 63.6%，解码从 48.9 提到 68.1。",
        "把 batch 拉到 2048、ubatch 拉到 1024，预填充冲上 2,536 token 每秒；KV 缓存压到 q8_0 或 q4_0 速度仅掉 2%。",
        "在开启 128K 上下文窗口的情况下，实测 0 到 128K 深度衰减：解码从 69.04 降至 16K 的 46.98，128K 深度依然稳守每秒 29.54 token。",
    ],
    "S4_VRAM": [
        "看开启 128K 上下文窗口时的实测显存红线：llama.cpp 下 UD-IQ1_S 配 q8 缓存仅占 10.88 GiB，稳压 12 GB 显卡。",
        "UD-IQ2_XXS 配 q8 缓存占 12.86 GiB，挂上 2.01 GB 的 MTP 草稿头共 15.32 GiB；而 Strata Compact 配 int8 缓存和内置 MTP，总显存只要 14.06 GiB，比 llama.cpp 还省了 1.26 GiB，轻松压进 16 GB 单卡。",
        "24 GB 显卡则可直接上 17.83 GiB 的 UD-IQ3_XXS。",
    ],
    "S5_Strata_MTP": [
        "把两套引擎拉到极限上限同台对比：llama.cpp 开启 MTP n_max=3 后，工具调用从 14.38 提到 37.35 token 每秒，Python 编码从 50.1 提到 63.5。",
        "换上 Strata 0.2.28 专化引擎后性能直接跃升：不开 MTP 编码就达到 79.84 token 每秒；打开内置 MTP 后，Python 编码冲上 85.01 token 每秒，工具调用飙到 62.62，数学推理 73.63，中文问答 60.01。",
        "质量抽检方面，工具调用精准命中 get_weather，编码手写 O(1) LRU 通过；把输出上限放宽到 2048 后，数学与中文问答也完整输出了推导和结论，避开了此前 512 预算被默认高强度思考吃光的截断坑。",
    ],
    "S6_Outro": [
        "总结消费级选型：12 GB 显存用 llama.cpp 跑 UD-IQ1_S，10.88 GiB 稳开 128K 上下文窗口；16 GB 显卡追求极限解码速度直接上 Strata Compact 加 MTP，14.06 GiB 显存跑到 85 token 每秒。",
        "如果需要极速长文档预填充，llama.cpp 的 UD-IQ2_XXS 依然保持 2,440 token 每秒优势；记得预留 24 GB 以上主机内存承载 n-gram 词表。本期实测到此结束。",
    ],
}

ORDER = ["S0_Intro", "S1_Hardware", "S2_Quants", "S3_Params_128K", "S4_VRAM", "S5_Strata_MTP", "S6_Outro"]
SAMPLE = {}
