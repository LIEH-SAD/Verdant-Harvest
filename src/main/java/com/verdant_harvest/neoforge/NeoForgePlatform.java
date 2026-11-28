package com.verdant_harvest.neoforge;

//? if neoforge {
/*import com.verdant_harvest.Blocks.Blocks;
import com.verdant_harvest.Init;
import com.verdant_harvest.Items.Items;
import com.verdant_harvest.platform.IPlatform;
import com.verdant_harvest.platform.MenuFactory;
import com.verdant_harvest.platform.RegistryEntry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.CreativeModeTab;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.RegisterEvent;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Supplier;

// NeoForge 侧的通用加载器服务实现。
//
// NeoForge 在 mod 构造期间冻结了所有内置注册表，而且 Block/Item/BlockEntityType 的构造器
// 会立刻把自己绑定进注册表，所以不仅注册、连对象的创建都必须推迟到 RegisterEvent：
// 这里统一登记到 DeferredRegister，由 attachRegistrations() 挂到 mod 事件总线。
public class NeoForgePlatform implements IPlatform {

    private final IEventBus modEventBus;
    private final Map<Registry<?>, DeferredRegister<?>> deferredRegisters = new LinkedHashMap<>();

    public NeoForgePlatform(IEventBus modEventBus) {
        this.modEventBus = modEventBus;
    }

    @Override
    public <V, T extends V> RegistryEntry<T> register(Registry<V> registry, ResourceKey<V> key, Supplier<T> factory) {
        DeferredHolder<V, T> holder = deferredRegister(registry).<T>register(key.identifier().getPath(), factory);
        return new RegistryEntry<>(key, holder);
    }

    @Override
    public <V, T extends V> T registerInstance(Registry<V> registry, ResourceKey<V> key, T value) {
        deferredRegister(registry).register(key.identifier().getPath(), () -> value);
        return value;
    }

    @SuppressWarnings("unchecked")
    private <V> DeferredRegister<V> deferredRegister(Registry<V> registry) {
        return (DeferredRegister<V>) this.deferredRegisters.computeIfAbsent(registry,
                target -> DeferredRegister.create((Registry<V>) target, Init.MOD_ID));
    }

    // 把收集到的所有 DeferredRegister 挂到 mod 事件总线上，NeoForge 随后才会执行真正的注册。
    public void attachRegistrations() {
        this.deferredRegisters.values().forEach(register -> register.register(this.modEventBus));
    }

    @Override
    public <T extends AbstractContainerMenu> MenuType<T> createMenuType(MenuFactory<T> factory) {
        // NeoForge 的 access transformer 放开了 MenuType 的私有构造器与 MenuSupplier。
        return new MenuType<>(factory::create, FeatureFlags.DEFAULT_FLAGS);
    }

    @Override
    public void addCreativeTabItems() {
        this.modEventBus.addListener(BuildCreativeModeTabContentsEvent.class, event -> {
            ResourceKey<CreativeModeTab> tabKey = event.getTabKey();
            if (tabKey.equals(tab("building_blocks"))) {
                event.accept(Blocks.MAPLE_PLANKS.get());
                event.accept(Blocks.MAPLE_STAIRS.get());
                event.accept(Blocks.MAPLE_SLAB.get());
                event.accept(Blocks.MAPLE_FENCE.get());
                event.accept(Blocks.MAPLE_FENCE_GATE.get());
            } else if (tabKey.equals(tab("natural_blocks"))) {
                event.accept(Blocks.MAPLE_LOG.get());
                event.accept(Blocks.MAPLE_WOOD.get());
                event.accept(Blocks.STRIPPED_MAPLE_LOG.get());
                event.accept(Blocks.STRIPPED_MAPLE_WOOD.get());
                event.accept(Blocks.MAPLE_LEAVES.get());
                event.accept(Blocks.MAPLE_SAPLING.get());
            } else if (tabKey.equals(tab("functional_blocks"))) {
                event.accept(Blocks.POT.get());
                event.accept(Items.MAPLE_SIGN.get());
                event.accept(Items.MAPLE_HANGING_SIGN.get());
            } else if (tabKey.equals(tab("redstone_blocks"))) {
                event.accept(Items.MAPLE_DOOR.get());
                event.accept(Blocks.MAPLE_TRAPDOOR.get());
                event.accept(Blocks.MAPLE_BUTTON.get());
                event.accept(Blocks.MAPLE_PRESSURE_PLATE.get());
            } else if (tabKey.equals(tab("food_and_drinks"))) {
                event.accept(Items.CORN.get());
                event.accept(Items.ROAST_CORN.get());
                event.accept(Items.CORN_KERNEL.get());
                event.accept(Items.POPCORN.get());
            }
        });
    }

    @Override
    public void afterBlocksRegistered(Runnable action) {
        // 方块注册阶段结束后再执行；LOWEST 保证 DeferredRegister 自己的监听器先跑完。
        this.modEventBus.addListener(EventPriority.LOWEST, RegisterEvent.class, event -> {
            if (Registries.BLOCK.equals(event.getRegistryKey())) {
                action.run();
            }
        });
    }

    private static ResourceKey<CreativeModeTab> tab(String id) {
        return ResourceKey.create(BuiltInRegistries.CREATIVE_MODE_TAB.key(), Identifier.withDefaultNamespace(id));
    }
}
*///?}
