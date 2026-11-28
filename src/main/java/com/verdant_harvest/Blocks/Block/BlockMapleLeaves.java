package com.verdant_harvest.Blocks.Block;

import com.verdant_harvest.Particles.Particles;
import net.minecraft.core.BlockPos;
import net.minecraft.util.ParticleUtils;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.TintedParticleLeavesBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;

/**
 * 枫树叶：保留原版树叶的褪色/水logged/粒子概率逻辑，只把飘落粒子换成
 * 自定义的枫叶粒子（红色、枫叶轮廓）。
 */
public class BlockMapleLeaves extends TintedParticleLeavesBlock {

    public BlockMapleLeaves(BlockBehaviour.Properties properties) {
        super(0.02F, properties);
    }

    @Override
    protected void spawnFallingLeavesParticle(Level level, BlockPos pos, RandomSource random) {
        ParticleUtils.spawnParticleBelow(level, pos, random, Particles.MAPLE_LEAF.get());
    }
}
