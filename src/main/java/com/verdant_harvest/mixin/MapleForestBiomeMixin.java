package com.verdant_harvest.mixin;

import com.mojang.datafixers.util.Pair;
import com.verdant_harvest.worldgen.MapleForests;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.biome.OverworldBiomeBuilder;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

import java.util.function.Consumer;

/**
 * 把枫林接进主世界的气候参数表。
 *
 * <p>26.x 的 {@code minecraft:overworld} 参数表虽然是数据包注册表，但 JSON 只能引用
 * 内置的 preset（{@code minecraft:overworld} / {@code minecraft:nether}），preset 本身
 * 由 {@link OverworldBiomeBuilder#addBiomes} 现场生成，无法用数据包“追加”条目。
 *
 * <p>这里包一层 {@link Consumer}：原版每产出一组（气候参数点 → 群系），
 * 如果群系是森林、且落在枫林选定的奇怪度区间，就换成枫林。这样
 *   <ul>
 *     <li>不需要改动原版的私有方法/字段，版本间相对稳定；</li>
 *     <li>枫林与森林交错出现，而不是整片森林被替换；</li>
 *     <li>新世界、以及重建参数表时（客户端/服务端）都会生效。</li>
 *   </ul>
 */
@Mixin(OverworldBiomeBuilder.class)
public class MapleForestBiomeMixin {

    @ModifyVariable(method = "addBiomes", at = @At("HEAD"), argsOnly = true)
    private Consumer<Pair<Climate.ParameterPoint, ResourceKey<Biome>>> verdantHarvest$injectMapleForest(
            Consumer<Pair<Climate.ParameterPoint, ResourceKey<Biome>>> original) {
        return entry -> {
            ResourceKey<Biome> biome = entry.getSecond();
            if (Biomes.FOREST.equals(biome) && MapleForests.isMapleClimateBand(entry.getFirst().weirdness())) {
                original.accept(Pair.of(entry.getFirst(), MapleForests.MAPLE_FOREST));
            } else {
                original.accept(entry);
            }
        };
    }
}
