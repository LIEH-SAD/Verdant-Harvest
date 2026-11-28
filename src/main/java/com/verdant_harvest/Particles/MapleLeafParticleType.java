package com.verdant_harvest.Particles;

import net.minecraft.core.particles.SimpleParticleType;

/**
 * 枫叶粒子类型。
 *
 * <p>{@link SimpleParticleType} 的构造器是 protected，原版由同包的
 * {@code ParticleTypes} 创建；这里用一个公开子类把它放出来。
 */
public class MapleLeafParticleType extends SimpleParticleType {

    public MapleLeafParticleType(boolean overrideLimiter) {
        super(overrideLimiter);
    }
}
