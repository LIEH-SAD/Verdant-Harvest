# Verdant Harvest

Minecraft **26.2 / 26.3** 的 Fabric + NeoForge 双端模组（"A timely snow promises a good harvest."）。

项目使用 [Stonecutter](https://stonecutter.kikugie.dev/) 做多版本管理：同一份 `src/` 会分别按
`26.2-fabric`、`26.2-neoforge`、`26.3-fabric`、`26.3-neoforge` 四个节点编译。

## 项目结构

```
verdant-harvest/
├── src/main/java/        共享代码 + 各加载器实现（用 Stonecutter 条件区分）
├── src/main/resources/   共享资源 + fabric.mod.json + neoforge.mods.toml
├── src/26.2/resources/   26.2 专属数据（旧版 worldgen / advancement 结构）
├── src/26.3/resources/   26.3 专属数据（FEATURE 注册表 / 新版群系与进度结构）
├── build.fabric.gradle.kts    Fabric 节点构建脚本（Loom）
├── build.neoforge.gradle.kts  NeoForge 节点构建脚本（ModDevGradle）
├── stonecutter.gradle.kts     Stonecutter 控制器（当前激活节点、条件常量）
├── stonecutter.properties.toml  模组元数据 + 各版本/加载器的依赖版本
├── buildSrc/             NeoForge 编译互斥服务（避免多版本同时重编译 Minecraft）
└── versions/             Stonecutter 生成的节点工程（已 gitignore）
```

两个构建脚本都会把 `src/<节点版本>/resources` 加进对应节点的资源目录：
26.2 与 26.3 的世界生成数据布局不兼容（configured feature 在 26.3 并入了
`FEATURE` 注册表，群系刷怪配置改成了属性），因此这部分数据按版本分开放置，
而方块/物品模型、配方、掉落表、标签等两边一致的内容仍放在 `src/main/resources`。

加载器专用的 Java 文件（`com.verdant_harvest.fabric.*` / `com.verdant_harvest.neoforge.*`）
整文件包在 `//? if fabric { ... //?}` / `//? if neoforge { ... //?}` 里；
26.2 与 26.3 之间的原版 API 差异用 `//? if <26.3 { ... //?} else { ... //?}` 处理。

`versions/` 是生成目录：`build/` 产物、IntelliJ 运行配置和 `stonecutterSwitchTo...` 任务都由
插件生成，不需要提交。

## 版本

| 组件 | 26.2 节点 | 26.3 节点 |
| --- | --- | --- |
| Minecraft | 26.2 | 26.3 |
| Fabric Loader | 0.19.5 | 0.19.5 |
| Fabric API | 0.161.0+26.2 | 0.163.0+26.3 |
| NeoForge | 26.2.0.88 | 26.3.0.86 |

公共工具链：Java 25、Fabric Loom 1.18.4（需 Gradle 9.7+）、ModDevGradle 2.0.148、
Stonecutter 0.9.8、Gradle 9.7.0。所有版本集中在 `stonecutter.properties.toml`。

Gradle 守护进程通过 `gradle/gradle-daemon-jvm.properties` 要求 Java 25；缺失时由
foojay resolver 自动下载。

## 常用命令

```bash
./gradlew build                        # 构建 4 个节点的 jar
./gradlew :26.2-fabric:runClient       # 26.2 Fabric 客户端（开发配置）
./gradlew :26.3-fabric:runClient       # 26.3 Fabric 客户端
./gradlew :26.2-neoforge:runClient     # 26.2 NeoForge 客户端
./gradlew :26.3-neoforge:runClient     # 26.3 NeoForge 客户端
./gradlew :26.3-fabric:runDatagen      # Fabric 数据生成
./gradlew :26.3-neoforge:runData       # NeoForge 数据生成
```

`build` 结束后，各节点的 jar 会被 `buildAndCollect` 汇总到根目录 `build/libs/{模组版本}/`
（各节点自己的 `versions/<节点>/build/libs/` 仍然保留）。所有节点共用根目录的 `run/` 作为运行目录。

在 IntelliJ IDEA 中执行一次 Gradle 同步后，Loom / ModDevGradle 会为每个节点生成
`runClient` / `runServer` / 数据生成运行配置，可直接从右上角运行。
`stonecutterSwitchTo<节点>` 运行配置用来切换 `src/` 中激活的版本/加载器状态。

## 枫林

新增的红色枫林与配套枫木方块。贴图沿用**原版樱花木套装的明暗结构**（木板行、树皮沟槽、
树叶簇、门板/活板门格栅），只把色相重映射为红棕木色与红叶色板，保留原版 16×16
的辨识度（告示牌按原版规格保留 32×32）。木材使用偏红棕的枫木色，叶片/粒子使用鲜红、朱红
与少量橙色高光；地形/草皮颜色为 `#6F0000`（群系 JSON 的 `effects.grass_color` /
`foliage_color`）。

* 群系 `verdant_harvest:maple_forest`：红色枫树、深红草皮、暖色天空与雾、
  秋季林地音效与刷怪配置。
* 地形：只替换风袭/山地类气候（风袭森林、风袭丘陵、风袭砂砾丘陵、石峰），
  并且只取两个“奇怪度”区间；不再替换平地森林，也不会占满所有山地。
  实测出生点附近最近枫林约 **2900 格**，其他方向通常 1500–3400 格，属于稀有景观，
  分布在山体上（常见 Y=128 / Y=192）。
* 方块：枫木原木/木头、去皮原木/木头、木板、楼梯、台阶、栅栏、栅栏门、门、
  活板门、按钮、压力板、告示牌、悬挂告示牌、枫树叶、枫树苗（含完整掉落表、
  配方、标签与建筑/运输配方进度）。
* 树苗会长成 `maple_tree`；枫林里同时生成小枫树、普通枫树、高枫树与巨型枫树四种，
  陡坡上还有一组不要求“可放树苗”的补充枫树，让山体也有红色树冠。
* 枫树叶使用自定义飘落粒子 `verdant_harvest:maple_leaf`：16×16 五裂枫叶轮廓、
  鲜红/朱红/橙色脉络，替换原版通用树叶粒子。
* 不再注册模组自己的创造模式物品栏：枫木方块与食物分别加入原版
  “建筑/自然/功能/红石/食物”物品栏。

方块/物品模型与贴图由 `tools/gen_maple_textures.py`、`tools/gen_maple_data.py`
生成（后者从原版樱花木数据克隆状态映射、配方与进度，只替换命名空间）。

## 平台差异如何处理

`src/main/java` 里的共享代码不直接引用加载器 API：两个加载器真正不一致的地方集中在
`com/verdant_harvest/platform/`，由各加载器入口点在 `Init.init()` 之前安装自己的实现。

| 接口 | 差异 | Fabric | NeoForge |
| --- | --- | --- | --- |
| `IPlatform#register` | 对象创建时机 | 立即创建并 `Registry.register` | 交给 `DeferredRegister`，在 RegisterEvent 中创建 |
| `IPlatform#registerInstance` | 已存在对象的注册时机 | 立即注册 | 延迟到 RegisterEvent |
| `IPlatform#addCreativeTabItems` | 原版物品栏修改方式 | `CreativeModeTabEvents` | `BuildCreativeModeTabContentsEvent` |
| `IPlatform#createMenuType` | `MenuType` 构造器可见性 | 由 Fabric API 的 classtweaker 放开 | 由 NeoForge 的 access transformer 放开 |
| `IPlatform#afterBlocksRegistered` | 注册完成后的补全时机 | 立即执行 | `RegisterEvent`（BLOCK，LOWEST）后执行 |
| `IClientPlatform#registerMenuScreens` | 界面注册入口 | `MenuScreens.register` | `RegisterMenuScreensEvent` |

### 为什么是"延迟创建"而不只是"延迟注册"

26.x 里 `Block`、`Item`、`BlockEntityType` 的**构造器**会调用
`Registry#createIntrusiveHolder` 把自己绑定进注册表；而 NeoForge 在 mod 构造期间冻结了
内置注册表。所以这两个类型必须先登记工厂、等到 `RegisterEvent` 才创建，共享代码因此持有
`RegistryEntry<T>` 句柄而不是实例本身（`Blocks.POT.get()`）。

`MenuType` / `CreativeModeTab` / `RecipeType` / `RecipeSerializer` 构造时不接触注册表，
可以立刻创建，只需延迟注册（`registerInstance`）。

### 26.2 → 26.3 的原版 API 变化

已用条件编译处理的部分：

- `Block` 的 `MapCodec`/`simpleCodec` 在 26.3 被移除 → 自定义方块的 `CODEC`/`codec()` 只在 `<26.3` 编译。
- `FuelValues` / `Level#fuelValues()` 在 26.3 被移除 → 26.3 改用 `DataComponents.COOKING_FUEL`
  与 `ResolvableInt.getFromItem(...)`。
- `BonemealableBlock` 的三个方法在 26.3 增加了 `BonemealSource` 参数。
- `ConfiguredFeature` 在 26.3 并入 `Registries.FEATURE`（`TreeGrower` 改用 `WeightedList`）→
  `MapleForests` 用条件编译分别持有键，世界生成数据也按版本分目录。
- `SignItem` 在 26.3 被移除 → 26.3 直接用 `StandingAndWallBlockItem(..., Direction.DOWN, ...)`。
- `PushReaction.DESTROY` 在 26.3 改名为 `POPPED`；`isViewBlocking` 的谓词多了一个 `AABB` 参数。
- 26.3 群系刷怪配置移入 `attributes` 的 `minecraft:gameplay/natural_mob_spawns`；
  配方进度 `recipe_unlocked` 的条件键从 `recipe` 改为 `recipes`。

## 已验证

- `:26.2-fabric:build`、`:26.3-fabric:build` 成功。
- 两个版本都能启动开发服务器，并用 `/locate biome verdant_harvest:maple_forest`
  定位到枫林：枫林只在两个奇怪度区间的风袭/山地气候出现，实测出生点最近约 2900 格，
  其余方向多为 1500–3400 格；找到的位置在山体上（Y=128 / Y=192）。
- 16×16 枫木/树叶/门贴图与 16×16 枫叶粒子、32×32 告示牌贴图均通过资源校验，无缺失贴图。
- 两个版本都能放置枫木方块，告示牌/悬挂告示牌会正确创建 `minecraft:sign` 方块实体；
  枫木墙告示牌、活板门等掉落表与配方在服务器加载时无报错。
- 两个版本中枫树苗都会在随机刻下长成枫树（测试时把 `random_tick_speed` 调到 1000）。
- 客户端实测：枫林山体可见红色树冠与石质山坡；建筑物品栏中出现“枫木楼梯”等枫木方块；
  自定义 `maple_leaf` 粒子命令可正常显示红色枫叶。
- 26.2/26.3 客户端能加载枫木模型与贴图（无缺失模型/贴图日志）。
- 模组自己的创造模式物品栏已移除；物品通过 `CreativeModeTabEvents` /
  `BuildCreativeModeTabContentsEvent` 挂到原版物品栏，服务端注册步骤中的
  `CreativeTabs` 阶段正常执行，Fabric 两个节点编译通过。
- NeoForge 节点需要访问 `maven.neoforged.net` 拉取 ModDevGradle 工具链；
  本次开发环境该域名不可达，因此最近一次改动未能在本机复测 NeoForge 节点
  （Fabric 节点的共享代码与平台接口已编译通过）。

## 许可

MIT --> Apache-2.0
[自0.0.2版本开始生效]
