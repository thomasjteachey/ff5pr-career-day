using System.Collections.Generic;
using HarmonyLib;
using PrKit;
using PrKit.Events;

namespace CareerDay
{
    // The world maps name every place from the start (the user, 2026-12-28): the map menu's list and the bright points on
    // both maps, where the remaster waits for the party's first visit. An open world's player has to know where to go. The
    // naming is the kit's (PrKit/MapPlaces.cs), which sets no story flag. Ids: the game's gps_point.csv
    // (tests/test_map_places.py holds them to the places meant here).
    static class CdMapPlaces
    {
        // the points with no way in: the Fire-Powered Ship at Crescent (worlds 1 and 3; a seed's is under Karnak's castle),
        // the Deserted Island (its scene is cut) and the third world's Guardian Tree (its forest has no entrance there)
        static readonly HashSet<int> Nowhere = new HashSet<int> { 29, 93, 62, 86, 87 };

        internal static void Apply(Harmony h)
        {
            MapPlaces.Named = point => SnesEventHost.Hosting ? !Nowhere.Contains(point) : (bool?)null;
            MapPlaces.Apply(h, "[cd]");
        }
    }
}
