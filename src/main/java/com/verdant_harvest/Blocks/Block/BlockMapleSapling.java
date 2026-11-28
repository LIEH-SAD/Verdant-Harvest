package com.verdant_harvest.Blocks.Block;

import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** 公开 {@link SaplingBlock} 的 protected 构造器。 */
public class BlockMapleSapling extends SaplingBlock {

    public BlockMapleSapling(TreeGrower treeGrower, BlockBehaviour.Properties properties) {
        super(treeGrower, properties);
    }
}
