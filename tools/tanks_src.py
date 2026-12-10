#!/usr/bin/env python3
"""Source roster for the quiz. Run: python3 tools/tanks_src.py  -> writes data/tanks.json

Fields
  id       stable key
  name     display name (also the first accepted answer)
  aliases  extra accepted answers (matcher also normalises case, punctuation,
           roman numerals, 'Ausf/Mk/Mark', typos and variant suffixes)
  country  country of origin
  eras     W = WWII, C = Cold War, M = Modern
  groups   west / east / axis / asia / other
  cats     Wikimedia Commons category guesses (first one that exists is used)
  tell     one-line "how to recognise it" shown after each answer
  turret   False for turretless vehicles
"""
import json, pathlib

TANKS = []

def T(id, name, aliases, country, eras, groups, cats, tell, turret=True):
    TANKS.append(dict(id=id, name=name, aliases=aliases, country=country,
                      eras=list(eras), groups=groups.split(), cats=cats,
                      tell=tell, turret=turret))

# ----------------------------------------------------------------- WWII
T("panzer1", "Panzer I", ["Pz I", "PzKpfw I", "Panzerkampfwagen I", "Panzer 1", "Pz.Kpfw. I"],
  "Germany", "W", "axis", ["Panzerkampfwagen I", "Panzer I"],
  "Tiny two-man tank armed only with machine guns; no cannon.")
T("panzer2", "Panzer II", ["Pz II", "PzKpfw II", "Panzerkampfwagen II", "Panzer 2", "Pz.Kpfw. II"],
  "Germany", "W", "axis", ["Panzerkampfwagen II", "Panzer II"],
  "Light tank with a 20 mm autocannon and a small turret; thin, boxy hull.")
T("panzer3", "Panzer III", ["Pz III", "PzKpfw III", "Panzerkampfwagen III", "Panzer 3", "Pz.Kpfw. III"],
  "Germany", "W", "axis", ["Panzerkampfwagen III", "Panzer III"],
  "Boxy medium tank with six large road wheels - Panzer IV has eight small ones.")
T("panzer4", "Panzer IV", ["Pz IV", "PzKpfw IV", "Panzerkampfwagen IV", "Panzer 4", "Pz.Kpfw. IV", "Panzer IV Ausf H"],
  "Germany", "W", "axis", ["Panzerkampfwagen IV", "Panzer IV"],
  "Eight small road wheels in paired bogies; later models add side skirts and a long 75 mm gun.")
T("pz38t", "Panzer 38(t)", ["Pz 38t", "Pz.Kpfw. 38(t)", "LT vz. 38", "LT-38", "Skoda 38t", "Panzer 38t", "PzKpfw 38(t)"],
  "Czechoslovakia / Germany", "W", "axis", ["Panzerkampfwagen 38(t)", "Panzer 38(t)", "LT vz. 38"],
  "Small Czech-built tank with four large road wheels and a riveted hull.")
T("panther", "Panther", ["Panzer V", "Pz V", "PzKpfw V", "Panzerkampfwagen V", "Sd.Kfz. 171", "Panther tank", "Panzer 5"],
  "Germany", "W", "axis", ["Panzerkampfwagen V Panther", "Panzerkampfwagen V", "Panther tank", "Panzer V Panther"],
  "Sloped armour, long 75 mm gun, overlapping road wheels and a rounded mantlet.")
T("tiger1", "Tiger I", ["Tiger", "Tiger 1", "Panzer VI", "Pz VI", "PzKpfw VI", "Tiger E", "Tiger Ausf E", "Pz.Kpfw. VI Tiger"],
  "Germany", "W", "axis", ["Panzerkampfwagen VI Tiger I", "Tiger I"],
  "Slab-sided box hull and turret, near-vertical armour, 88 mm gun, overlapping wheels.")
T("tiger2", "Tiger II", ["King Tiger", "Konigstiger", "Königstiger", "Royal Tiger", "Tiger B", "Tiger 2", "Panzer VI Ausf B", "Kingtiger"],
  "Germany", "W", "axis", ["Panzerkampfwagen VI Tiger II", "Tiger II"],
  "Panther-style sloped hull with a huge, very long 88 mm gun and a big turret.")
