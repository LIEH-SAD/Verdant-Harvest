package com.verdant_harvest.Blocks.Block;

import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 原版把 {@link StairBlock} 的构造器收成了 protected（要求走方块注册流程），
 * 共享代码不在 {@code net.minecraft} 包里，因此用一个公开子类把它放出来。
 */
public class BlockMapleStairs extends StairBlock {

    public BlockMapleStairs(BlockState baseState, BlockBehaviour.Properties properties) {
        super(baseState, properties);
    }
}
