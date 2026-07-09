import csv
import json
import os
import re
import sys

TRATS_1_15 = "output/champions_1_15.csv"
S16_PATH = "raw/set_16.json"
S17_PATH = "raw/set_17.json"
OUTPUT_PATH = "output/trait_name_map.json"


def load_scraped_traits(paths):
    names = set()
    for p in paths:
        if not os.path.exists(p):
            continue
        with open(p) as f:
            data = json.load(f)
        for t in data.get("traits", []):
            names.add(t["trait"])
    return names


def load_csv_trait_keys(path):
    keys = set()
    with open(path) as f:
        for row in csv.DictReader(f):
            for t in row["traits"].split(";"):
                t = t.strip()
                if t:
                    keys.add(t)
    return keys


def normalize_key(s):
    """Lowercase, remove spaces/underscores/hyphens/& for comparison."""
    return re.sub(r"[\s_\-&]", "", s.lower())


# Manual overrides: CSV key → display name
MANUAL_MAP = {
    "8Bit": "8-Bit",
    "AnimaSquad": "Anima Squad",
    "BattleAcademia": "Battle Academia",
    "BattleBoss": "Battle Boss",
    "Behemoth": "Behemoth",
    "BigShot": "Big Shot",
    "BlackRose": "Black Rose",
    "Blaster": "Blaster",
    "Candyland": "Candyland",
    "Chem-Baron": "Chem-Baron",
    "ChemBaron": "Chem-Baron",
    "Corrupted": "Corrupted",
    "Dangerous": "Dangerous",
    "Deadeye": "Deadeye",
    "Dragonlord": "Dragonlord",
    "Dragonsoul": "Dragonsoul",
    "Druid": "Druid",
    "Dryad": "Dryad",
    "Duelist": "Duelist",
    "Elderwood": "Elderwood",
    "Elementalist": "Elementalist",
    "Enchanter": "Enchanter",
    "Enforcer": "Enforcer",
    "Executioner": "Executioner",
    "Exile": "Exile",
    "Faerie": "Faerie",
    "Fated": "Fated",
    "Fortune": "Fortune",
    "Ghostly": "Ghostly",
    "Gourmand": "Gourmand",
    "Heavenly": "Heavenly",
    "Honeymancy": "Honeymancy",
    "Honeytech": "Honeytech",
    "Infernal": "Infernal",
    "Inkshadow": "Inkshadow",
    "Innkeeper": "Innkeeper",
    "Jade": "Jade",
    "Jinxed": "Jinxed",
    "Lagoon": "Lagoon",
    "LaserCorps": "Laser Corps",
    "Lucky": "Lucky",
    "Mage": "Mage",
    "Mascot": "Mascot",
    "Mastermind": "Mastermind",
    "Mech": "Mech",
    "MechPilot": "Mech Pilot",
    "Mercenary": "Mercenary",
    "Mirage": "Mirage",
    "Mystic": "Mystic",
    "Nitro": "Nitro",
    "Oceania": "Oceania",
    "Pirate": "Pirate",
    "Porcelain": "Porcelain",
    "Preserver": "Preserver",
    "Prismatic": "Prismatic",
    "Pyro": "Pyro",
    "Rapidfire": "Rapidfire",
    "Reaper": "Reaper",
    "Rebel": "Rebel",
    "Reckoner": "Reckoner",
    "Recon": "Recon",
    "Recycler": "Recycler",
    "Redeemer": "Redeemer",
    "Reforge": "Reforge",
    "Regenerative": "Regenerative",
    "Rejuvenator": "Rejuvenator",
    "RekSai": "Rek'Sai",
    "Reroll": "Reroll",
    "Resolve": "Resolve",
    "Riftwalker": "Riftwalker",
    "Rising": "Rising",
    "Rogue": "Rogue",
    "Rotating": "Rotating",
    "Royal": "Royal",
    "Runic": "Runic",
    "Saboteur": "Saboteur",
    "Sage": "Sage",
    "Savant": "Savant",
    "Savior": "Savior",
    "Scalescorn": "Scalescorn",
    "Scavenger": "Scavenger",
    "Scholar": "Scholar",
    "Scrap": "Scrap",
    "Scryer": "Scryer",
    "Sentinel": "Sentinel",
    "ShadowIsles": "Shadow Isles",
    "Shapeshifter": "Shapeshifter",
    "Sharpshooter": "Sharpshooter",
    "Sniper": "Sniper",
    "Sorcerer": "Sorcerer",
    "SoulHarvest": "Soul Harvest",
    "Spellweaver": "Spellweaver",
    "Spirit": "Spirit",
    "Spite": "Spite",
    "Starcaller": "Starcaller",
    "Starfire": "Starfire",
    "Storyweaver": "Storyweaver",
    "Strategist": "Strategist",
    "Striker": "Striker",
    "SugarCraft": "Sugar Craft",
    "Summoner": "Summoner",
    "Supreme": "Supreme",
    "Sureshot": "Sureshot",
    "Syndicate": "Syndicate",
    "Tactician": "Tactician",
    "Tamer": "Tamer",
    "Techie": "Techie",
    "Tempest": "Tempest",
    "ThatsJazz": "That's Jazz",
    "The Boss": "The Boss",
    "TheBoss": "The Boss",
    "Thief": "Thief",
    "Thorn": "Thorn",
    "Thresh": "Thresh",
    "Titan": "Titan",
    "Tracker": "Tracker",
    "Trainer": "Trainer",
    "TraitTrait": "Trait",
    "Transformer": "Transformer",
    "Trench": "Trench",
    "Trickster": "Trickster",
    "TrueDamage": "True Damage",
    "Umbral": "Umbral",
    "Underdog": "Underdog",
    "Underworld": "Underworld",
    "Vanguard": "Vanguard",
    "Vanquisher": "Vanquisher",
    "Venom": "Venom",
    "Verdant": "Verdant",
    "Vex": "Vex",
    "Vigilante": "Vigilante",
    "Voidborn": "Voidborn",
    "Wanderer": "Wanderer",
    "Warhorse": "Warhorse",
    "Warlock": "Warlock",
    "Warlord": "Warlord",
    "Warrior": "Warrior",
    "Watcher": "Watcher",
    "Whisper": "Whisper",
    "Wild": "Wild",
    "Witch": "Witch",
    "Wrath": "Wrath",
    "Wyrm": "Wyrm",
    "YordleLord": "Yordle Lord",
    "Zaunite": "Zaunite",
    "Zenith": "Zenith",
}


