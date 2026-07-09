# Technical Specification

## Input: `tft_champions_all_sets.csv`

A CSV with columns: `set, key, cost, traits, ...` (fields beyond `traits` are ignored).

- `set`: integer (1-17)
- `key`: champion identifier string
- `cost`: Python-list string like `"[2, 5, 17]"` — first element is the champ's cost
- `traits`: Python-list string like `"['Set5Nightbringer', 'Set5Cavalier']"` — list of trait keys

Special rows: champions with cost `0` or key `Dummy`, `Sentinel`, `Voidspawn`, etc. are non-unit entities. They should be **included** in champions.csv but marked with cost `null`.

## Output: `champions.csv`

Columns: `patch, champion, cost, traits`

- `patch`: integer (1-17)
- `champion`: display name from CSV key
- `cost`: integer (1-6) or empty for non-unit entities
- `traits`: semicolon-joined normalized trait names

## Output: `traits.csv`

Columns: `patch, trait, breakpoints, members, n_champions`

- `patch`: integer
- `trait`: normalized trait name
- `breakpoints`: semicolon-joined sorted integers like `"2;4;6"`
- `members`: semicolon-joined champion names
- `n_champions`: integer count of members

## Source Data

### CSV (sets 1-15)
- Champion records with `key`, `cost` (list), `traits` (list of trait keys like `"Set5Nightbringer"`)
- Keys are prefixed per set (e.g. `Set5Ahri`, `Set10Ahri`, or just `Ahri` for recent sets)

### tactics.tools (sets 16-17)
- Units page: `/info/units` (set 17), `/info/set-16/units` (set 16)
- Traits page: `/info/set-17/traits` (set 17), `/info/set-16/traits` (set 16)
- HTML structure: anchor blocks for each unit with name, cost, trait icons
- Trait pages: trait blocks with breakpoints and member champion icons

## Trait Normalization

CSV trait keys (e.g. `"Set5Nightbringer"`) and tactics.tools display names (e.g. `"Nightbringer"`) differ. Normalize by:

1. Strip `Set{N}` prefix from CSV keys
2. Check membership overlap: if trait X on tactics.tools page has champions that match CSV champion entries with trait key Y, then X ↔ Y are the same trait
3. Use the tactics.tools display name as the canonical name

## Edge Cases

- Non-unit entities: cost 0, no traits, token champions like Dummy, Sentinel, Voidspawn
- Special champions: `Mel`, `Viktor`, `Warwick` in set 13 with unique trait keys
- Duplicate champions across sets: same champion name appears in multiple patches
- Traits with no members on a given set's page
- Cost values that are lists (take first element)