T("t26", "T-26", ["T26", "T-26 tank"],
  "USSR", "W", "east", ["T-26"],
  "Soviet copy of the Vickers 6-ton: small light tank with leaf-sprung bogies.")
T("bt7", "BT-7", ["BT7", "BT-5", "BT 7", "BT tank"],
  "USSR", "W", "east", ["BT-7", "BT-5"],
  "Fast Christie-suspension tank: big road wheels, no return rollers, small turret.")
T("t34", "T-34", ["T34", "T-34/76", "T-34/85", "T-34-76", "T-34-85", "T34/85", "T34/76", "T 34"],
  "USSR", "WC", "east", ["T-34 tanks", "T-34-85", "T-34-76", "T-34"],
  "Sloped hull, five large road wheels with no return rollers; /85 has a larger turret.")
T("kv1", "KV-1", ["KV1", "Kliment Voroshilov", "KV 1", "KV-1S"],
  "USSR", "W", "east", ["KV-1"],
  "Heavy tank with a rounded turret and short 76 mm gun; six road wheels and return rollers.")
T("kv2", "KV-2", ["KV2", "KV 2"],
  "USSR", "W", "east", ["KV-2"],
  "KV-1 hull with a giant slab-sided box turret carrying a 152 mm howitzer.")
T("is2", "IS-2", ["IS2", "JS-2", "JS2", "Iosif Stalin 2", "Joseph Stalin 2", "IS 2", "Iosif Stalin"],
  "USSR", "W", "east", ["IS-2"],
  "Heavy tank with a long 122 mm gun with a double-baffle muzzle brake.")
T("m4", "M4 Sherman", ["Sherman", "M4", "M4A1", "M4A2", "M4A3", "M4A3E8", "M4A4", "Easy Eight", "Sherman tank"],
  "USA", "W", "west", ["M4 Sherman", "M4 Sherman by variant"],
  "Tall rounded hull with bogie suspension; the most numerous Allied tank of WWII.")
T("m26", "M26 Pershing", ["Pershing", "M26", "M26 Pershing tank"],
  "USA", "WC", "west", ["M26 Pershing"],
  "Low, wide tank with a long 90 mm gun and a muzzle brake.")
T("m3lee", "M3 Lee", ["Lee", "M3 Grant", "Grant", "General Lee", "M3 Lee/Grant"],
  "USA", "W", "west", ["M3 Lee", "M3 Medium Tank"],
  "Tall tank with a hull-mounted 75 mm in a sponson plus a small turret on top.")
T("m3stuart", "M3 Stuart", ["Stuart", "M5 Stuart", "Honey", "M3A1 Stuart", "M5"],
  "USA", "W", "west", ["M3 Stuart", "M3 Light Tank", "M5 Stuart"],
  "Small light tank with a 37 mm gun and a compact boxy turret.")
T("m24", "M24 Chaffee", ["Chaffee", "M24", "M24 Chaffee tank"],
  "USA", "WC", "west", ["M24 Chaffee"],
  "Light tank with a 75 mm gun, low turret and wide tracks.")
T("churchill", "Churchill", ["Churchill tank", "A22", "Infantry Tank Mk IV", "Churchill Crocodile", "Churchill AVRE"],
  "UK", "W", "west", ["Churchill tank", "Churchill Tank"],
  "Slab-sided hull with track runs wrapped over the whole top of the hull.")
T("cromwell", "Cromwell", ["Cromwell tank", "A27M", "Cruiser Tank Mk VIII", "Cromwell Mk IV"],
  "UK", "W", "west", ["Cromwell tank", "Cromwell Tank", "Cromwell (tank)"],
  "Fast cruiser: five large road wheels, boxy turret with a 75 mm gun.")
T("comet", "Comet", ["Comet tank", "A34", "Cruiser Tank Comet", "Comet I"],
  "UK", "WC", "west", ["Comet tank", "Comet (tank)", "Comet Tank"],
  "Cromwell-lineage with a larger welded turret and a long 77 mm gun.")