def split_camel(s):
    """Split CamelCase into space-separated words."""
    # Handle acronyms: ADMIN → ADMIN (stay)
    if s.isupper() and len(s) <= 5:
        return s
    # Insert space before uppercase letters that follow lowercase
    result = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)
    # Insert space before uppercase letter that follows another uppercase and precedes a lowercase
    # e.g., "ADMINBulwark" → "ADMIN Bulwark", "PiltOver" → "Pilt Over"
    result = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", result)
    # Handle trailing numbers like "8Bit"
    result = re.sub(r"(?<=[a-zA-Z])(?=\d)", " ", result)
    result = re.sub(r"(?<=\d)(?=[a-zA-Z])", " ", result)
    return result.strip()


def build_mapping(csv_keys, scraped_names):
    scraped_norm = {}
    for n in scraped_names:
        key = normalize_key(n)
        scraped_norm[key] = n

    mapping = {}
    for key in sorted(csv_keys):
        # Manual override first
        if key in MANUAL_MAP:
            mapping[key] = MANUAL_MAP[key]
            continue

        norm = normalize_key(key)

        # Exact match with scraped name
        if norm in scraped_norm:
            mapping[key] = scraped_norm[norm]
            continue

        # Try splitting CamelCase and rechecking
        split = split_camel(key)
        if split != key:
            split_norm = normalize_key(split)
            if split_norm in scraped_norm:
                mapping[key] = scraped_norm[split_norm]
                continue
            mapping[key] = split
        else:
            mapping[key] = key

    return mapping


def main():
    print("Normalizing trait names...")

    scraped = load_scraped_traits([S16_PATH, S17_PATH])
    print(f"  Scraped trait names: {len(scraped)}")

    csv_keys = load_csv_trait_keys(TRATS_1_15)
    print(f"  CSV trait keys: {len(csv_keys)}")

    mapping = build_mapping(csv_keys, scraped)

    # Show some samples
    matched = sum(1 for k, v in mapping.items() if k != v)
    kept = sum(1 for k, v in mapping.items() if k == v)
    print(f"  Changed: {matched}, Kept: {kept}")

    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(mapping, f, indent=2)

    print(f"  Saved to {OUTPUT_PATH}")

    # Show examples
    changes = [(k, v) for k, v in sorted(mapping.items()) if k != v]
    if changes:
        print(f"\n  Sample changes ({len(changes)}):")
        for k, v in changes[:15]:
            print(f"    {k:25s} → {v}")
        if len(changes) > 15:
            print(f"    ... and {len(changes)-15} more")

    print("Done")


if __name__ == "__main__":
    main()
