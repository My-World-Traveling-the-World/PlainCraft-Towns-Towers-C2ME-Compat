<div align="center">

# PlainCraft Towns and Towers C2ME Compat

**修复 Towns and Towers 雪地针叶林村庄草地装饰在 C2ME 下向远区块越界放置方块（`Detected setBlock in a far chunk`）的问题**

![Minecraft](https://img.shields.io/badge/Minecraft-1.21.1-5D8731?style=flat-square)
![Loader](https://img.shields.io/badge/Loader-Fabric-DBD0B4?style=flat-square)
![Java](https://img.shields.io/badge/Java-21+-ED8B00?style=flat-square)
![Type](https://img.shields.io/badge/Type-Builtin%20Datapack-4A6FA5?style=flat-square)
![License](https://img.shields.io/badge/License-未声明-7A7A7A?style=flat-square)
[![GitHub Stars](https://img.shields.io/github/stars/My-World-Traveling-the-World/PlainCraft-Towns-Towers-C2ME-Compat?style=flat-square)](https://github.com/My-World-Traveling-the-World/PlainCraft-Towns-Towers-C2ME-Compat/stargazers)
[![GitHub Issues](https://img.shields.io/github/issues/My-World-Traveling-the-World/PlainCraft-Towns-Towers-C2ME-Compat?style=flat-square)](https://github.com/My-World-Traveling-the-World/PlainCraft-Towns-Towers-C2ME-Compat/issues)

</div>

---

## 简介

`plaincraft-towns-towers-c2me-compat`（`0.1.0-local`）是一个面向 `Towns and Towers`（`t_and_t` `1.13.9`）的 Fabric 兼容模组。它**不使用 Mixin，也不修改原模组 JAR**，而是通过 Fabric API 注册一个始终启用的内置数据包，收紧 `kaisyn:village/common/decor/decor_grass_patches` 模板池的扩散配置，避免触发 C2ME 远区块写入告警与状态污染。

---

## 问题原因与工作原理

`towns_and_towers:village_snowy_taiga` 等村庄装饰引用了模板池 `kaisyn:village/common/decor/decor_grass_patches`。原版配置中包含 `minecraft:in_square` 与高频重复次数（草地 `25` 次、高草 `10` 次）以及自引用 `fallback`，在 C2ME 并行世界生成下会将方块写入请求扩散到结构边界之外的远区块（测试种子 `-41130170067` 下原版约产生 1062 次 `Detected setBlock in a far chunk`）。

本模组在 [`PlainCraftTownsTowersCompat`](src/main/java/local/plaincrafttownstowerscompat/PlainCraftTownsTowersCompat.java) 初始化时检查 `t_and_t` 已加载，并通过 `ResourceManagerHelper.registerBuiltinResourcePack` 以 `ALWAYS_ENABLED` 方式注入内置数据包 [`decor_grass_patches.json`](src/main/resources/resourcepacks/towns_towers_c2me_compat/data/kaisyn/worldgen/template_pool/village/common/decor/decor_grass_patches.json)：

| 配置项 | 原 Towns and Towers | 本兼容包覆写后 |
|---|---|---|
| `fallback` | 自引用模板池 | `minecraft:empty` |
| `minecraft:in_square` | 存在（导致跨区块横向扩散） | **移除** |
| `minecraft:patch_grass` 次数 | `25`（weight `5`） | `4`（weight `5`） |
| `minecraft:patch_tall_grass` 次数 | `10`（weight `1`） | `2`（weight `1`） |
| 房屋、道路、Jigsaw 主体与种子 | — | **完全保持不变** |

```mermaid
flowchart LR
    A["Fabric ModInitializer"] --> B{"检查 t_and_t 已加载"}
    B --> C["注册 ALWAYS_ENABLED 内置数据包 (pack_format=48)"]
    C --> D["覆写 kaisyn:village/common/decor/decor_grass_patches"]
    D --> E["移除 in_square + 计数降为 4/2 + fallback 改 empty"]
```

---

## 运行环境与依赖

依据 [`src/main/resources/fabric.mod.json`](src/main/resources/fabric.mod.json)：

| 项目 | 要求 | 说明 |
|---|---|---|
| **Minecraft** | `1.21.1` | 内置数据包 `pack_format` 为 `48` |
| **Fabric Loader** | `>=0.16.0` | 必填 |
| **Fabric API** | `*` | 必填（用于 `ResourceManagerHelper.registerBuiltinResourcePack`） |
| **Towns and Towers (`t_and_t`)** | `1.13.9` | 必填（精确版本依赖） |
| **Java** | `>=21` | 源码使用反射调用 `net.minecraft.class_2960` 与 Fabric API |

> 本模组**不使用**独立配置文件或 JVM `-D` 系统属性。

---

## 构建与验证

### 方式一：Python 补丁构建与产物校验（推荐）

`build_patch.py` 会先校验上游 `t_and_t` JAR 中仍存在目标 `in_square` 池，再以 `--release 21` 编译并打包：

```powershell
# 1. 构建兼容包（默认 javac 路径可通过 --javac 覆盖）
python build_patch.py `
  --towns-towers <towns-and-towers-1.13.9.jar> `
  --fabric-loader <fabric-loader-0.19.3.jar> `
  --output build/plaincraft-towns-towers-c2me-compat-0.1.0-local.jar

# 2. 校验产物内的数据包规则与入口类字节码标记
python verify_patch.py build/plaincraft-towns-towers-c2me-compat-0.1.0-local.jar
```

`verify_patch.py` 通过后将输出：`safePoolCounts=4,2; inSquare=0; fallback=minecraft:empty`。

### 方式二：Gradle 构建

仓库同时包含 [`build.gradle`](build.gradle)，也可直接运行：

```powershell
.\gradlew.bat build
```

实机验收标准：使用测试种子 `-41130170067` 生成雪地针叶林村庄时，日志中 `Detected setBlock in a far chunk` 应由原约 `1062` 次降至 `0`。

---

## 已知限制

1. **版本精确绑定**：`fabric.mod.json` 声明 `t_and_t: 1.13.9`，若 Towns and Towers 升级到其他版本且路径或结构发生变更需重新核对 `decor_grass_patches.json`。
2. **仅覆盖草地装饰池**：当前仅处理 `kaisyn:village/common/decor/decor_grass_patches`；若后续发现其他模板池仍有极少量远区块写入，需进一步收紧对应装饰的随机扩散配置。
3. **脚本默认路径**：`build_patch.py` 的 `--javac` 默认指向 Windows 路径下的 JDK 25，跨环境构建时请显式传入 `--javac`。

---

## 许可证

`未声明`（`src/main/resources/fabric.mod.json` 中未包含 `license` 字段，仓库内无 `LICENSE` 文件）。
---

## 🧩 云游四海生态

本项目属于 **[云游四海（PlainCraft）](https://github.com/My-World-Traveling-the-World)** Minecraft 1.21.1 Fabric 开源模组生态：

- 🌏 **[云游四海组织主页](https://github.com/My-World-Traveling-the-World)** — 全生态 44 个公开模组/组件索引与世界生成架构总览
- 🔌 **[PlainCraft-Worldgen-API](https://github.com/My-World-Traveling-the-World/PlainCraft-Worldgen-API)** — 公共世界生成与负载协同前置契约（`roadweaver_api`）
- 🌊 **[Streams-Reflowing](https://github.com/My-World-Traveling-the-World/Streams-Reflowing)** → 🏯 **[PlainCraft-Great-Wall](https://github.com/My-World-Traveling-the-World/PlainCraft-Great-Wall)** → 🛤️ **[Roadweaver-Remastered](https://github.com/My-World-Traveling-the-World/Roadweaver-Remastered)** — 主世界严格串行生成核心三部曲
