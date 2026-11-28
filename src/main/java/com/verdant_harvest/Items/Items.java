package com.verdant_harvest.Items;

import com.verdant_harvest.Blocks.Blocks;
import com.verdant_harvest.platform.Platform;
import com.verdant_harvest.platform.RegistryEntry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.item.HangingSignItem;
import net.minecraft.world.item.Item;
//? if <26.3 {
import net.minecraft.world.item.SignItem;
//?} else {
/*import net.minecraft.core.Direction;
import net.minecraft.world.item.StandingAndWallBlockItem;
*///?}
import net.minecraft.world.level.block.Block;

import java.util.function.Function;

import static com.verdant_harvest.Init.LOGGER;
import static com.verdant_harvest.Init.MOD_ID;

public final class Items {
    //注册内容
    public static final RegistryEntry<Item> CORN = registerItem("corn", Item::new, new Item.Properties().food(new FoodProperties.Builder().nutrition(2).saturationModifier(0.3F).build()));
    public static final RegistryEntry<Item> ROAST_CORN = registerItem("roast_corn", Item::new, new Item.Properties().food(new FoodProperties.Builder().nutrition(4).saturationModifier(0.3F).build()));
    public static final RegistryEntry<Item> CORN_KERNEL = registerItem("corn_kernel", createBlockItemWithCustomItemName(Blocks.CORN), new Item.Properties().food(new FoodProperties.Builder().nutrition(1).saturationModifier(0.1F).build()));
    public static final RegistryEntry<Item> POPCORN = registerItem("popcorn", Item::new, new Item.Properties().food(new FoodProperties.Builder().nutrition(2).saturationModifier(0.1F).build()));
    public static final RegistryEntry<Item> MAPLE_DOOR = registerItem("maple_door", properties -> new DoubleHighBlockItem(Blocks.MAPLE_DOOR.get(), properties.useBlockDescriptionPrefix()), new Item.Properties());
    public static final RegistryEntry<Item> MAPLE_SIGN = registerItem("maple_sign",
            //? if <26.3 {
            properties -> new SignItem(Blocks.MAPLE_SIGN.get(), Blocks.MAPLE_WALL_SIGN.get(),
                    properties.useBlockDescriptionPrefix().stacksTo(16)),
            //?} else {
            /*properties -> new StandingAndWallBlockItem(Blocks.MAPLE_SIGN.get(), Blocks.MAPLE_WALL_SIGN.get(),
                    Direction.DOWN, properties.useBlockDescriptionPrefix().stacksTo(16)),
            *///?}
            new Item.Properties());
    public static final RegistryEntry<Item> MAPLE_HANGING_SIGN = registerItem("maple_hanging_sign", properties -> new HangingSignItem(Blocks.MAPLE_HANGING_SIGN.get(), Blocks.MAPLE_WALL_HANGING_SIGN.get(), properties.useBlockDescriptionPrefix().stacksTo(16)), new Item.Properties());

    //注册方法
    private static RegistryEntry<Item> registerItem(final String name, final Function<Item.Properties, Item> itemFactory, final Item.Properties properties) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(MOD_ID, name));

        return Platform.get().register(BuiltInRegistries.ITEM, key, () -> {
            Item item = itemFactory.apply(properties.setId(key));
            if (item instanceof BlockItem blockItem) {
                blockItem.registerBlocks(Item.BY_BLOCK, item);
            }
            return item;
        });
    }

    private static Function<Item.Properties, Item> createBlockItemWithCustomItemName(final RegistryEntry<Block> block) {
        return (p) -> new BlockItem(block.get(), p.useItemDescriptionPrefix());
    }

    public static void init() {
        LOGGER.info("Items have registering in {} ms", System.currentTimeMillis());
    }
}
