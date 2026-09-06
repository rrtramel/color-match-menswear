# Color dictionary — single source of truth

`scripts/swatch.py` parses the TABLE below (rows starting with `|`). The
everyday→retail map and rules are for the agent's reading. Keep the table's
column count exact: `Name | Family | Hex | Looks like | Pairs with | Avoid with | Sold as`.

## Everyday → retail map (say this in the store)


| You say | It's called on the tag | Family |
|---|---|---|
| Black | Charcoal, graphite | Grey / Neutral |
| White | Off-white, ivory, ecru, cream | Neutral |
| Grey | Charcoal, heather grey, slate, stone, greige | Grey |
| Grey-green | Stone, sage, greige | Grey / Green |
| Brown | Tan, camel, cognac, espresso, taupe, umber | Brown |
| Red | Burgundy, oxblood, brick, wine, crimson | Red |
| Pink | Blush, millennial pink, dusty rose, salmon | Pink |
| Orange | Burnt orange, rust, terracotta, pumpkin | Orange |
| Yellow | Mustard, ochre, canary, marigold, saffron | Yellow |
| Green | Olive, sage, hunter, forest, moss, khaki | Green |
| Blue | Navy, royal, cobalt, steel, powder, denim | Blue |
| Purple | Plum, eggplant, mauve, lavender, lilac | Purple |
| Blue-green | Teal, petrol, peacock, turquoise | Blue-Green |


## Dictionary

