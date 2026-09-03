# PlainCraft Towns and Towers C2ME Compat 0.1.0

- 针对 `towns_and_towers:village_snowy_taiga` 使用的 `kaisyn:village/common/decor/decor_grass_patches`。
- 通过 Fabric API 注册始终启用的内置数据包，保证覆盖优先级。
- 去除结构 Feature Pool 中会扩散到远区块的 `minecraft:in_square`。
- 草地与高草装饰次数由 `25/10` 降为 `4/2`，保留 `5:1` 权重。
- fallback 从自引用改为 `minecraft:empty`。
- 不修改房屋、道路、Jigsaw 主体、结构起点或世界种子。

测试种子：`-41130170067`。

验收日志：`Detected setBlock in a far chunk` 应由原来的约 1062 次降为 0；若仍有少量记录，再对装饰本身的随机扩散做第二级收紧。
