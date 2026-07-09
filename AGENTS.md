# Local Subagents

## collector

Scrapes tactics.tools for unit and trait data.

**Tools**: Playwright, stdlib (json, re)

**When to use**: When raw data from sets 16-17 needs to be fetched or refreshed.

**Prompt template**: "Run src/scrape.py to scrape units and traits from tactics.tools for sets 16 and 17."

## parser

Parses the pasted CSV into structured champion records.

**Tools**: stdlib (csv, ast)

**When to use**: After CSV updates or to regenerate intermediate data from the CSV.

**Prompt template**: "Run src/parse.py to parse tft_champions_all_sets.csv into output/champions_1_15.csv."

## normalizer

Aligns CSV trait keys with tactics.tools trait display names via champion membership overlap.

**Tools**: stdlib (json, re)

**When to use**: After fresh scrape/parse to produce the trait mapping.

**Prompt template**: "Run src/normalize.py to align CSV trait keys with scraped trait display names."

## builder

Generates final champions.csv and traits.csv from all intermediate data.

**Tools**: stdlib (csv, json)

**When to use**: After parse, scrape, and normalize are complete.

**Prompt template**: "Run src/build.py to produce output/champions.csv and output/traits.csv."

## validator

Checks output CSVs for data quality issues.

**Tools**: stdlib (csv)

**When to use**: After build, to verify the output.

**Prompt template**: "Run src/validate.py to check output CSVs for duplicates, missing values, and data consistency."

## How to use

```bash
# Full pipeline
python src/parse.py && python src/scrape.py && python src/normalize.py && python src/build.py

# Or run individual steps
python src/parse.py
python src/scrape.py
python src/normalize.py
python src/build.py
```