| Burgundy | Red | #5C2A36 | Deep wine red, the winter coat color | Navy, grey, cream, olive | Other loud reds | bordeaux, wine, deep maroon |
| Oxblood | Red | #461723 | Very dark brown-red, almost black | Navy, charcoal, cream | Bright red, pink | dark burgundy, blood brown, bordeaux noir |
| Wine | Red | #43222D | Wine glass red | Navy, grey, cream | Orange | bordeaux, merlot, claret |
| Brick | Red | #6E2223 | Warm faded red, old brick | Denim, tan, olive | Bright cherry red | brick red, clay red, terracotta red |
| Crimson | Red | #8E2A32 | Deep muted red, more Bordeaux than candy | Grey, white, navy | Burgundy (two loud reds) | cherry red, bright red, scarlet |
| Maroon | Red | #391820 | Very dark wine red | Navy, grey, khaki | Green | chestnut, garnet, deep red |
| Blush | Pink | #D89AA6 | Soft rosy pink | Navy, grey, white | Neon | blush pink, rose pink, soft pink |
| Millennial Pink | Pink | #B68D96 | Muted dusty pink | Navy, grey, olive | Orange | dusty pink, ballet pink, rose pink |
| Dusty Rose | Pink | #C8ABB2 | Greyed-out rose | Grey, navy, tan | Bright pink | muted rose, old rose, antique rose |
| Pastel Pink | Pink | #E4C0C5 | Very light pink, common tag word | Navy, grey, white | Stone, sage, olive (warm-muddy clash) | baby pink, powder pink, light pink |
| Salmon | Pink | #D88274 | Pink-orange, summery | Navy, white, olive | Orange | coral pink, peach pink, apricot pink |
| Rose | Pink | #D8BBBF | Dusty pale pink, the rose oxford shade | Charcoal, white, navy | Green | rose, fuchsia pink, hot pink |
| Burnt Orange | Orange | #B4501F | Autumn orange | Navy, olive, tan, cream | Royal blue, bright red | autumn orange, spice orange, ember |
| Rust | Orange | #7A3322 | Deep oxidized rust red | Denim, navy, olive, tan | Pink | burnt sienna, russet, copper orange |
| Terracotta | Orange | #C0694B | Clay pot | Olive, tan, cream, navy | Purple | clay, earthen orange, brick clay |
| Pumpkin | Orange | #C75A1E | Deep burnt orange, autumn squash | Denim, grey | Everything else loud | bright orange, halloween orange |
| Amber | Orange | #B27925 | Golden orange | Navy, brown, olive | Lighter yellow | honey, golden amber, gold orange |
| Mustard | Yellow | #C09B40 | The leather-patch yellow | Navy, olive, grey, tan | Pure black unless styled | golden yellow, curry yellow, gold |
| Ochre | Yellow | #A67C2E | Earthy dark yellow | Navy, olive, brown | Neon | golden ochre, raw sienna, earth yellow |
| Canary | Yellow | #E1C43C | Muted golden yellow, khaki-adjacent | Navy, white | Olive, khaki (now tone-on-tone); bright green | canary yellow, bright yellow, daffodil |
| Marigold | Yellow | #D49A24 | Bright yellow-orange | Denim, navy | Terracotta | golden orange, calendula, saffron orange |
| Saffron | Yellow | #D9A53A | Warm golden | Navy, white, grey | Salmon | saffron yellow, golden, turmeric |
| Olive | Green | #534937 | Army green — counts as a neutral | Everything | Head-to-toe with khaki sans contrast | olive green, army green, military green |
| Sage | Green | #9CA28A | Grey-green | Tan, cream, navy, white | Pastel pink (muddy clash) | sage green, grey-green, eucalyptus |
| Hunter | Green | #33503C | Deep forest green | Tan, cream, burgundy, brown | Orange | hunter green, dark green, forest |
| Forest | Green | #3A4034 | Dark grey-green, olive-leaning neutral | Tan, cream, brown | Bright red | forest green, evergreen, fir |
| Moss | Green | #6E7640 | Muted yellow-green | Brown, tan, olive | Neon | moss green, khaki green, foliage |
| Khaki | Green | #C9B19A | Sandy green-tan — a neutral | Everything | Black in formal settings | sand, khaki green, stone-khaki |
| Bottle | Green | #20443C | Dark blue-green | Grey, navy, cream | Orange | bottle green, deep teal-green, hunter |
| Emerald | Green | #1E7A45 | Jewel green, date night | Navy, grey, black | Head-to-toe green | emerald green, jewel green, jade |
| Celadon | Green | #9FB29A | Pale sage-green | White, grey, tan | Loud magenta | celadon, pale sage, eucalyptus |
| Navy | Blue | #2C3243 | Deep dark blue — the #1 neutral | Everything | Same-tone navy on navy | navy blue, midnight blue, deep blue |
| Royal | Blue | #29385E | Deep blue, brighter than navy | Grey, white, navy | Burnt orange | royal blue, bright blue, sapphire |
| Cobalt | Blue | #2B569B | Electric blue | Grey, white | Everything else loud | electric blue, primary blue, cyan-blue |
| Steel | Blue | #4F6178 | Muted grey-blue | Grey, navy, white | Rust | steel blue, slate blue, grey blue |
| Powder | Blue | #C5D6DE | Pale blue, the safe shirt | Everything | Muddy browns | powder blue, pale blue, baby blue |
| Sky | Blue | #A2BBD8 | Light blue | Everything | Mustard | sky blue, azure, light blue |
| Denim | Blue | #3C547F | Jean blue — its own neutral | Everything warm | Formal black-tie | indigo, jean blue, stonewash blue |
| Indigo | Blue | #495167 | Blue-purple | Navy, grey, white | Orange unless you know what you're doing | indigo, deep blue-purple, woad |
| Midnight | Blue | #2B3A4A | Near-black blue, evening | Grey, black, burgundy | Pastel pink | midnight blue, near-black blue |
| Cornflower | Blue | #6E7FAE | Medium bright blue | Navy, grey, white | Rust | cornflower blue, periwinkle blue |
| Teal | Blue-Green | #2F7A75 | Blue-green | Navy, grey, burgundy, cream | Orange | teal, teal green, dark turquoise |
| Petrol | Blue-Green | #2E5565 | Dark teal-blue | Grey, burgundy, navy | Bright orange | petrol blue, ink teal, marine |
| Peacock | Blue-Green | #0F6D8F | Rich teal-blue | Navy, cream, burgundy | Pink | peacock blue, kingfisher teal |
| Turquoise | Blue-Green | #1E8FA6 | Teal-leaning green-blue, beachy | White, navy | Everything else loud | turquoise, aqua, bright teal |
| Mauve | Purple | #BB8191 | Muted mauve-rose | Navy, charcoal, grey | Orange | mauve, mauve pink, orchid purple |
| Plum | Purple | #432C38 | Dark fruit purple | Charcoal, navy, cream | Bright yellow | plum, damson, violet-brown |
| Eggplant | Purple | #4B3E56 | Dark purple | Charcoal, black, cream | Mint | eggplant (US) / aubergine (EU), deep purple |
| Aubergine | Purple | #382A3C | Near-black purple | Charcoal, black, pearl | Loud green | aubergine, black-purple, mode |
| Lavender | Purple | #C3C0D3 | Soft light purple | Grey, white, navy | Caustic yellow | lavender, light purple, periwinkle |
| Lilac | Purple | #BEABBF | Medium soft purple | Grey, navy | Olive | lilac, soft purple, orchid |
| Amethyst | Purple | #6A5D96 | Jewel purple | Navy, grey | Head-to-toe black | amethyst, amethyst purple, violet |
| Tan | Brown | #A88970 | Light sand — a neutral | Navy, olive, burgundy, white | Bright red | tan, sand, light brown |
| Camel | Brown | #AF7F59 | The overcoat brown | Navy, olive, white, cream | Pure black | camel, camel brown, honey tan |
| Cognac | Brown | #6F4A2F | Warm whiskey leather | Navy, olive, denim | Black | cognac, cognac brown, whiskey brown |
| Tobacco | Brown | #6A4E36 | Earthy brown | Olive, tan, navy | Loud blue | tobacco, tobacco brown, bronze-brown |
| Espresso | Brown | #3B2D26 | Very dark brown — a neutral | Everything | Nothing | espresso, dark brown, coffee brown |
| Taupe | Brown | #8F857C | Grey-brown — a neutral | Everything | Pure black next to it | taupe, warm grey-brown, mole |
| Umber | Brown | #5B5042 | Raw earth brown | Olive, tan, cream | Neon | umber, raw umber, earth brown |
| Cordovan | Brown | #4F3537 | Dark red-brown, the shoe leather | Navy, grey, olive | Bright red | cordovan, mahogany, oxblood brown |
| Charcoal | Grey | #3F3F42 | Almost-black grey — a neutral | Everything | Nothing | charcoal, charcoal grey, anthracite |
| Heather Grey | Grey | #95959C | Soft grey — a neutral | Everything | Nothing | heather grey, grey marl, oatmeal grey |
| Slate | Grey | #7B8494 | Blue-grey | Navy, burgundy, white | Terracotta | slate, slate grey, blue-grey |
| Stone | Grey | #9B948C | Warm grey with a green hint | Navy, olive, tan, cream | Pastel pink (muddy clash) | stone, warm grey, olive grey, greige |
| Olive Grey | Grey | #6E6759 | Dark warm grey with a green tint, the field coat | Navy, cream, tan, burgundy | Pastel pink (muddy clash) | olive grey, grey olive, taupe olive, fieldstone |
| Greige | Grey | #A79E8C | Grey-beige — a neutral | Everything | Red | greige, taupe, grey-beige |
| Gunmetal | Grey | #303235 | Dark metallic grey | Navy, black, burgundy | Loud yellow | gunmetal, gunmetal grey, dark steel |
| Graphite | Grey | #36363A | Deep grey — a neutral | Everything | Nothing | graphite, graphite grey, iron grey |
| Black | Neutral | #1E1E20 | Classic neutral | Everything, formal | Brown leather unless styled | black, jet black, onyx |
| White | Neutral | #F1F1F4 | Classic neutral | Everything | Nothing | white, true white, optical white |
| Off-White | Neutral | #F2F0EA | Warm white | Everything | Nothing | off-white, warm white, natural, bone |
| Cream | Neutral | #EAE2CD | Warm off-white | Navy, olive, tan, burgundy, camel | Bright neon | cream, ivory, warm white |
| Ivory | Neutral | #E2D9C6 | Soft white | Everything | Orange | ivory, ivory white, pearl |
| Ecru | Neutral | #D6C6A8 | Pale yellow-beige | Navy, olive, tan | Blue-black | ecru, natural, unbleached |