T("matilda", "Matilda II", ["Matilda", "Matilda 2", "A12", "Infantry Tank Mk II", "Matilda Mk II"],
  "UK", "W", "west", ["Matilda II", "Matilda Tank"],
  "Slow, thickly armoured infantry tank with small wheels covered by a skirt.")
T("valentine", "Valentine", ["Valentine tank", "Infantry Tank Mk III", "Valentine Mk III"],
  "UK", "W", "west", ["Valentine tank", "Valentine Tank"],
  "Small, short infantry tank with a boxy turret and many small wheels.")
T("crusader", "Crusader", ["Crusader tank", "Cruiser Mk VI", "Crusader Mk III", "A15"],
  "UK", "W", "west", ["Crusader tank", "Crusader Tank", "Crusader (tank)"],
  "Long, low cruiser tank with five large road wheels and a sloped turret.")
T("charb1", "Char B1", ["Char B1 bis", "B1 bis", "B1", "Char B1-bis"],
  "France", "W", "west", ["Char B1", "Char B1 bis"],
  "French heavy: a 75 mm in the hull front plus a 47 mm turret; tracks wrap the sides.")
T("s35", "SOMUA S35", ["S35", "Somua", "Somua S-35", "SOMUA S 35"],
  "France", "W", "west", ["SOMUA S35", "Somua S35"],
  "Smooth cast-hull French cavalry tank with a cupola on a small turret.")
T("chiha", "Type 97 Chi-Ha", ["Chi-Ha", "Chiha", "Type 97", "Type 97 Chi Ha", "Shinhoto Chi-Ha", "Chi Ha"],
  "Japan", "W", "axis asia", ["Type 97 Chi-Ha"],
  "Japanese medium tank: riveted hull, rounded turret with a short gun.")
T("hago", "Type 95 Ha-Go", ["Ha-Go", "Hago", "Type 95", "Type 95 Ha Go", "Ha Go"],
  "Japan", "W", "axis asia", ["Type 95 Ha-Go"],
  "Small Japanese light tank with a round turret and a riveted hull.")

# ----------------------------------------------------------- Cold War
T("m41", "M41 Walker Bulldog", ["Walker Bulldog", "M41", "M41 Bulldog", "Bulldog"],
  "USA", "C", "west", ["M41 Walker Bulldog"],
  "Light tank with a tall angular turret and a 76 mm gun.")
T("m47", "M47 Patton", ["M47", "Patton M47", "M47 Patton tank"],
  "USA", "C", "west", ["M47 Patton"],
  "Round cast turret with a 90 mm gun and a bow machine-gunner position.")
T("m48", "M48 Patton", ["M48", "Patton M48", "M48 Patton tank", "M48A3", "M48A5"],
  "USA", "C", "west", ["M48 Patton"],
  "Smooth, rounded turret and hull; looks like a smoothed-out M47.")
T("m60", "M60 Patton", ["M60", "Patton M60", "M60A1", "M60A3", "M60 tank", "M60 Patton tank"],
  "USA", "C", "west", ["M60 Patton"],
  "Longer, flatter hull with a pointed front and a rounded turret; 105 mm gun.")
T("m551", "M551 Sheridan", ["Sheridan", "M551", "M551 Sheridan tank"],
  "USA", "C", "west", ["M551 Sheridan"],
  "Light airborne tank with a short, wide 152 mm gun-launcher.")
T("t54", "T-54", ["T54", "T 54", "T-54 tank"],
  "USSR", "C", "east", ["T-54"],
  "Domed turret and 100 mm gun; very close to T-55 - T-54 has a loader's AA machine gun.")
T("t55", "T-55", ["T55", "T 55", "T-55 tank", "T-55A", "T-55AM"],
  "USSR", "C", "east", ["T-55"],
  "Domed turret and 100 mm gun; nearly identical to T-54 but no loader's AA gun mount.")
