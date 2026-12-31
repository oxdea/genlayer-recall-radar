# RecallRadar

Evidence-backed product safety recall checks on GenLayer. Register a product watch with an official recall source; validators fetch that source and record a `recalled` / `not_recalled` / `insufficient_evidence` verdict with hazard, remedy, confidence and a quoted evidence line. IDs are allocated atomically inside the write that creates each record.

## Live demo

https://oxdea.github.io/genlayer-recall-radar/

Click **Use funded test account**, register the pre-filled CLAM Outdoors hand-warmer watch, then run the check. Loading a check needs no wallet.

## Deployment (studionet)

- Contract: `0x7C1c587F4F8F3Eb90ff0C44c388a8112A0e93594`
- Deploy tx: `0x8734e72705f17b3d578dabad52a800601a9cddb88d8f81c3fcb0b0b4563280a0`
- Sample source: CPSC recall announcement for CLAM Outdoors rechargeable hand warmers (model OC-H01)

## Contract methods

- `register_watch(product, brand_model, region, source_url)` → watch id
- `check_watch(watch_id)` → assessed record JSON
- `get_watch(id)`, `get_check(id)`, `get_counts()` views

Source: `contracts/recall_radar.py` · Frontend: `index.html` (genlayer-js, studionet)
