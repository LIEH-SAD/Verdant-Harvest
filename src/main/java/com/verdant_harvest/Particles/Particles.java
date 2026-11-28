package com.verdant_harvest.Particles;

import com.verdant_harvest.Init;
import com.verdant_harvest.platform.Platform;
import com.verdant_harvest.platform.RegistryEntry;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;

/**
 * 本模组自定义的粒子类型。目前只有枫叶飘落粒子，贴图与形状在
 * {@code assets/verdant_harvest/particles/maple_leaf.json} 与
 * {@code textures/particle/maple_leaf_*.png} 中定义。
 */
public final class Particles {

    public static final RegistryEntry<SimpleParticleType> MAPLE_LEAF = Platform.get().register(
            BuiltInRegistries.PARTICLE_TYPE,
            Init.id("maple_leaf"),
            () -> new MapleLeafParticleType(false));

    private Particles() {
    }

    public static void init() {
    }
}
