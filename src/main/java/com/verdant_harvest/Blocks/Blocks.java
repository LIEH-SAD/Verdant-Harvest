package com.verdant_harvest.Blocks;

import com.verdant_harvest.Blocks.Block.BlockCorn;
import com.verdant_harvest.Blocks.Block.BlockMapleButton;
import com.verdant_harvest.Blocks.Block.BlockMapleDoor;
import com.verdant_harvest.Blocks.Block.BlockMaplePressurePlate;
import com.verdant_harvest.Blocks.Block.BlockMapleSapling;
import com.verdant_harvest.Blocks.Block.BlockMapleStairs;
import com.verdant_harvest.Blocks.Block.BlockMapleTrapDoor;
import com.verdant_harvest.Blocks.Block.BlockPot;
import com.verdant_harvest.Blocks.Block.BlockTomato;
import com.verdant_harvest.platform.RegistryEntry;
import com.verdant_harvest.worldgen.MapleForests;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CeilingHangingSignBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.TintedParticleLeavesBlock;
import net.minecraft.world.level.block.WallHangingSignBlock;
import net.minecraft.world.level.block.WallSignBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;

import static com.verdant_harvest.mapping.IBlock.register;

public class Blocks {
    // 26.3 重命名了活塞推动行为的枚举值（DESTROY -> POPPED）。
    //? if <26.3 {
    private static final PushReaction PISTON_BEHAVIOUR = PushReaction.DESTROY;
    //?} else {
    /*private static final PushReaction PISTON_BEHAVIOUR = PushReaction.POPPED;
    *///?}

    public static final RegistryEntry<Block> CORN = register("corn_block", BlockCorn::new, BlockBehaviour.Properties.of().noCollision().sound(SoundType.CROP).randomTicks().instabreak(), false);
    public static final RegistryEntry<Block> TOMATO = register("tomato_block", BlockTomato::new, BlockBehaviour.Properties.of().noCollision().sound(SoundType.CROP).randomTicks().instabreak(), false);
    public static final RegistryEntry<Block> POT = register("pot", BlockPot::new, BlockBehaviour.Properties.of().strength(0.5F).sound(SoundType.STONE), true);
    public static final RegistryEntry<Block> MAPLE_LOG = register("maple_log", RotatedPillarBlock::new, logProperties(), true);
    public static final RegistryEntry<Block> MAPLE_WOOD = register("maple_wood", RotatedPillarBlock::new, logProperties(), true);
    public static final RegistryEntry<Block> STRIPPED_MAPLE_LOG = register("stripped_maple_log", RotatedPillarBlock::new, logProperties(), true);
    public static final RegistryEntry<Block> STRIPPED_MAPLE_WOOD = register("stripped_maple_wood", RotatedPillarBlock::new, logProperties(), true);

    public static final RegistryEntry<Block> MAPLE_PLANKS = register("maple_planks", Block::new, planksProperties(), true);

    // 楼梯的构造器需要“基准方块”的默认状态，所以枫木木板必须先注册。
    public static final RegistryEntry<Block> MAPLE_STAIRS = register("maple_stairs",
            properties -> new BlockMapleStairs(MAPLE_PLANKS.get().defaultBlockState(), properties), planksProperties(), true);
    public static final RegistryEntry<Block> MAPLE_SLAB = register("maple_slab", SlabBlock::new, planksProperties(), true);

    public static final RegistryEntry<Block> MAPLE_FENCE = register("maple_fence", FenceBlock::new, planksProperties(), true);
    public static final RegistryEntry<Block> MAPLE_FENCE_GATE = register("maple_fence_gate",
            properties -> new FenceGateBlock(ModWoodTypes.MAPLE, properties), planksProperties(), true);

    public static final RegistryEntry<Block> MAPLE_DOOR = register("maple_door",
            properties -> new BlockMapleDoor(ModWoodTypes.MAPLE_BLOCK_SET, properties), doorProperties(), false);
    public static final RegistryEntry<Block> MAPLE_TRAPDOOR = register("maple_trapdoor",
            properties -> new BlockMapleTrapDoor(ModWoodTypes.MAPLE_BLOCK_SET, properties), doorProperties(), true);

