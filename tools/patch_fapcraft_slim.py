#!/usr/bin/env python3
"""Patch Fapcraft 1.12.2 v1.1 source: only Jenny and Ellie, slim assets.

Usage: python3 patch_fapcraft_slim.py <fapcraft-src-dir>
"""
import fnmatch
import os
import sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "fapcraft-src")
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "trolmastercard", "sexmod")
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "sexmod")

MOD_ENTITIES = """package com.trolmastercard.sexmod.init;

import com.trolmastercard.sexmod.Main;
import com.trolmastercard.sexmod.entity.AllieEntity;
import com.trolmastercard.sexmod.entity.BeeEntity;
import com.trolmastercard.sexmod.entity.BiaEntity;
import com.trolmastercard.sexmod.entity.CharacterType;
import com.trolmastercard.sexmod.entity.CustomModelEntity;
import com.trolmastercard.sexmod.entity.EllieEntity;
import com.trolmastercard.sexmod.entity.EnergyBallEntity;
import com.trolmastercard.sexmod.entity.FriendlySlimeEntity;
import com.trolmastercard.sexmod.entity.GalathEntity;
import com.trolmastercard.sexmod.entity.GoblinEntity;
import com.trolmastercard.sexmod.entity.JennyEntity;
import com.trolmastercard.sexmod.entity.KoboldEggEntity;
import com.trolmastercard.sexmod.entity.KoboldEntity;
import com.trolmastercard.sexmod.entity.LunaEntity;
import com.trolmastercard.sexmod.entity.LunaHookEntity;
import com.trolmastercard.sexmod.entity.ManglelieEntity;
import com.trolmastercard.sexmod.entity.PlayerAllieEntity;
import com.trolmastercard.sexmod.entity.PlayerBeeEntity;
import com.trolmastercard.sexmod.entity.PlayerBiaEntity;
import com.trolmastercard.sexmod.entity.PlayerEllieEntity;
import com.trolmastercard.sexmod.entity.PlayerGalathEntity;
import com.trolmastercard.sexmod.entity.PlayerGoblinEntity;
import com.trolmastercard.sexmod.entity.PlayerJennyEntity;
import com.trolmastercard.sexmod.entity.PlayerKoboldEntity;
import com.trolmastercard.sexmod.entity.PlayerLunaEntity;
import com.trolmastercard.sexmod.entity.PlayerSlimeEntity;
import com.trolmastercard.sexmod.entity.PyrocinicalEntity;
import com.trolmastercard.sexmod.entity.SlimeGirlEntity;
import net.minecraft.entity.Entity;
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.fml.common.registry.EntityRegistry;

public class ModEntities {
   public static void registerEntities() {
      registerEntityWithEgg("jenny", JennyEntity.class, CharacterType.JENNY.npcID, 3286592, 12655237);
      registerEntityWithEgg("ellie", EllieEntity.class, CharacterType.ELLIE.npcID, 1447446, 9961472);
      registerEntity("slime", SlimeGirlEntity.class, CharacterType.SLIME.npcID);
      registerEntity("bia", BiaEntity.class, CharacterType.BIA.npcID);
      registerEntity("bee", BeeEntity.class, CharacterType.BEE.npcID);
      registerEntity("luna", LunaEntity.class, CharacterType.LUNA.npcID);
      registerEntity("allie", AllieEntity.class, CharacterType.ALLIE.npcID);
      registerEntity("kobold", KoboldEntity.class, CharacterType.KOBOLD.npcID);
      registerEntity("kobold_egg", KoboldEggEntity.class, 4674237);
      registerEntity("goblin", GoblinEntity.class, CharacterType.GOBLIN.npcID);
      registerEntity("galath", GalathEntity.class, CharacterType.GALATH.npcID);
      registerEntity("manglelie", ManglelieEntity.class, CharacterType.MANGLELIE.npcID);
      registerEntity("custom_model", CustomModelEntity.class, 6281823);
      registerPlayerEntity("player_jenny", PlayerJennyEntity.class, CharacterType.JENNY.playerID);
      registerPlayerEntity("player_ellie", PlayerEllieEntity.class, CharacterType.ELLIE.playerID);
      registerPlayerEntity("player_slime", PlayerSlimeEntity.class, CharacterType.SLIME.playerID);
      registerPlayerEntity("player_bia", PlayerBiaEntity.class, CharacterType.BIA.playerID);
      registerPlayerEntity("player_bee", PlayerBeeEntity.class, CharacterType.BEE.playerID);
      registerPlayerEntity("player_allie", PlayerAllieEntity.class, CharacterType.ALLIE.playerID);
      registerPlayerEntity("player_kobold", PlayerKoboldEntity.class, CharacterType.KOBOLD.playerID);
      registerPlayerEntity("player_goblin", PlayerGoblinEntity.class, CharacterType.GOBLIN.playerID);
      registerPlayerEntity("player_luna", PlayerLunaEntity.class, CharacterType.LUNA.playerID);
      registerPlayerEntity("player_galath", PlayerGalathEntity.class, CharacterType.GALATH.playerID);
      registerEntity("friendly_slime", FriendlySlimeEntity.class, 5548484);
      registerEntity("luna_hook", LunaHookEntity.class, 4768742);
      registerEntity("energy_ball", EnergyBallEntity.class, 2565153);
      registerEntity("pyrocinical", PyrocinicalEntity.class, 515153);
   }

   private static void registerPlayerEntity(String string, Class<? extends Entity> entityClass, int i) {
      EntityRegistry.registerModEntity(new ResourceLocation("sexmod:" + string), entityClass, string, i, Main.instance, 100, 1, false);
   }

   private static void registerEntityWithEgg(String string, Class<? extends Entity> entityClass, int i, int i4, int i5) {
      EntityRegistry.registerModEntity(new ResourceLocation("sexmod:" + string), entityClass, string, i, Main.instance, 50, 1, true, i4, i5);
   }

   private static void registerEntity(String string, Class<? extends Entity> entityClass, int i) {
      EntityRegistry.registerModEntity(new ResourceLocation("sexmod:" + string), entityClass, string, i, Main.instance, 50, 1, false);
   }
}
"""