## Garment shade modifiers

Garment-type shade overrides where sampling found a real difference. The card
uses the base hex unless the garment's detected type has a modifier here.

| Color | Pants | Shirt | Knit | Jacket | Coat | Tie |
|---|---|---|---|---|---|---|
| Burgundy | #64464C |  | #592430 |  | #231719 |  |
| Wine |  | #59373D |  |  |  | #220D1D |
| Maroon |  |  | #391820 |  |  |  |
| Rust |  | #702F21 |  |  |  |  |
| Mustard | #9D7A41 |  | #C9A547 |  |  |  |
| Olive | #615D45 | #889079 | #535032 | #2F3337 |  |  |
| Sage | #8C9A7C | #ABBAA9 |  |  |  |  |
| Forest | #413926 | #383E32 | #233831 |  |  |  |
| Khaki | #C9B19A |  |  | #BE9B5A |  |  |
| Emerald |  | #234B47 |  |  |  |  |
| Navy | #282129 | #383E58 | #262F43 | #41506B | #252326 |  |
| Powder |  | #A1AFD4 |  |  |  |  |
| Sky | #90A8CA | #A2BBD8 |  |  |  |  |
| Denim | #2E3D5C | #526B84 |  |  |  |  |
| Indigo | #637089 | #26304A |  | #323649 |  |  |
| Teal |  | #598491 |  |  |  |  |
| Mauve |  | #924161 |  |  |  |  |
| Lavender | #D5DAE6 | #C3C0D3 |  |  |  |  |
| Lilac |  | #CFC1D8 | #AD95A7 |  |  |  |
| Tan | #B7997C |  |  | #9B836A |  |  |
| Camel |  |  | #BC8D6B |  | #A27046 |  |
| Charcoal |  | #696764 | #606063 |  | #2E2E30 |  |
| Heather Grey | #545253 |  | #A2A1A6 |  |  |  |
| Slate | #7F8EAD |  |  |  |  |  |
| Stone | #9E9891 |  |  |  |  |  |
| Olive Grey | #575140 |  |  | #383A35 |  |  |
| Black | #1E1D1E |  | #1C1C1E |  |  | #201F1F |
| White |  | #F2F2F4 |  |  |  |  |
| Ivory |  |  |  |  |  | #DDD0B6 |


