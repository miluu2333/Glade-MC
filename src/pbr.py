"""LabPBR 1.3 synthesis. Texture data enters as local luminance, chroma and opacity guides.
Channels are computed for each material. Source colour data never enters the map archive."""

import io
import json
import re
from functools import lru_cache

import numpy as np
from PIL import Image


def png(im):
    buf = io.BytesIO()
    im.save(buf, "PNG", compress_level=6)
    return buf.getvalue()


def jsbytes(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf8")


def enc(a):
    return png(Image.fromarray(np.clip(np.rint(a), 0, 255).astype("uint8")))


# perceptual smoothness, f0, porosity or SSS, depth span, normal strength
param = {
    "rock": (67, 10, 29, 85, 0.52),
    "sand": (34, 9, 58, 61, 0.25),
    "soil": (42, 9, 49, 86, 0.39),
    "polished": (138, 11, 19, 58, 0.33),
    "wood": (81, 10, 24, 77, 0.42),
    "leaf": (76, 10, 139, 0, 0.2),
    "glass": (216, 11, 1, 9, 0.11),
    "fabric": (46, 9, 37, 39, 0.21),
    "ore": (64, 10, 33, 108, 0.55),
    "iron": (173, 230, 0, 75, 0.36),
    "gold": (191, 231, 0, 49, 0.31),
    "copper": (168, 234, 0, 54, 0.32),
    "oxidized": (107, 15, 12, 67, 0.38),
    "gem": (197, 42, 1, 55, 0.33),
    "obsidian": (159, 23, 7, 79, 0.4),
    "redstone": (137, 22, 0, 49, 0.33),
    "metal": (154, 18, 4, 54, 0.32),
    "clay": (65, 10, 34, 36, 0.23),
    "light": (104, 11, 6, 27, 0.20),
    "coal": (63, 15, 21, 50, 0.35),
    "hide": (82, 10, 22, 39, 0.25),
    "paper": (51, 9, 27, 0, 0.22),
    "water": (214, 5, 0, 0, 0.11),
    "item": (93, 10, 21, 0, 0.27),
    "soft": (47, 9, 84, 0, 0.14),
}


def match(s, rx):
    return re.search(rx, s) is not None


@lru_cache(2000)
def group(s):
    if match(
        s,
        r"(coal|iron|gold|lapis|diamond|emerald|copper|redstone|quartz|silver|zinc|lead|tin|osmium|uranium|nickel|ruby|sapphire|aluminum)_ore|/ores?/",
    ):
        return "ore"
    if match(
        s,
        r"glowstone|shroomlight|froglight|lantern|candle|torch|beacon|_bulb|lamp|end_rod|lava|magma|sea_pickle|soul_fire|fire_[0-9]|glow_lichen|furnace_front_on|smoker_front_on|jack_o_lantern|blaze_|/fire/|electric_light|redstone_lamp|campfire|glow_berr|lit_redstone|/light_",
    ):
        return "light"
    if match(s, r"/water_|water/(?!wheel)|/flowing_water|water_still"):
        return "water"
    if match(s, r"oxidized|weathered|exposed_copper|verdigris"):
        return "oxidized"
    if match(s, r"glass|_ice|/ice\.|/ice/|/slime|honey_block|potion|bottle|/ice\d|quartz_glass"):
        return "glass"
    if match(s, r"(?:^|/)(?:raw_)?gold(?:en)?[_.0-9]|/gold/|light_weighted|/bell_"):
        return "gold"
    if match(s, r"copper|bronze|brass_"):
        return "copper"
    if match(s, r"netherite|obsidian|crying_obsidian|end_portal_frame"):
        return "obsidian"
    if match(
        s,
        r"diamond|emerald|amethyst|lapis|prismarine_crystal|ender_pearl|ender_eye|heart_of_the_sea|ruby|sapphire",
    ):
        return "gem"
    if match(
        s,
        r"iron_|_iron|chain|anvil|rail\.|_rail|heavy_weighted|hopper|steel|zinc|nickel|aluminu|tin_block|silver_|/silver|cauldron|netherite|_metal|metal_|piston_top|minecart|/mace\.",
    ):
        return "iron"
    if match(
        s,
        r"electron|machin|/gear|_gear|cogwheel|_casing|/casing|industrial|/pipes|fluid_tank|axle|turbine|mechanical|_bearing|/wire|/wrench|clutch|alloy|/clock_|compass_|_motor|motor_|smithing_table|_engine|/engine|flint_and_steel|spyglass|_plate[./]|_nugget|/ingot",
    ):
        return "metal"
    if "redstone" in s:
        return "redstone"
    if match(s, r"leather|saddle|rabbit_hide|armadillo|/bundle|scute"):
        return "hide"
    if match(
        s,
        r"grass_block|mud_|/mud\.|dirt|gravel|_path\.|farmland|moss_block|rooted_|podzol|mycelium|netherrack|soul_soil",
    ):
        return "soil"
    if match(s, r"sand(?!stone)|_snow|/snow|concrete_powder|ash_block"):
        return "sand"
    if match(
        s,
        r"leaves|leav_|leaf|/grass|_grass|grass_|flower|bush|sapling|fern|_moss|vine|petal|lily|tulip|orchid|poppy|dandelion|crop|wheat|azalea|bamboo_stage|mushroom|roots|cactus|cane|carrot|potato|beetroot|stem_stage|fungus|kelp|spore_blossom|cornflower|allium|azure_bluet|daisy|peony|rose_bush|lilac|sunflower|/vegetation|pumpkin|melon|coral|/plant/|/flora/|/fruit/|/bamboo\d*\.|bamboo_leaf|hanging_root|_vines|/vine|/vine_|/crops/",
    ):
        return "leaf"
    if match(
        s,
        r"plank|_log|/log|_wood|/wood|bamboo|_stem|fence|door|trapdoor|bookshelf|barrel|beehive|crafting|chest|composter|ladder|note_block|jukebox|lectern|shelf|_sign|cartography|fletching|loom|button|_pp\.|scaffolding|_boat|_raft|/stick\.|/bow|crossbow|instrument|_board|/board|/shield_|/chair|/table|/cabinet|/drawer|_crate|furniture|/crate|stripped_|timber|_log/|_log\.",
    ):
        return "wood"
    if match(s, r"paper|_book|/book\.|/map\.|filled_map|/written_|/name_tag|/feather"):
        return "paper"
    if match(
        s,
        r"wool|carpet|sponge|_hay|hay_block|tnt|/bed/|bed_|web|/banner|/cloth|/curtain|_fabric|_rug|/carpet",
    ):
        return "fabric"
    if match(s, r"polished|quartz|calcite|smooth_|purpur|glazed_|prismarine|/marble|tile_floor|_tiles"):
        return "polished"
    if match(s, r"clay|terracotta|concrete|decorated_pot|pottery|/pot/|_pot\.|_pot/"):
        return "clay"
    if match(s, r"coal|charcoal|_debris"):
        return "coal"
    if match(s, r"/entity/|/armor/"):
        return "soft"
    if "/item/" in s:
        return "item"
    return "rock"


def blur(q):
    return (
        q * 4 + np.roll(q, 1, -1) + np.roll(q, -1, -1) + np.roll(q, 1, -2) + np.roll(q, -1, -2)
    ) * 0.125


def curve_plates(normals, mask, layer):
    """Bend each plate in its own UV rectangle, leaving neighbouring islands flat."""

    def face(x, y, w, h, slope_x, slope_y):
        u = np.linspace(-1, 1, w, dtype=np.float32)
        v = np.linspace(1, -1, h, dtype=np.float32)
        area = np.s_[:, y : y + h, x : x + w]
        # Soft crown at the centre, faster falloff along the rolled metal rim.
        for axis, tilt in enumerate((slope_x * u[None, :], slope_y * v[:, None])):
            channel = normals[area][..., axis]
            channel[:] = np.where(mask[area], channel + tilt, 128)

    if layer == 1:
        for x in (0, 8, 16, 24):
            face(x, 8, 8, 8, 27, 21)
        for x, w in ((16, 4), (20, 8), (28, 4), (32, 8)):
            face(x, 20, w, 10, 29, 17)
        for x in (40, 44, 48, 52):
            face(x, 20, 4, 5, 31, 28)
    for x in (0, 4, 8, 12):
        if layer == 1:
            face(x, 27, 4, 5, 23, 14)
        else:
            face(x, 20, 4, 12, 23, 12)


def carved_key(path):
    """A dye prefix selects a shade, never a light source. Keep real light_00 etc."""
    return re.sub(r"/light_(blue|gray)(?=_|\.)", r"/\1", path)


def pbr(name, im, animated=False, *, natural=False, grove=False, carved=False):
    w, h = im.size
    s = name.lower()
    if carved:
        s = carved_key(s)
    c = group(s)
    smooth, f0, por, depth, power = param[c]
    sprite = "/item/" in s
    entity = "/entity/" in s or "/armor/" in s
    frames = h // w if animated and h >= w and h % w == 0 else 1
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32).reshape((frames, h // frames, w, 4))
    m = arr[..., 3] > 24
    red, green, blue = [arr[..., i] for i in range(3)]
    l = red * 0.29 + green * 0.58 + blue * 0.13
    sat = np.maximum(np.maximum(red, green), blue) - np.minimum(np.minimum(red, green), blue)
    norm = np.maximum(m.sum((-1, -2), keepdims=True), 1)
    avg = (l * m).sum((-1, -2), keepdims=True) / norm
    l = np.where(m, l, avg).astype("f4")
    var = np.sqrt(((l - avg) ** 2 * m).sum((-1, -2), keepdims=True) / norm)
    val = np.clip((l - avg) / (var + 9.0), -1.75, 1.75)
    # Quantised relief at 1x pixel scale. Flashing ore and machinery do not breathe with the colour animation.
    v = val * 0.75 + 0.25 * blur(val)
    if frames > 1 and c not in ("light", "water", "leaf"):
        v = np.broadcast_to(v.mean(0, keepdims=True), val.shape).copy()
    height = 232 + v * depth * 0.35
    R = smooth + v * (14 if c not in ("glass", "leaf") else 5)
    G = np.full_like(v, f0)
    B = np.full_like(v, por)
    A = np.full_like(v, 255.0)

    def paint(mask, r, g, b):
        nonlocal R, G, B
        R = np.where(mask, r, R)
        G = np.where(mask, g, G)
        B = np.where(mask, b, B)

    def glow(mask, intensity):
        nonlocal A
        A = np.where(mask, np.clip(intensity, 1, 254), A)

    if c == "ore":
        if "coal" in s:
            gems = l < avg - 12
        elif "nether_gold" in s:
            gems = (green > 75) & (red > 120) & (red - blue > 38)
        elif "quartz" in s:
            gems = (l > 106) & (green > 75)
        elif "iron" in s:
            gems = (red - blue > 17) & (green - blue > 4)
        else:
            gems = sat > 25
        if frames > 1:
            gems = np.broadcast_to(gems.mean(0, keepdims=True) > 0.47, gems.shape)
        typ = next(
            (
                t
                for t in (
                    "gold",
                    "iron",
                    "copper",
                    "diamond",
                    "emerald",
                    "redstone",
                    "lapis",
                    "coal",
                    "quartz",
                )
                if t in s
            ),
            "generic",
        )
        reflect, metal = {
            "gold": (214, 231),
            "iron": (181, 230),
            "copper": (182, 234),
            "diamond": (220, 48),
            "emerald": (211, 35),
            "lapis": (146, 20),
            "coal": (91, 17),
            "redstone": (177, 23),
            "quartz": (162, 15),
        }.get(typ, (172, 25))
        paint(gems, reflect + v * 9, metal, 2)
        height = np.where(gems, 246 + v * 6, 189 + np.minimum(v, 1) * 29)
        if typ == "redstone":
            glow(gems & (red > 149), 22 + red * 0.11)
        if typ in ("diamond", "emerald"):
            glow(gems & (l > 145), 12 + (l - 145) * 0.17)
    elif c == "wood":
        seam = l < avg - np.maximum(12, var * 0.89)
        height = np.where(seam, 161 + v * 14, 234 + v * 17)
        if "log" in s or "_stem" in s:
            height = 210 + v * 36
        if any(
            t in s
            for t in (
                "bookshelf",
                "crafting_table",
                "chest",
                "barrel",
                "loom",
                "smithing",
                "_door",
                "trapped",
                "shield_",
            )
        ):
            paint((sat < 21) & (l > 92), 161 + v * 11, 230, 0)
            if "bookshelf" in s:
                paint(sat > 65, 75, 10, 15)
    elif c in ("iron", "gold", "copper", "metal", "gem", "oxidized", "obsidian"):
        height = 237 + v * 18
        if c == "obsidian":
            height = 216 + v * 26
        if "netherite" in s:
            paint(m, 159 + v * 17, 232, 0)
            paint((red > 135) & (green > 85) & (red - blue > 40), 182, 231, 0)
        if sprite and c in ("iron", "gold", "gem", "obsidian", "copper"):
            handle = (red > green * 1.12) & (green > blue * 1.18) & (l < 140)
            if c == "gold" or c == "copper":
                handle &= l < 87
            if not any(t in s for t in ["_ingot", "_nugget", "raw_"]):
                paint(handle, 76, 10, 23)
        if "crying_obsidian" in s:
            glow((blue > 98) & (blue > green * 1.55), blue * 0.54)
    elif c == "rock" or c == "polished":
        height = 218 + v * (25 if c == "rock" else 16)
        if match(s, r"brick|tile|cobble|tuff|deepslate|/stone[0-9]*\.|/stone_|/andesite|_stone/"):
            seam = val < -0.61
            height = np.where(seam, 145 + val * 14, 239 + v * 14)
            R = np.where(seam, smooth * 0.6, R)
        if match(s, r"blast_furnace|furnace|observer|dispenser|smoker|dropper|crafter|stonecutter"):
            paint((l > 125) & (sat < 22), 142 + v * 9, 18, 4)
            height = np.where(l < 54, 118, 233 + v * 12)
        if "sculk" in s:
            glow((green > 95) & (blue > 85) & (red < 99), green * 0.40)
    elif c == "redstone":
        glow((red > 121) & (sat > 46), np.minimum(110, red * 0.37))
    elif c == "light":
        if match(s, r"lantern|torch|campfire|furnace|smoker|jack_o_lantern|lamp|bulb|candle|^fire|fire_"):
            lit = (
                ((red > 154) & (red > blue * 1.39) & (green > 52))
                | ((blue > 145) & (green > 128) & (blue - red > 25))
                | (l > 220)
            )
            if "soul" in s:
                lit = ((green > 107) & (blue > 131) & (blue - red > 30)) | (l > 222)
            if "redstone" in s:
                lit = (red > 149) & (red > blue * 1.8)
            if (
                ("lamp" in s and "_on" not in s and "_lit" not in s)
                or ("bulb" in s and "_lit" not in s)
                or "_off" in s
                or ("candle" in s and "_lit" not in s)
            ):
                lit = m & False
            paint(lit, 137, 14, 72)
            glow(lit, 38 + l * 0.73)
            if "lantern" in s:
                paint((sat < 32) & (l < 135), 149, 230, 0)
        elif "lava" in s or "magma" in s:
            glow(red > 128, red * 0.78)
        else:
            glow((l > 106) | (sat > 70), 38 + l * 0.65)
        height = np.where(m, 231 + v * 13, 255)
    if c == "gem" and "amethyst" in s:
        glow((blue > 205) & (red > 163), 24)
    if any(
        t in s
        for t in (
            "glow_ink",
            "glow_item_frame",
            "glow_squid",
            "/conduit/",
            "end_crystal",
            "nether_star",
            "experience_bottle",
            "_eye",
            "enderman_eyes",
            "_eyes.png",
            "fire_charge",
        )
    ):
        glow((l > 140) | (green > 125) & (blue > 125), np.minimum(184, l * 0.53))
    if "/armor/" in s and any(x in s for x in ("diamond", "chainmail", "iron", "netherite", "gold")):
        height = 221 + v * 19
    # Treat worn armour as shaped plates. Preserve a wide range of roughness across materials.
    worn = bool(match(s, r"/models/armor/(gold|iron|diamond|netherite)_layer_[12]\.png$"))
    if worn:
        gloss, fresnel = {
            "gem": (215, 51),
            "gold": (221, 231),
            "iron": (183, 230),
            "obsidian": (189, 233),
        }[c]
        paint(m, gloss + np.clip(v, -1, 1) * 10, fresnel, 0)
    if c == "leaf" and "/glade/wheat_" in s:
        paint(m, 47, 9, 77)
    if c == "leaf" and "birch_leaves" in s:
        paint(m, 61, 9, 91)
    if sprite and "_sword" in s:
        y, x = np.indices(m.shape[-2:])
        grip = (x - y < -5) & (x + y >= 13)
        paint(grip, 64, 10, 31)
    if "redstone_lens" in s:
        paint(m, 172, 21, 2)
        if "lens_on" in s:
            glow(m, 45 + l * 0.57)
        else:
            A.fill(255)
    if "redstone_signal_" in s:
        paint(m, 109, 12, 0)
        glow(m & (l > 210), 32)
    if m.mean() < 0.975:
        edge = m & (
            (~np.roll(m, 1, -2)) | (~np.roll(m, -1, -2)) | (~np.roll(m, 1, -1)) | (~np.roll(m, -1, -1))
        )
        height = np.where(edge, 191 + v * 8, height)
    if (
        sprite
        or entity
        or c in ("leaf", "fabric", "glass", "water", "light", "paper", "item", "soft")
        or m.mean() < 0.8
    ):
        height = 223 + v * 25
        if m.mean() < 0.97:
            height = np.where(m, height, 187)
        if sprite:
            power = 0.49
        if entity:
            power = 0.33
        if worn:
            # Open UV edges must not cast a black bevel across the neighbouring face.
            height = np.where(m, 231 + v * 14, 223)
            power = 0.38
        pom = False
    else:
        pom = True
    if natural or grove:
        from optics import refine_surface

        height, power = refine_surface(s, c, arr, m, v, height, power, R, G, B, A)
    if grove:
        from surfaces import response

        height, power = response(s, arr, m, v, height, power, R, G, B, A)
    if carved:
        from workshop import component_response

        height, power = component_response(s, arr, m, v, height, power, R, G, B, A)
    zh = np.clip(height, 55, 255)
    dx = (np.roll(zh, -1, -1) - np.roll(zh, 1, -1)) / 110 * power
    dy = (np.roll(zh, -1, -2) - np.roll(zh, 1, -2)) / 110 * power
    # Normal vector in texture space, with tangent-space Y on the green channel.
    mag = 127.0 / np.sqrt(dx * dx + dy * dy + 1)
    N = np.empty_like(arr)
    S = np.empty_like(arr)
    N[..., 0] = np.where(m, 128 - dx * mag, 128)
    N[..., 1] = np.where(m, 128 - dy * mag, 128)
    N[..., 2] = np.where(m, np.clip(254 - 1.03 * np.maximum(0, blur(zh) - zh), 164, 255), 255)
    N[..., 3] = np.where(m, zh, 255) if pom else 255
    if worn and (w, h) == (64, 32):
        curve_plates(N, m, 1 if "_layer_1." in s else 2)
    if (natural or grove) and s.endswith("/entity/iron_golem/iron_golem.png"):
        from optics import roll_iron

        roll_iron(N, G)
    if (natural or grove) and sprite and "_sword" in s and (w, h) == (16, 16) and "/mb3d/" not in s:
        y, x = np.indices((h, w))
        blade = m & (x - y >= 0)
        slope = np.clip((x + y - 15.0) * 19, -32, 32)
        N[..., 0] = np.where(blade, 128 + slope, N[..., 0])
        N[..., 1] = np.where(blade, 128 - slope, N[..., 1])
    if grove:
        # The top of a crowned plate points up (LabPBR green < 128).
        if worn or s.endswith("/entity/iron_golem/iron_golem.png"):
            N[..., 1] = 256 - N[..., 1]
        if sprite and "_sword" in s and (w, h) == (16, 16) and "/mb3d/" not in s:
            N[..., 1] = np.where(blade, 128 + slope, N[..., 1])
    S[..., 0] = np.where(m, np.clip(R, 8, 251), 0)
    S[..., 1] = np.where(m, G, 10)
    S[..., 2] = np.where(m, B, 0)
    S[..., 3] = np.where(m, A, 255)
    return enc(N.reshape((h, w, 4))), enc(S.reshape((h, w, 4)))


def maps(name, im, anim=None, *, natural=False, grove=False, carved=False):
    key = name[:-4]
    outs = {}
    for pref, b in zip(("_n", "_s"), pbr(name, im, bool(anim and "animation" in anim), natural=natural, grove=grove, carved=carved)):
        p = key + pref + ".png"
        outs[p] = b
        if anim and "animation" in anim:
            outs[p + ".mcmeta"] = jsbytes({"animation": anim["animation"]})
    return outs


def goodpath(n):
    return bool(re.fullmatch("[a-z0-9./_-]+", n))
