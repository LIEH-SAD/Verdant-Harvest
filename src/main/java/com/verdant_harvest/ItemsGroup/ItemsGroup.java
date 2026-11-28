package com.verdant_harvest.ItemsGroup;

import com.verdant_harvest.Blocks.Blocks;
import com.verdant_harvest.Items.Items;
import com.verdant_harvest.platform.Platform;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;

import static com.verdant_harvest.Init.MOD_ID;

public class ItemsGroup {
    public static final ResourceKey<CreativeModeTab> SEED_TAB = ResourceKey.create(
            BuiltInRegistries.CREATIVE_MODE_TAB.key(), Identifier.fromNamespaceAndPath(MOD_ID, "material"));

    public static final ResourceKey<CreativeModeTab> VERDANT_HARVEST_FOOD_TAB = ResourceKey.create(
            BuiltInRegistries.CREATIVE_MODE_TAB.key(), Identifier.fromNamespaceAndPath(MOD_ID, "food"));

    public static final ResourceKey<CreativeModeTab> MAPLE_TAB = ResourceKey.create(
            BuiltInRegistries.CREATIVE_MODE_TAB.key(), Identifier.fromNamespaceAndPath(MOD_ID, "maple"));

    // 物品栏的构建方式因加载器而异（原版的 CreativeModeTab.Output 受访问控制），
    // 因此交由 IPlatform 构建（见 platform 包）。
    // 图标与内容都在回调里取句柄，等到物品栏真正展开时才需要物品已经注册完毕。
    public static final CreativeModeTab SEED = Platform.get().createCreativeModeTab(
            Component.translatable("itemGroup.verdant_harvest.seed"),
            () -> new ItemStack(Items.CORN.get()),
            output -> {
                output.accept(Items.CORN_KERNEL.get());
                output.accept(Blocks.POT.get());
            });

    public static final CreativeModeTab VERDANT_HARVEST_FOOD = Platform.get().createCreativeModeTab(
            Component.translatable("itemGroup.verdant_harvest.food"),
            () -> new ItemStack(Items.ROAST_CORN.get()),
            output -> {
                output.accept(Items.CORN.get());
                output.accept(Items.CORN_KERNEL.get());
                output.accept(Items.ROAST_CORN.get());
                output.accept(Items.POPCORN.get());
            });

    public static final CreativeModeTab MAPLE = Platform.get().createCreativeModeTab(
            Component.translatable("itemGroup.verdant_harvest.maple"),
            () -> new ItemStack(Blocks.MAPLE_SAPLING.get()),
            output -> {
                output.accept(Blocks.MAPLE_LOG.get());
                output.accept(Blocks.MAPLE_WOOD.get());
                output.accept(Blocks.STRIPPED_MAPLE_LOG.get());
                output.accept(Blocks.STRIPPED_MAPLE_WOOD.get());
                output.accept(Blocks.MAPLE_PLANKS.get());
                output.accept(Blocks.MAPLE_STAIRS.get());
                output.accept(Blocks.MAPLE_SLAB.get());
                output.accept(Blocks.MAPLE_FENCE.get());
                output.accept(Blocks.MAPLE_FENCE_GATE.get());
                output.accept(Items.MAPLE_DOOR.get());
                output.accept(Blocks.MAPLE_TRAPDOOR.get());
                output.accept(Blocks.MAPLE_BUTTON.get());
                output.accept(Blocks.MAPLE_PRESSURE_PLATE.get());
                output.accept(Items.MAPLE_SIGN.get());
                output.accept(Items.MAPLE_HANGING_SIGN.get());
                output.accept(Blocks.MAPLE_LEAVES.get());
                output.accept(Blocks.MAPLE_SAPLING.get());
            });

    public static void init(){
        Platform.get().registerInstance(BuiltInRegistries.CREATIVE_MODE_TAB, SEED_TAB, SEED);
        Platform.get().registerInstance(BuiltInRegistries.CREATIVE_MODE_TAB, VERDANT_HARVEST_FOOD_TAB, VERDANT_HARVEST_FOOD);
        Platform.get().registerInstance(BuiltInRegistries.CREATIVE_MODE_TAB, MAPLE_TAB, MAPLE);
    }
}
