# plant-omics-python-tools

Python scripts I adapted and extended during my PhD (TUM / Helmholtz Munich) to structure annotation data and prepare phenotyping images for analysis.

## Contents

| Script | What it does |
|---|---|
| `scripts/parse_mercator.py` | Turns a Mercator4 functional annotation into one gene-to-term table per hierarchy level, ready for enrichment analysis. Removes unassigned and duplicate entries, and can recover missing IDs with a regex. |
| `scripts/crop_plants.py` | Crops individual plants from phenotyping tray images (RGB or chlorophyll-fluorescence parameters) using pixel coordinates. |

The `notebooks/` folder holds the original Google Colab notebooks these scripts came from, with outputs removed.

## Example results

- *Arabidopsis thaliana*: 31,800 annotated entries → 27,416 unique genes
- *Tanacetum vulgare* (tansy) transcriptome: 1,033 annotated entries → 912 unique transcripts

## Usage

```bash
pip install -r requirements.txt

# Arabidopsis: strip isoform suffixes (at1g29910.1 -> at1g29910)
python scripts/parse_mercator.py annotation.txt --prefix Arabidopsis --strip-isoform

# Tansy: recover missing IDs from the description column
python scripts/parse_mercator.py tansy.annotation --prefix Tansy \
    --id-pattern "(tanvu\.r2\.\d+_(?:P|T)\d+)"

# Crop two plants from a tray image
python scripts/crop_plants.py Tray_306.png --box 520,10,840,330 --box 300,10,620,330
```

## Requirements

Python 3.9+, pandas, Pillow.

## Acknowledgements

The Mercator parsing code is adapted from a colleague's notebook (Vanda Marosi).

## Author

Rachna Behl – [GitHub](https://github.com/rachnabehl-rb)