    public static final RegistryEntry<Block> MAPLE_BUTTON = register("maple_button",
            properties -> new BlockMapleButton(ModWoodTypes.MAPLE_BLOCK_SET, 30, properties), buttonProperties(), true);
    public static final RegistryEntry<Block> MAPLE_PRESSURE_PLATE = register("maple_pressure_plate",
            properties -> new BlockMaplePressurePlate(ModWoodTypes.MAPLE_BLOCK_SET, properties), buttonProperties(), true);

    public static final RegistryEntry<Block> MAPLE_SIGN = register("maple_sign",
            properties -> new StandingSignBlock(ModWoodTypes.MAPLE, properties), signProperties(), false);
    public static final RegistryEntry<Block> MAPLE_WALL_SIGN = register("maple_wall_sign",
            properties -> new WallSignBlock(ModWoodTypes.MAPLE, properties), signProperties(), false);
    public static final RegistryEntry<Block> MAPLE_HANGING_SIGN = register("maple_hanging_sign",
            properties -> new CeilingHangingSignBlock(ModWoodTypes.MAPLE, properties), hangingSignProperties(), false);
    public static final RegistryEntry<Block> MAPLE_WALL_HANGING_SIGN = register("maple_wall_hanging_sign",
            properties -> new WallHangingSignBlock(ModWoodTypes.MAPLE, properties), hangingSignProperties(), false);

    public static final RegistryEntry<Block> MAPLE_LEAVES = register("maple_leaves",
            properties -> new TintedParticleLeavesBlock(0.02F, properties), leavesProperties(), true);
    public static final RegistryEntry<Block> MAPLE_SAPLING = register("maple_sapling",
            properties -> new BlockMapleSapling(MapleForests.MAPLE_TREE_GROWER, properties), saplingProperties(), true);

    private static BlockBehaviour.Properties logProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.CRIMSON_STEM)
                .strength(2.0F)
                .sound(SoundType.WOOD)
                .ignitedByLava();
    }

    private static BlockBehaviour.Properties planksProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.CRIMSON_STEM)
                .strength(2.0F, 3.0F)
                .sound(SoundType.WOOD)
                .ignitedByLava();
    }

    private static BlockBehaviour.Properties doorProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.CRIMSON_STEM)
                .strength(3.0F)
                .sound(SoundType.WOOD)
                .noOcclusion()
                .ignitedByLava();
    }

    private static BlockBehaviour.Properties buttonProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.CRIMSON_STEM)
                .noCollision()
                .strength(0.5F)
                .sound(SoundType.WOOD)
                .ignitedByLava();
    }

    private static BlockBehaviour.Properties signProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.CRIMSON_STEM)
                .forceSolidOff()
                .noCollision()
                .strength(1.0F)
                .sound(SoundType.WOOD);
    }

    private static BlockBehaviour.Properties hangingSignProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.CRIMSON_STEM)
                .forceSolidOff()
                .noCollision()
                .strength(1.0F)
                .sound(SoundType.HANGING_SIGN);
    }

    private static BlockBehaviour.Properties leavesProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.PLANT)
                .strength(0.2F)
                .randomTicks()
                .sound(SoundType.GRASS)
                .noOcclusion()
                .isSuffocating((state, level, pos) -> false)
                //? if <26.3 {
                .isViewBlocking((state, level, pos) -> false)
                //?} else {
                /*.isViewBlocking((state, level, pos, box) -> false)
                *///?}
                .ignitedByLava()
                .pushReaction(PISTON_BEHAVIOUR);
    }

    private static BlockBehaviour.Properties saplingProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.PLANT)
                .noCollision()
                .randomTicks()
                .instabreak()
                .sound(SoundType.GRASS)
                .pushReaction(PISTON_BEHAVIOUR);
    }

    public static void init() {
    }
}