T("t62", "T-62", ["T62", "T 62", "T-62 tank"],
  "USSR", "C", "east", ["T-62"],
  "Long 115 mm smoothbore gun; the gap between road wheels moves back compared with the T-54/55.")
T("t64", "T-64", ["T64", "T 64", "T-64 tank", "T-64B", "T-64BV"],
  "USSR", "C", "east", ["T-64"],
  "Six small road wheels, no return rollers, and a low turret with a 125 mm gun.")
T("t72", "T-72", ["T72", "T 72", "T-72 tank", "T-72B", "T-72B3", "T-72M1", "T-72 Ural"],
  "USSR", "CM", "east", ["T-72"],
  "Six road wheels with three return rollers; low rounded turret with a 125 mm gun.")
T("t80", "T-80", ["T80", "T 80", "T-80 tank", "T-80B", "T-80U", "T-80BV", "T-80BVM"],
  "USSR", "CM", "east", ["T-80"],
  "Like a T-64/T-72 but with larger rubber-rimmed road wheels; gas-turbine engine.")
T("is3", "IS-3", ["IS3", "JS-3", "JS3", "IS 3", "Iosif Stalin 3"],
  "USSR", "C", "east", ["IS-3"],
  "Pointed 'pike-nose' hull front and a low, flat turret shaped like a frying pan.")
T("t10", "T-10", ["T10", "IS-8", "JS-8", "T 10", "T-10M"],
  "USSR", "C", "east", ["T-10"],
  "Heavy tank like a long IS-3 with seven road wheels and a fume extractor on the 122 mm gun.")
T("pt76", "PT-76", ["PT76", "PT 76", "PT-76 tank"],
  "USSR", "C", "east", ["PT-76"],
  "Amphibious light tank with a boat-shaped hull and a small round turret.")
T("type59", "Type 59", ["Type59", "Type 59 tank", "Type 69", "Type 79", "ZTZ-59", "ZTZ59", "WZ-120"],
  "China", "C", "east asia", ["Type 59 tank", "Type 59"],
  "Chinese copy of the T-54: nearly identical to a Soviet T-54/55.")
T("centurion", "Centurion", ["Centurion tank", "A41", "Centurion Mk 3", "Sho't", "Shot", "Centurion Mk 5"],
  "UK", "C", "west", ["Centurion tank", "Centurion Tank"],
  "Six road wheels in three pairs with big gaps and a low, flat turret.")
T("chieftain", "Chieftain", ["Chieftain tank", "FV4201", "Chieftain Mk 5", "Chieftain Mk 3"],
  "UK", "C", "west", ["Chieftain tank", "Chieftain Tank", "Chieftain (tank)"],
  "Very low hull, sloped glacis and a long 120 mm gun in a pointed cast turret.")
T("conqueror", "Conqueror", ["Conqueror tank", "FV214", "FV 214", "Heavy Gun Tank Conqueror"],
  "UK", "C", "west", ["Conqueror tank", "Conqueror Tank", "FV214 Conqueror"],
  "British heavy tank with a massive turret and a 120 mm gun.")
T("challenger1", "Challenger 1", ["Challenger I", "Challenger", "FV4030/4", "Challenger Mk 1"],
  "UK", "C", "west", ["Challenger 1", "Challenger 1 tank"],
  "Chieftain descendant with Chobham armour: flat, slab-sided turret.")
T("leopard1", "Leopard 1", ["Leopard I", "Leopard 1A5", "Leopard 1A1", "Leopard1", "Leopard 1A4", "Leo 1"],
  "Germany", "C", "west", ["Leopard 1"],
  "Low, long and sleek with a rounded cast turret and a 105 mm gun.")
T("leopard2", "Leopard 2", ["Leopard II", "Leopard2", "Leopard 2A4", "Leopard 2A5", "Leopard 2A6", "Leopard 2A7", "Leo 2", "Leopard 2A8"],
  "Germany", "CM", "west", ["Leopard 2"],
  "Angular, flat-faced turret with a 120 mm smoothbore; seven road wheels.")
T("amx30", "AMX-30", ["AMX30", "AMX 30", "AMX-30B", "AMX-30B2"],
  "France", "C", "west", ["AMX-30"],
  "French MBT with a rounded, low cast turret and a 105 mm gun.")
