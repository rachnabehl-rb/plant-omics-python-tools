#!/usr/bin/env python3
"""Parse a Mercator4 annotation file into tables ready for enrichment analysis.

Mercator assigns each protein/transcript to a hierarchical functional bin
(e.g. "Photosynthesis.photophosphorylation.photosystem II"). This script splits
the hierarchy into one column per level, removes unassigned and duplicate
entries, and writes one gene-to-term table per level.

Example:
    python parse_mercator.py annotation.txt --prefix Arabidopsis --strip-isoform
    python parse_mercator.py tansy.annotation --prefix Tansy \
        --id-pattern "(tanvu\\.r2\\.\\d+_(?:P|T)\\d+)"
"""
import argparse
from pathlib import Path

import pandas as pd


def load_annotation(path, id_pattern=None):
    """Read a tab-separated Mercator file and clean quotes around fields."""
    data = pd.read_csv(path, sep="\t", quoting=3)
    for col in ["BINCODE", "NAME", "IDENTIFIER", "DESCRIPTION"]:
        data[col] = data[col].astype("string").str.strip().str.strip("'")

    # Fill missing identifiers from the description, if a pattern is given
    if id_pattern:
        missing = data["IDENTIFIER"].isna() | (data["IDENTIFIER"] == "")
        data.loc[missing, "IDENTIFIER"] = data["DESCRIPTION"].str.extract(id_pattern, expand=False)

    # Keep rows that are assigned to a gene/transcript
    return data[data["IDENTIFIER"].notna() & (data["IDENTIFIER"] != "")]


def split_levels(data, id_col):
    """Split the dotted Mercator NAME into level1..levelN columns."""
    levels = data["NAME"].str.split(".", expand=True)
    levels.columns = [f"level{i}" for i in range(1, levels.shape[1] + 1)]
    out = pd.concat([data["IDENTIFIER"].rename(id_col).reset_index(drop=True),
                     levels.reset_index(drop=True)], axis=1)
    out = out[out["level1"] != "not assigned"].drop_duplicates()
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("annotation", help="Mercator4 annotation file (tab-separated)")
    p.add_argument("--prefix", default="species", help="label used in column and file names")
    p.add_argument("--id-pattern", help="regex to recover missing IDs from DESCRIPTION")
    p.add_argument("--strip-isoform", action="store_true",
                   help="reduce transcript IDs to gene IDs (e.g. at1g29910.1 -> at1g29910)")
    p.add_argument("--outdir", default="mercator_tables")
    a = p.parse_args()

    id_col = f"{a.prefix}_gene_id"
    data = load_annotation(a.annotation, a.id_pattern)
    table = split_levels(data, id_col)
    if a.strip_isoform:
        table[id_col] = table[id_col].str.replace(r"\.\d+$", "", regex=True)
        table = table.drop_duplicates()

    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / f"Mercator_annotation_{a.prefix}.csv", index=False)

    level_cols = [c for c in table.columns if c.startswith("level")]
    for col in level_cols:
        lv = table[[col, id_col]].dropna().drop_duplicates()
        lv.to_csv(out / f"{col}_{a.prefix}_mercator.csv", index=False, header=False)

    print(f"Annotated entries: {len(table)}")
    print(f"Unique genes: {table[id_col].nunique()}")
    print(f"Tables written to: {out.resolve()}")


if __name__ == "__main__":
    main()
