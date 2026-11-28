package com.verdant_harvest.Blocks;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.WoodType;

import java.lang.reflect.Field;
import java.util.Map;

import static com.verdant_harvest.Init.LOGGER;

/**
 * 枫木的 {@link BlockSetType} / {@link WoodType}。
 *
 * <p>26.x 里这两者仍是“写死在原版代码里”的类型（不是数据包注册表），原版只通过私有的
 * {@code register} 把实例塞进内部 {@code TYPES} 表；因此这里先公开构造，再用反射把实例
 * 补进表里。这样 {@code WoodType.CODEC}（告示牌、栅栏门等方块定义用）也能解析
 * {@code verdant_harvest:maple}。
 */
public final class ModWoodTypes {

    public static final BlockSetType MAPLE_BLOCK_SET = new BlockSetType("maple");

    public static final WoodType MAPLE = new WoodType(
            "maple",
            MAPLE_BLOCK_SET,
            SoundType.WOOD,
            SoundType.HANGING_SIGN,
            SoundEvents.FENCE_GATE_CLOSE,
            SoundEvents.FENCE_GATE_OPEN);

    static {
        put(BlockSetType.class, "TYPES", MAPLE_BLOCK_SET);
        put(WoodType.class, "TYPES", MAPLE);
    }

    private ModWoodTypes() {
    }

    @SuppressWarnings("unchecked")
    private static <T> void put(Class<?> owner, String fieldName, T value) {
        try {
            Field field = owner.getDeclaredField(fieldName);
            field.setAccessible(true);
            Object raw = field.get(null);
            if (raw instanceof Map<?, ?> map) {
                ((Map<String, T>) map).put(value.toString(), value);
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            // 注册失败只会影响数据包里的 wood_type 名称解析，不影响正常游戏；
            // 原版表里没有本类型时 CODEC 解析会返回错误，这里降到只记日志。
            LOGGER.warn("Unable to add {} to {}#{}", value, owner.getSimpleName(), fieldName, e);
        }
    }

    public static void init() {
    }
}