T("amx13", "AMX-13", ["AMX13", "AMX 13", "AMX-13/75", "AMX-13/90"],
  "France", "C", "west", ["AMX-13"],
  "Light tank with an oscillating turret mounted towards the rear.")
T("strv103", "Strv 103", ["S-tank", "S tank", "Stridsvagn 103", "Strv103", "S-Tank", "Strv 103 S-tank", "Stridsvagn 103 S-tank"],
  "Sweden", "C", "other", ["Strv 103", "Stridsvagn 103"],
  "No turret at all: the 105 mm gun is fixed in the hull and aimed by steering the tank.",
  turret=False)
T("merkava", "Merkava", ["Merkava Mk 1", "Merkava Mk 2", "Merkava Mk 3", "Merkava Mk 4", "Merkava Mk IV", "Merkava IV", "Merkava 4"],
  "Israel", "CM", "other", ["Merkava"],
  "Engine at the front, long hull and a sloped angular turret with a rear door.")
T("m1", "M1 Abrams", ["Abrams", "M1", "M1A1", "M1A2", "M1A1 Abrams", "M1A2 Abrams", "M1A2 SEP", "M1A2 SEPv3", "Abrams tank"],
  "USA", "CM", "west", ["M1 Abrams", "M1A1 Abrams", "M1A2 Abrams"],
  "Wide, flat, slab-sided turret and a low hull; gas-turbine exhaust grilles at the rear.")
T("type61", "Type 61", ["Type61", "Type 61 tank", "Type-61"],
  "Japan", "C", "asia", ["Type 61"],
  "Japanese post-war tank with a rounded turret and a 90 mm gun, M47-like.")
T("type74", "Type 74", ["Type74", "Type 74 tank", "Type-74", "Nana-yon"],
  "Japan", "C", "asia", ["Type 74"],
  "Japanese tank with a flat wedge-like turret and 105 mm gun; hydropneumatic suspension.")

# ----------------------------------------------------------- Modern
T("challenger2", "Challenger 2", ["Challenger II", "Challenger2", "FV4034", "Challenger Mk 2", "CR2"],
  "UK", "M", "west", ["Challenger 2", "Challenger 2 tank"],
  "Rounded, bulky turret with a 120 mm rifled gun.")
T("leclerc", "Leclerc", ["AMX-56", "AMX 56", "AMX-56 Leclerc", "Leclerc tank"],
  "France", "M", "west", ["Leclerc", "AMX-56 Leclerc"],
  "Sleek, low turret and a flat hull; autoloader means a 3-man crew.")
T("t90", "T-90", ["T90", "T 90", "T-90A", "T-90M", "T-90S", "T-90MS", "T-90 Vladimir"],
  "Russia", "M", "east", ["T-90"],
  "T-72 lineage with a welded turret, often covered in ERA bricks.")
T("t14", "T-14 Armata", ["T14", "Armata", "T-14", "T 14", "T-14 tank"],
  "Russia", "M", "east", ["T-14 Armata", "T-14"],
  "Unmanned turret with a low flat profile; crew sits in an armoured capsule in the hull.")
T("k1", "K1", ["K1A1", "K1A2", "Type 88", "K1 88-Tank", "ROK K1", "K1 tank"],
  "South Korea", "CM", "asia west", ["K1 (tank)", "K1 88-Tank", "K1A1"],
  "Korean MBT with a Leopard 1-like turret and sloped hull.")
T("k2", "K2 Black Panther", ["K2", "Black Panther", "K2 Black Panther", "K2PL"],
  "South Korea", "M", "asia west", ["K2 Black Panther", "K2 tank"],
  "Wedge-shaped, angular turret with a long 120 mm L55 gun.")
T("type10", "Type 10", ["Type10", "Type 10 tank", "Hito-maru", "Hitomaru", "Type-10", "10式"],
  "Japan", "M", "asia", ["Type 10 (tank)", "Type 10"],
  "Compact Japanese MBT with a sharp angular turret and modular armour.")