## Rules (verdict logic — apply in order)

1. **Neutral + color.** Neutrals: navy, charcoal, heather grey, olive, tan/khaki, white,
   black, denim. One neutral + one color always works. If ≥1 garment is neutral and ≤1 is
   loud saturation → **YES**.
2. **Warmth.** Cool (navy, grey, steel, powder, white) with cool. Warm (olive, tan, camel,
   mustard, rust, burgundy, cream) with warm. Warmth mismatch = the "something's off" look
   → **NO**. Fix: swap the odd piece for its warm/cool twin; stone/sage bridge both.
3. **Two loud colors** (mustard + royal, terracotta + emerald) → **NO** unless a neutral
   separates them. **FIX**: swap one loud piece to a neutral or add a neutral third piece.
4. **Denim is its own neutral.** Indigo pairs with nearly everything warm; light denim with all.
5. **Head-to-toe same family** (olive+khaki, navy+black) needs a contrast piece — white,
   cream, or a heather break. Otherwise **FIX**.
6. **Patterns ≤ 1.** Presume solids unless the user says otherwise.
7. **Leather.** Brown leather with warm / brown-lighter outfits; black leather with black,
   navy, dark grey. Cordovan bridges both.
8. **When in doubt:** answer with the operative neutral — navy + their color + white/cream.

## Verdict template (MANDATORY)
Every NO or FIX verdict MUST end with a concrete "Swap to: X, Y or Z". Never leave the user
with a "no" and no alternative — the card renders a dedicated SWAP TO line. YES verdicts
can name the anchor ("navy carries it") but always end with what ties it together if there
is a loose end. If you can't think of a swap, the safe answer is always: white, cream,
heather grey, or a washed denim.

## Worked examples

- "Grey jacket, what goes with it?" → Is it cool grey (charcoal/slate → cool pairings) or
  warm/greenish grey (stone/sage → cream, navy, olive, tan)? Warm-grey + cream = YES.
  Warm-grey + pastel pink = NO; swap to cream or white.
- "Dark yellow shirt" → mustard or ochre. Mustard + navy = YES (classic). Mustard + black =
  FIX; swap in cream or white.
- "Navy blazer + grey pants" → YES; pick shirt: white (safe), powder blue (safe), or
  burgundy (warm pop against cool base).
- "Olive chinos + khaki shirt" → same family head-to-toe = FIX; swap one to navy or add a
  white tee.
- "Burgundy sweater" → pairs navy, grey, cream, olive. Burgundy + charcoal = the safe
  winter combo. Burgundy + crimson = NO; swap the crimson for a warm neutral.

## Photo mode (measure a real garment)
`swatch.py photo <img>` measures the dominant color of the whole frame plus a center 70%
crop, maps each to the nearest named color, and prints a CONFIDENCE: HIGH / MEDIUM / LOW
line. HIGH = coherent frame (top clusters all map to the same named color) with a close
match; LOW = mixed frame or the garment is not the largest region (cars, shelves, busy
scenes), in which case the agent MUST defer to vision to name the color. Use it when the
user photographs their actual jacket/shirt instead of naming a color.




## Palette provenance & old→new diff (v1.1)

