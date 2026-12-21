# 问答：模型的非商业许可（草稿）

> **草稿，等主人决定后才能公开。** 这里只复述 [NOTICE.md](../NOTICE.md) 和上游许可原文写了什么，不是法律意见，也不替你判断某种用法是否允许。

[English](#english)

### 观羽是免费的，为什么还说有些部分「仅限非商业用途」？

观羽的代码是 MIT 许可。但它用到的几个模型文件有自己的许可，和代码分开算。

### 哪些文件仅限非商业用途？

眼/喙模型头（`parts.safetensors`）和飞行模型头（`flight.safetensors`），来自 bioclip-bird-heads。它们的许可文件 `WEIGHTS-LICENSE.md` 写的是 non-commercial use only，原因是训练数据：

- 眼/喙模型头用 CUB-200-2011 训练。这个数据集的图片只供非商业的研究和教学使用。
- 飞行模型头用 iNaturalist 照片训练。4,883 张里 4,245 张是 CC BY-NC。

那份文件也写明：这是作者对数据许可的理解，不是法律意见；个人研究以外的用途，请先自己核实。

Mac 版首次下载这两个文件，iPhone 版把它们打包在应用里。两边都要用到它们。

### BirdNET 地理模型是什么许可？

观羽用的是 BirdNET+ 地理模型 v3.0.4（`BirdNET+_Geomodel_V3.0.4_Global_14K_FP32.onnx`），直接从 birdnet-team/geomodel 的发布页下载。

关于它的许可，有两份说法：

- geomodel 仓库的 `LICENSE-MODELS.md`：模型权重和标签文件是 **Apache-2.0**。（NOTICE.md 记录 2026-11-17 读过；2026-12-20 再读，仍是 Apache-2.0。）
- `birdnet` pip 包的 README：NOTICE.md 记录 2026-11-17 读到的是 **CC BY-NC-SA 4.0**。2026-12-20 再读，它写的是「BirdNET 3.0 模型，包括声学模型和地理模型，是 Apache-2.0」，CC BY-NC-SA 4.0 只用于 BirdNET 2.4 模型。

我们没有判断 v3.0.4 这个文件是否属于那句「BirdNET 3.0 模型」。这要主人决定。

### 用观羽筛自己的照片，然后卖照片，算不算商业用途？

这份草稿不回答这个问题。请自己阅读上面的许可原文，必要时咨询专业人士。

### 想做商业用途怎么办？

请先读 NOTICE.md 和上游许可原文。这些许可的限制不是观羽能放宽的。

---

<a id="english"></a>

# FAQ: non-commercial model licences (draft)

> **Draft, not to be published until the owner decides.** It only repeats what [NOTICE.md](../NOTICE.md) and the upstream licence texts say. It is not legal advice and does not say whether any particular use is allowed.

### GuanYu is free. Why are some parts "non-commercial only"?

GuanYu's code is MIT. Some model files it uses have their own licences, separate from the code.

### Which files are non-commercial only?

The eye/beak head (`parts.safetensors`) and the flight head (`flight.safetensors`) from bioclip-bird-heads. Their `WEIGHTS-LICENSE.md` says non-commercial use only, because of the training data:

- The eye/beak head is trained on CUB-200-2011, whose images are for non-commercial research and educational purposes only.
- The flight head is trained on iNaturalist photos: 4,245 of the 4,883 are CC BY-NC.

The same file says this is the authors' reading of the data licences, not legal advice, and asks you to check before any use beyond personal research.

The Mac app downloads both files on first use; the iPhone app includes them. Both use them.

### What licence does the BirdNET geo model have?

GuanYu uses the BirdNET+ geo model v3.0.4 (`BirdNET+_Geomodel_V3.0.4_Global_14K_FP32.onnx`), downloaded directly from the birdnet-team/geomodel releases.

There are two statements:

- The geomodel repository's `LICENSE-MODELS.md`: model weights and label files are **Apache-2.0** (recorded in NOTICE.md as read on 2026-11-17; still Apache-2.0 when read again on 2026-12-20).
- The `birdnet` pip package README: NOTICE.md records **CC BY-NC-SA 4.0** as read on 2026-11-17. Read again on 2026-12-20, it says "the BirdNET 3.0 models, the acoustic model and its geo model" are Apache-2.0, and CC BY-NC-SA 4.0 applies to the BirdNET 2.4 models.

We have not decided whether the v3.0.4 file is one of those "BirdNET 3.0 models". That is for the owner to decide.

### I cull my own photos with GuanYu and sell some. Is that commercial use?

This draft does not answer that. Read the licence texts above yourself and ask a professional if you need to.

### What if I want commercial use?

Read NOTICE.md and the upstream licence texts first. GuanYu cannot relax their terms.