T("type90", "Type 90", ["Type90", "Type 90 tank", "Kyu-maru", "Kyumaru", "Type-90"],
  "Japan", "C", "asia", ["Type 90"],
  "Japanese tank with a boxy turret and 120 mm gun; autoloader.")
T("type99", "Type 99", ["Type99", "ZTZ-99", "ZTZ99", "ZTZ-99A", "Type 99A", "Type 99 tank"],
  "China", "M", "east asia", ["Type 99", "ZTZ-99"],
  "Chinese MBT with a sharp wedge-shaped turret; looks like a T-90 crossed with a Leopard 2.")
T("type96", "Type 96", ["Type96", "ZTZ-96", "ZTZ96", "Type 96A", "Type 96 tank", "ZTZ-96A", "ZTZ-96B"],
  "China", "M", "east asia", ["Type 96", "ZTZ-96"],
  "Chinese tank based on the T-72, with a more angular turret.")
T("type15", "Type 15", ["Type15", "ZTQ-15", "ZTQ15", "Type 15 light tank", "ZTQ-15 Black Panther"],
  "China", "M", "east asia", ["Type 15 tank", "ZTQ-15"],
  "Chinese light tank with a flat angular turret and a 105 mm gun.")
T("vt4", "VT-4", ["VT4", "MBT-3000", "MBT 3000", "VT-4 tank"],
  "China", "M", "east asia", ["VT-4", "MBT-3000"],
  "Export Chinese MBT with a Type 99-like angular turret.")
T("ariete", "C1 Ariete", ["Ariete", "C1", "Ariete tank", "OF-40", "C1 Ariete tank"],
  "Italy", "M", "west", ["C1 Ariete", "Ariete"],
  "Italian MBT with a boxy, flat turret and a 120 mm smoothbore.")
T("arjun", "Arjun", ["Arjun Mk 1", "Arjun MBT", "Arjun tank", "Arjun Mk1", "Arjun Mk 1A"],
  "India", "M", "asia", ["Arjun tank", "Arjun (tank)", "Arjun MBT"],
  "Indian MBT with a 120 mm rifled gun; bulky turret and wide hull.")
T("altay", "Altay", ["Altay tank", "Altay MBT", "Altai"],
  "Turkey", "M", "other west", ["Altay (tank)", "Altay tank", "Altay"],
  "Turkish MBT with a K2-inspired hull and a sharp angular turret.")
T("oplot", "T-84 Oplot", ["Oplot", "T-84", "T84", "Oplot-M", "T-84 Oplot-M", "Oplot M", "T 84"],
  "Ukraine", "M", "east", ["T-84 Oplot", "T-84", "Oplot-M"],
  "Ukrainian T-80-based tank with a welded turret.")
T("alkhalid", "Al-Khalid", ["Al Khalid", "AlKhalid", "MBT-2000", "Al-Khalid tank", "Khalid", "Al-Khalid-1", "Al Khalid MBT"],
  "Pakistan / China", "M", "asia other", ["Al-Khalid", "MBT-2000", "Al-Khalid tank"],
  "Pakistani MBT derived from the Chinese Type 90-II; a 125 mm gun.")
T("pt91", "PT-91 Twardy", ["PT-91", "PT91", "Twardy", "PT-91 tank", "PT 91", "PT-91M"],
  "Poland", "CM", "east other", ["PT-91 Twardy", "PT-91"],
  "Polish upgrade of the T-72 with Erawa reactive armour tiles.")

# Vehicle class: light / medium / heavy / mbt (tanks), td, spg, spaa, ifv, apc
CLS = {}
for _c, _ids in {
    "light": "panzer1 panzer2 pz38t t26 bt7 m3stuart m24 hago m41 m551 pt76 amx13 type15",
    "medium": "panzer3 panzer4 panther t34 m4 m3lee cromwell comet crusader chiha s35 valentine matilda",
    "heavy": "tiger1 tiger2 kv1 kv2 is2 is3 t10 churchill charb1 conqueror m26",
}.items():
    for _i in _ids.split():
        CLS[_i] = _c
