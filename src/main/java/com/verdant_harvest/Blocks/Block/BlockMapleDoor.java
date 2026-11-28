package com.verdant_harvest.Blocks.Block;

import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;

/** 公开 {@link DoorBlock} 的 protected 构造器。 */
public class BlockMapleDoor extends DoorBlock {

    public BlockMapleDoor(BlockSetType type, BlockBehaviour.Properties properties) {
        super(type, properties);
    }
}
