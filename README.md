# AI Decision Audit Log (Governance Pattern)

A minimal, runnable example of **audit-ready AI/automation decisions** with a human override option.
This mirrors real-world governance needs: traceability, explainability, and accountability.

## What it does
- Loads example decisions from `sample_inputs.json`
- Produces a system recommendation (rules + stubbed AI confidence)
- Allows a human override (optional)
- Writes an audit row to `audit_log.csv`

## Run
```bash
python audit_log.py
```

## Files
- `audit_log.py` main script
- `sample_inputs.json` example inputs
- `audit_log.csv` created after running

## Author
Halima Muhammad