BLOCKER = """package com.trolmastercard.sexmod.event;

import com.trolmastercard.sexmod.entity.EllieEntity;
import com.trolmastercard.sexmod.entity.GirlEntity;
import com.trolmastercard.sexmod.entity.JennyEntity;
import com.trolmastercard.sexmod.entity.KoboldEggEntity;
import com.trolmastercard.sexmod.entity.PlayerEllieEntity;
import com.trolmastercard.sexmod.entity.PlayerJennyEntity;
import net.minecraft.entity.Entity;
import net.minecraftforge.event.entity.EntityJoinWorldEvent;
import net.minecraftforge.fml.common.eventhandler.EventPriority;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;

// Only Jenny and Ellie are allowed in the world. All other characters are
// still registered (so old worlds and item code do not crash), but any
// attempt to add them to a world is canceled.
public class RemovedCharacterBlocker {
   @SubscribeEvent(
      priority = EventPriority.HIGHEST
   )
   public void onEntityJoinWorld(EntityJoinWorldEvent entityJoinWorldEvent) {
      Entity entity = entityJoinWorldEvent.getEntity();
      if (entity == null) {
         return;
      }
      if (entity instanceof JennyEntity || entity instanceof EllieEntity
            || entity instanceof PlayerJennyEntity || entity instanceof PlayerEllieEntity) {
         return;
      }
      if (entity instanceof GirlEntity || entity instanceof KoboldEggEntity) {
         entityJoinWorldEvent.setCanceled(true);
      }
   }
}
"""


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
    print("wrote", path)


def prune_keep(directory, keep_patterns):
    if not os.path.isdir(directory):
        return
    for root, _dirs, files in os.walk(directory):
        for name in files:
            rel = os.path.relpath(os.path.join(root, name), ASSETS).replace("\\", "/")
            if not any(fnmatch.fnmatch(rel, p) for p in keep_patterns):
                os.remove(os.path.join(root, name))
    for root, _dirs, _files in os.walk(directory, topdown=False):
        if not os.listdir(root):
            os.rmdir(root)


def main():
    write(os.path.join(JAVA, "init", "ModEntities.java"), MOD_ENTITIES)
    write(os.path.join(JAVA, "event", "RemovedCharacterBlocker.java"), BLOCKER)

    reg = os.path.join(JAVA, "init", "EventHandlerRegistrar.java")
    with open(reg, encoding="utf-8") as f:
        text = f.read()
    imp = "import com.trolmastercard.sexmod.event.RemovedCharacterBlocker;"
    if imp not in text:
        anchor = "import com.trolmastercard.sexmod.event.PlayerLoginHandler;"
        text = text.replace(anchor, anchor + "\n" + imp, 1)
    call = "MinecraftForge.EVENT_BUS.register(new RemovedCharacterBlocker());"
    if call not in text:
        anchor = "MinecraftForge.EVENT_BUS.register(new GirlDeathCleanup());"
        text = text.replace(anchor, anchor + "\n         " + call, 1)
    with open(reg, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("patched EventHandlerRegistrar.java")

    keep_geo = ["geo/jenny/*", "geo/ellie/*", "geo/cross.geo.json", "geo/allie/lamp.geo.json",
                "geo/kobold/staff.geo.json", "geo/kobold/koboldegg.geo.json", "geo/galath/galath_coin.geo.json"]
    keep_anim = ["animations/jenny/*", "animations/ellie/*", "animations/model.animation.json",
                 "animations/allie/lamp.animation.json", "animations/kobold/staff.animation.json",
                 "animations/kobold/egg.animation.json", "animations/galath/galath_coin.animation.json"]
    keep_tex = ["textures/entity/jenny/*", "textures/entity/ellie/*", "textures/entity/pyrocinical/*",
                "textures/entity/allie/lamp.png", "textures/entity/kobold/koboldegg.png",
                "textures/entity/kobold/staff.png"]
    keep_snd = ["sounds/girls/jenny/*", "sounds/girls/ellie/*"]

    for sub, keep in (("geo", keep_geo), ("animations", keep_anim),
                      ("textures/entity", keep_tex), ("sounds/girls", keep_snd)):
        base = os.path.join(ASSETS, sub)
        if not os.path.isdir(base):
            continue
        for name in os.listdir(base):
            p = os.path.join(base, name)
            if os.path.isdir(p):
                prune_keep(p, keep)
        for root, _dirs, files in os.walk(base):
            for name in files:
                rel = os.path.relpath(os.path.join(root, name), ASSETS).replace("\\", "/")
                if not any(fnmatch.fnmatch(rel, k) for k in keep):
                    os.remove(os.path.join(root, name))

    mp4 = os.path.join(ASSETS, "models", "spider.mp4")
    if os.path.exists(mp4):
        os.remove(mp4)
        print("removed spider.mp4")


if __name__ == "__main__":
    main()
