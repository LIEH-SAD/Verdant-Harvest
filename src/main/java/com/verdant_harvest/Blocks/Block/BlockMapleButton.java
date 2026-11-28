package com.verdant_harvest.Blocks.Block;

import net.minecraft.world.level.block.ButtonBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;

/** 公开 {@link ButtonBlock} 的 protected 构造器。 */
public class BlockMapleButton extends ButtonBlock {

    public BlockMapleButton(BlockSetType type, int ticksToStayPressed, BlockBehaviour.Properties properties) {
        super(type, ticksToStayPressed, properties);
    }
}
