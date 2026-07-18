# fuzzy-record-matcher 🔍

A lightweight fuzzy-matching tool that compares a new batch of incoming records against a reference dataset and flags likely duplicates — even when names aren't written exactly the same way twice.

Built with [RapidFuzz](https://github.com/rapidfuzz/RapidFuzz) and [pandas](https://pandas.pydata.org/), with a simple file-picker GUI (Tkinter) so you don't need to touch the terminal to run it.

---

## Why this exists

Real-world data entry is messy. The same item can end up registered more than once because someone typed it a little differently the second time around — lowercase instead of uppercase, an abbreviated word, a missing accent, a shuffled word order. Exact-match lookups (`==`, `VLOOKUP`, `JOIN`) miss all of that.

This tool solves that by:
1. Normalizing text (removing accents, punctuation, and casing differences) so trivial formatting differences don't get in the way.
2. Scoring every incoming record against the entire reference dataset using fuzzy string similarity.
3. Flagging anything above a similarity threshold **you** define, instead of forcing an all-or-nothing exact match.

---

## How it works

```
┌─────────────────┐         ┌──────────────────┐
│  Reference table│         │   New records    │
│already registered│        │ (incoming batch) │
└────────┬─────────┘        └─────────┬────────┘
         │                            │
         ▼                            ▼
   normalize text               normalize text
         │                            │
         └───────────┬────────────────┘
                      ▼
         fuzzy similarity scoring
          (RapidFuzz token_set_ratio)
                      │
                      ▼
        score >= threshold? → flag as
        possible duplicate + best match
                      │
                      ▼
              Excel report (.xlsx)
```

For every incoming record, the tool returns:
- Whether a likely duplicate was found
- The similarity score of the best match
- A full table of every reference record that scored above your threshold (not just the top one — so you can eyeball close calls yourself)

---

## Project structure

```
.
├── main.py          # entry point — prompts, file selection, orchestration
├── comparacao.py     # core matching logic (fuzzy scoring against the reference table)
├── normalizacao.py   # text normalization (accents, casing, punctuation)
└── README.md
```

> Rename `main.py` to whatever your actual entry-point script is called — just keep it in the same folder as `comparacao.py` and `normalizacao.py`, since the imports are relative.

---

## Requirements

```bash
pip install pandas rapidfuzz openpyxl
```

Tkinter ships with most Python installations by default. If you're on Linux and it's missing:

```bash
sudo apt-get install python3-tk
```

---

## How to use

1. **Run the script.**
   ```bash
   python main.py
   ```

2. **Set your similarity threshold.**
   A dialog box will ask for a minimum similarity percentage (0–100). Records scoring at or above this value against a reference entry are flagged as possible duplicates. Default is `80`.

3. **Select your reference table (CSV).**
   This is your "source of truth" — the dataset that already has confirmed, existing records.

4. **Select your incoming records table (CSV).**
   This is the new batch you want to check for duplicates before inserting it into your reference table.

5. **Let it run.**
   The console prints a live log for every record processed — whether a duplicate was found, the best score, and every candidate above your threshold.

6. **Grab your report.**
   A `.xlsx` file is generated automatically in a new folder next to the script, named after your input file (e.g. `new_batch_saida_comparacao.xlsx`). It contains one row per candidate match, so you can review edge cases manually instead of trusting a black-box yes/no.

---

## Tuning the match

- **Threshold too low** → more false positives (unrelated records get flagged as duplicates).
- **Threshold too high** → real duplicates slip through because of small text differences.
- There's no universal "correct" number — it depends on how messy your source data is. Start around `80` and adjust based on what your review turns up.

The similarity function used (`token_set_ratio`) is intentionally permissive: it ignores word order and extra/missing words, focusing on shared tokens between the two strings. That makes it good at catching duplicates with reordered or partial names, but it can also be more generous than you'd expect — worth keeping in mind when picking your threshold.

---

## License

MIT — do whatever you want with it, just don't blame me if it flags your cat as a duplicate of your dog.