Source codes: **S** = measured median of brand fabric-swatch photos (Bonobos flat
swatch chips; LL Bean default colorways; solid colorways only, patterns excluded).
**S–** = lean on sample data with a small judgment blend. **A** = no clean sample
found; domain-adjusted to garment reality from family evidence.

| Color | Old hex | New hex | Source |
|---|---|---|---|
| Burgundy | #800020 | #5C2A36 | S |
| Oxblood | #4A0404 | #461723 | A |
| Wine | #722F37 | #43222D | S |
| Brick | #9C2542 | #6E2223 | S |
| Crimson | #DC143C | #8E2A32 | A |
| Maroon | #800000 | #391820 | S |
| Blush | #DE5D83 | #D89AA6 | S- |
| Millennial Pink | #F7CAC9 | #B68D96 | S |
| Dusty Rose | #C08081 | #C8ABB2 | S |
| Pastel Pink | #FADADD | #E4C0C5 | S- |
| Salmon | #FA8072 | #D88274 | A |
| Rose | #FF007F | #D8BBBF | S |
| Burnt Orange | #CC5500 | #B4501F | A |
| Rust | #B7410E | #7A3322 | S |
| Terracotta | #E2725B | #C0694B | A |
| Pumpkin | #FF7518 | #C75A1E | A |
| Amber | #FFBF00 | #B27925 | A |
| Mustard | #E1AD01 | #C09B40 | S |
| Ochre | #CC7722 | #A67C2E | A |
| Canary | #FFEF00 | #E1C43C | A |
| Marigold | #EAA221 | #D49A24 | A |
| Saffron | #F4C430 | #D9A53A | A |
| Olive | #808000 | #534937 | S |
| Sage | #B2AC88 | #9CA28A | S |
| Hunter | #355E3B | #33503C | A |
| Forest | #228B22 | #3A4034 | S |
| Moss | #8A9A5B | #6E7640 | A |
| Khaki | #C3B091 | #C9B19A | S |
| Bottle | #006A4E | #20443C | A |
| Emerald | #50C878 | #1E7A45 | S |
| Celadon | #ACE1AF | #9FB29A | A |
| Navy | #000080 | #2C3243 | S |
| Royal | #4169E1 | #29385E | S- |
| Cobalt | #0047AB | #2B569B | A |
| Steel | #4682B4 | #4F6178 | A |
| Powder | #B0E0E6 | #C5D6DE | S |
| Sky | #87CEEB | #A2BBD8 | S- |
| Denim | #1560BD | #3C547F | S |
| Indigo | #4B0082 | #495167 | S |
| Midnight | #191970 | #2B3A4A | S |
| Cornflower | #6495ED | #6E7FAE | S- |
| Teal | #008080 | #2F7A75 | S- |
| Petrol | #006D7B | #2E5565 | A |
| Peacock | #016795 | #0F6D8F | A |
| Turquoise | #40E0D0 | #1E8FA6 | A |
| Mauve | #E0B0FF | #BB8191 | S |
| Plum | #673147 | #432C38 | S |
| Eggplant | #614051 | #4B3E56 | S |
| Aubergine | #3B0737 | #382A3C | A |
| Lavender | #E6E6FA | #C3C0D3 | S |
| Lilac | #C8A2C8 | #BEABBF | S |
| Amethyst | #9966CC | #6A5D96 | A |
| Tan | #D2B48C | #A88970 | S |
| Camel | #C19A6B | #AF7F59 | S |
| Cognac | #9A463D | #6F4A2F | A |
| Tobacco | #9A6A4F | #6A4E36 | A |
| Espresso | #4E312D | #3B2D26 | S- |
| Taupe | #483C32 | #8F857C | S- |
| Umber | #635147 | #5B5042 | A |
| Cordovan | #893F45 | #4F3537 | A |
| Charcoal | #36454F | #3F3F42 | S |
| Heather Grey | #9C9C9C | #95959C | S |
| Slate | #708090 | #7B8494 | S |
| Stone | #978E87 | #9B948C | S- |
| Olive Grey | #6E6759 | #6E6759 | S- |
| Greige | #B8B49F | #A79E8C | A |
| Gunmetal | #2A3439 | #303235 | A |
| Graphite | #41424C | #36363A | A |
| Black | #000000 | #1E1E20 | S |
| White | #FFFFFF | #F1F1F4 | S |
| Off-White | #FAF9F6 | #F2F0EA | A |
| Cream | #FFFDD0 | #EAE2CD | S- |
| Ivory | #FFFFF0 | #E2D9C6 | S- |
| Ecru | #C2B280 | #D6C6A8 | A |