for _t in TANKS:
    _t["cls"] = CLS.get(_t["id"], "mbt")

# Look-alike sets: groups of tanks that are easy to confuse
LOOKALIKES = [
    ("la_t5455", "T-54 / T-55 / T-62 / Type 59", ["t54", "t55", "t62", "type59"]),
    ("la_t72", "T-64 / T-72 / T-80 / T-90 / T-84", ["t64", "t72", "t80", "t90", "oplot"]),
    ("la_panzers", "Panzer II / III / IV / 38(t)", ["panzer2", "panzer3", "panzer4", "pz38t", "panzer1"]),
    ("la_big_cats", "Tiger I / Tiger II / Panther", ["tiger1", "tiger2", "panther"]),
    ("la_sherman", "Sherman / Lee / Stuart / Chaffee", ["m4", "m3lee", "m3stuart", "m24"]),
    ("la_soviet_heavy", "Soviet heavies: KV-1 / KV-2 / IS-2 / IS-3 / T-10", ["kv1", "kv2", "is2", "is3", "t10"]),
    ("la_british_infantry", "British WWII: Churchill / Matilda / Valentine", ["churchill", "matilda", "valentine"]),
    ("la_british_cruiser", "British cruisers: Cromwell / Comet / Crusader", ["cromwell", "comet", "crusader"]),
    ("la_patton", "Pattons: M26 / M47 / M48 / M60", ["m26", "m47", "m48", "m60"]),
    ("la_mid_ww2", "WWII mediums: T-34 / Sherman / Panzer IV / Cromwell", ["t34", "m4", "panzer4", "cromwell"]),
    ("la_british_cw", "British Cold War: Centurion / Chieftain / Conqueror / Challenger 1", ["centurion", "chieftain", "conqueror", "challenger1"]),
    ("la_nato_modern", "NATO MBTs: Abrams / Leopard 2 / Challenger 2 / Leclerc / Ariete", ["m1", "leopard2", "challenger2", "leclerc", "ariete"]),
    ("la_asia_modern", "Asia-Pacific MBTs: Type 10 / Type 90 / K1 / K2 / Type 99", ["type10", "type90", "k1", "k2", "type99"]),
    ("la_70s", "1960s-70s Western MBTs: Leopard 1 / AMX-30 / M60 / Type 74 / Centurion", ["leopard1", "amx30", "m60", "type74", "centurion"]),
    ("la_light_cw", "Light tanks: PT-76 / M551 / AMX-13 / M41 / M24", ["pt76", "m551", "amx13", "m41", "m24"]),
    ("la_japan", "Japanese tanks: Chi-Ha / Ha-Go / Type 61 / Type 74 / Type 90 / Type 10", ["chiha", "hago", "type61", "type74", "type90", "type10"]),
    ("la_chinese", "Chinese tanks: Type 59 / Type 96 / Type 99 / Type 15 / VT-4", ["type59", "type96", "type99", "type15", "vt4"]),
    ("la_french", "French tanks: Char B1 / S35 / AMX-13 / AMX-30 / Leclerc", ["charb1", "s35", "amx13", "amx30", "leclerc"]),
    ("la_t72_family", "T-72 family: T-72 / T-90 / PT-91 / Type 96", ["t72", "t90", "pt91", "type96"]),
    ("la_ww2_soviet", "WWII Soviet: T-26 / BT-7 / T-34 / KV-1 / IS-2", ["t26", "bt7", "t34", "kv1", "is2"]),
]

if __name__ == "__main__":
    ids = {t["id"] for t in TANKS}
    for lid, _, members in LOOKALIKES:
        for m in members:
            assert m in ids, (lid, m)
    out = pathlib.Path(__file__).resolve().parent.parent / "data" / "tanks.json"
    out.write_text(json.dumps({
        "tanks": TANKS,
        "lookalikes": [dict(id=i, name=n, members=m) for i, n, m in LOOKALIKES],
    }, ensure_ascii=False, indent=1))
    print(len(TANKS), "tanks ->", out)
