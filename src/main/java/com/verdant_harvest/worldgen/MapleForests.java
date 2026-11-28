package com.verdant_harvest.worldgen;

import com.verdant_harvest.Init;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.block.grower.TreeGrower;
//? if <26.3 {
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
//?} else {
/*import net.minecraft.util.random.WeightedList;
import net.minecraft.world.level.levelgen.feature.Feature;
*///?}

import java.util.Optional;

/**
 * 枫林相关的注册表键与世界生成常量。
 *
 * <p>生物群系、地物都是数据包注册表，Java 这边只需要持有键：
 * <ul>
 *   <li>{@code data/verdant_harvest/worldgen/biome/maple_forest.json}</li>
 *   <li>26.2：{@code worldgen/configured_feature/maple_tree*.json} +
 *       {@code worldgen/placed_feature/trees_maple*.json}</li>
 *   <li>26.3：{@code worldgen/feature/maple_tree*.json} +
 *       {@code worldgen/placed_feature/trees_maple*.json}（26.3 把 configured feature
 *       并进了 {@code FEATURE} 注册表）</li>
 * </ul>
 *
 * <p>{@link #MAPLE_FOREST} 会在 {@code OverworldBiomeBuilder} 生成主世界气候参数表时，
 * 替换掉若干“奇怪度”区间内的森林，从而让枫林自然生成（见 {@code MapleForestBiomeMixin}）。
 */
public final class MapleForests {

    public static final ResourceKey<Biome> MAPLE_FOREST =
            ResourceKey.create(Registries.BIOME, Init.id("maple_forest"));

    //? if <26.3 {
    public static final ResourceKey<ConfiguredFeature<?, ?>> MAPLE_TREE =
            ResourceKey.create(Registries.CONFIGURED_FEATURE, Init.id("maple_tree"));
    //?} else {
    /*public static final ResourceKey<Feature> MAPLE_TREE =
            ResourceKey.create(Registries.FEATURE, Init.id("maple_tree"));
    *///?}

    /**
     * 树苗长成的树。{@link TreeGrower} 的构造器是公开的，并会把自身登记进内部名称表；
     * 26.3 的构造器改用 {@code WeightedList} 表示候选树。
     */
    //? if <26.3 {
    public static final TreeGrower MAPLE_TREE_GROWER =
            new TreeGrower("maple", Optional.empty(), Optional.of(MAPLE_TREE), Optional.empty());
    //?} else {
    /*public static final TreeGrower MAPLE_TREE_GROWER = new TreeGrower(
            "maple", WeightedList.of(MAPLE_TREE), WeightedList.of(), WeightedList.of(), MAPLE_TREE);
    *///?}

    /** 枫林占据主世界的“奇怪度”中段：[0.2667, 0.4] 与 [-0.4, -0.2667]。 */
    private static final long WEIRDNESS_MID_POSITIVE = Climate.quantizeCoord(1.0F / 3.0F);
    private static final long WEIRDNESS_MID_NEGATIVE = Climate.quantizeCoord(-1.0F / 3.0F);

    private MapleForests() {
    }

    /**
     * 判断某个气候参数点是否落在枫林选取的奇怪度区间内。
     *
     * <p>用区间中点判断而不是比较端点：原版的区间端点是 {@code float} 量化成
     * {@code long} 的，直接比较端点容易被最后一位的舍入差异影响。
     */
    public static boolean isMapleClimateBand(Climate.Parameter weirdness) {
        return contains(weirdness, WEIRDNESS_MID_POSITIVE) || contains(weirdness, WEIRDNESS_MID_NEGATIVE);
    }

    private static boolean contains(Climate.Parameter parameter, long value) {
        return parameter.min() <= value && value <= parameter.max();
    }

    public static void init() {
    }
}
