package com.verdant_harvest.BlockEntity;

import com.verdant_harvest.Blocks.Blocks;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.BlockEntityTypes;

import java.lang.reflect.Field;
import java.util.Collections;
import java.util.HashSet;
import java.util.Set;

import static com.verdant_harvest.Init.LOGGER;

/**
 * 把枫木告示牌的方块补进原版 {@code BlockEntityType.SIGN} / {@code HANGING_SIGN}
 * 的有效方块集合。
 *
 * <p>26.x 的 {@code BlockEntityTypes} 用 {@code Set.of(...)} 构造有效方块集合（不可变），
 * 因此不能直接 {@code add}，只能把整个集合换成一个新的可变集合。这一步必须等方块
 * 真正注册完成后执行，见 {@code IPlatform#afterBlocksRegistered}。
 */
public final class MapleSignBlockEntities {

    private MapleSignBlockEntities() {
    }

    public static void register() {
        addValidBlocks(BlockEntityTypes.SIGN,
                Blocks.MAPLE_SIGN.get(),
                Blocks.MAPLE_WALL_SIGN.get());
        addValidBlocks(BlockEntityTypes.HANGING_SIGN,
                Blocks.MAPLE_HANGING_SIGN.get(),
                Blocks.MAPLE_WALL_HANGING_SIGN.get());
    }

    private static void addValidBlocks(BlockEntityType<?> type, Block... blocks) {
        try {
            Field field = BlockEntityType.class.getDeclaredField("validBlocks");
            field.setAccessible(true);
            @SuppressWarnings("unchecked")
            Set<Block> current = (Set<Block>) field.get(type);
            Set<Block> updated = new HashSet<>(current);
            Collections.addAll(updated, blocks);
            field.set(type, updated);
            LOGGER.debug("Registered {} maple sign blocks on {}", blocks.length, type);
        } catch (ReflectiveOperationException | RuntimeException e) {
            LOGGER.error("Unable to extend the valid block set of {}", type, e);
        }
    }
}
