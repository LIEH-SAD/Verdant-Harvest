package com.verdant_harvest.fabric;

//? if fabric {
import com.verdant_harvest.Blocks.Blocks;
import com.verdant_harvest.Items.Items;
import com.verdant_harvest.platform.IPlatform;
import com.verdant_harvest.platform.MenuFactory;
import com.verdant_harvest.platform.RegistryEntry;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.CreativeModeTab;

import java.util.function.Supplier;

/**
 * Fabric 侧的通用加载器服务实现。
 *
 * <p>Fabric 的注册表没有“冻结窗口”，对象可以立刻创建并注册。
 */
public class FabricPlatform implements IPlatform {

    @Override
    public <V, T extends V> RegistryEntry<T> register(Registry<V> registry, ResourceKey<V> key, Supplier<T> factory) {
        T value = factory.get();
        Registry.register(registry, key, value);
        return new RegistryEntry<>(key, () -> value);
    }

    @Override
    public <V, T extends V> T registerInstance(Registry<V> registry, ResourceKey<V> key, T value) {
        return Registry.register(registry, key, value);
    }

    @Override
    public <T extends AbstractContainerMenu> MenuType<T> createMenuType(MenuFactory<T> factory) {
        // Fabric API 的 classtweaker 放开了 MenuType 的私有构造器与 MenuSupplier。
        return new MenuType<>(factory::create, FeatureFlags.DEFAULT_FLAGS);
    }

    @Override
    public void addCreativeTabItems() {
        CreativeModeTabEvents.modifyOutputEvent(tab("building_blocks")).register(output -> {
            output.accept(Blocks.MAPLE_PLANKS.get());
            output.accept(Blocks.MAPLE_STAIRS.get());
            output.accept(Blocks.MAPLE_SLAB.get());
            output.accept(Blocks.MAPLE_FENCE.get());
            output.accept(Blocks.MAPLE_FENCE_GATE.get());
        });
        CreativeModeTabEvents.modifyOutputEvent(tab("natural_blocks")).register(output -> {
            output.accept(Blocks.MAPLE_LOG.get());
            output.accept(Blocks.MAPLE_WOOD.get());
            output.accept(Blocks.STRIPPED_MAPLE_LOG.get());
            output.accept(Blocks.STRIPPED_MAPLE_WOOD.get());
            output.accept(Blocks.MAPLE_LEAVES.get());
            output.accept(Blocks.MAPLE_SAPLING.get());
        });
        CreativeModeTabEvents.modifyOutputEvent(tab("functional_blocks")).register(output -> {
            output.accept(Blocks.POT.get());
            output.accept(Items.MAPLE_SIGN.get());
            output.accept(Items.MAPLE_HANGING_SIGN.get());
        });
        CreativeModeTabEvents.modifyOutputEvent(tab("redstone_blocks")).register(output -> {
            output.accept(Items.MAPLE_DOOR.get());
            output.accept(Blocks.MAPLE_TRAPDOOR.get());
            output.accept(Blocks.MAPLE_BUTTON.get());
            output.accept(Blocks.MAPLE_PRESSURE_PLATE.get());
        });
        CreativeModeTabEvents.modifyOutputEvent(tab("food_and_drinks")).register(output -> {
            output.accept(Items.CORN.get());
            output.accept(Items.ROAST_CORN.get());
            output.accept(Items.CORN_KERNEL.get());
            output.accept(Items.POPCORN.get());
        });
    }

    @Override
    public void afterBlocksRegistered(Runnable action) {
        // Fabric 没有注册冻结窗口，方块在 register() 返回时就已经可以取用了。
        action.run();
    }

    private static ResourceKey<CreativeModeTab> tab(String id) {
        return ResourceKey.create(BuiltInRegistries.CREATIVE_MODE_TAB.key(), Identifier.withDefaultNamespace(id));
    }
}
//?}
