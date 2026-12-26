using BepInEx.Configuration;
using HarmonyLib;
using PrKit;
using PrKit.Ff5;

namespace CareerDay
{
    // The comforts Career Day adds to the SNES game that the remaster lacks (the kit's KeepEquipment and WorldTravel), with
    // Career Day's own numbers. The rest the remaster has: L/R changes the character and turns pages in every menu, everyone
    // can run in towns and dungeons, and encounters can be switched off (docs/ff5-career-day-scope.md, "Menus and comforts").
    static class CdComfort
    {
        // Equipment Career Day's Optimal never puts on (the website's ff5_optimize patch, its list at $C2FA65), by the
        // remaster's content ids. Its seventh, the cursed shield $CE, isn't in the remaster.
        const int Excalipoor = 85, BloodSword = 90, LilithRod = 132, Thornlet = 212, BoneMail = 225, CursedRing = 259;

        internal static void Apply(Harmony h, ConfigFile config)
        {
            // the website's ff5_reequip patch: "as is" in place of "empty", and an ability change never strips anyone
            KeepEquipment.Apply(h, new ReequipTexts(), new[] { Excalipoor, BloodSword, LilithRod, Thornlet, BoneMail, CursedRing });
            // walk_speed.asm and AirshipSlowDownHook: on the world map B runs at twice the walk, vehicles go twice their
            // old speed ($04 -> $08, the airship $10 -> $20), and B slows them to $02 (the airship $04)
            if (config.Bind("Travel", "WorldMapSpeeds", true,
                    "Career Day's speeds on the world map: the dash button runs, vehicles go twice as fast and slow down while it is held.").Value)
                WorldTravel.Apply(h, new WorldTravelRules { FootRun = 2, Vehicle = 2, VehicleSlow = 0.5f, AirshipSlow = 0.25f });
        }
    }
}
