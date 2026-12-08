# Evidence and limitations

Prepared 2026-12-08 for F5-04. Sources: owner-provided `CAI_F5_04_Documentation_Evidence.json` (SHA-256 `f5e853d3ee6720db808c7b4b44397804a135079912aec47670849ca57e272fdb`), previous F4/F5 acceptance records and owner-local F5-03 R1 launcher README/source. Backend HEAD `4e48a92e402982f4337ccb7ef3a8b816851d93f3`, tree `e05e776d68b74d1e819a27d22722fc2205a8874d`.

| Claim | Basis |
|---|---|
| 40 tables / 472 columns / 63 FK groups | Actual read-only PRAGMA inventory (composite FK rows grouped by constraint id) |
| 47 operations / 45 paths | Actual served OpenAPI operation inventory |
| Integrity ok / zero FK violations | Reported output in evidence JSON |
| Final themes/buttons | Owner observed and accepted |
| Three services launch | Native parser + preflight transcript PASS; owner subsequently confirmed cold start; detailed cold-start output absent |
| Manual and OCR-backed inference | Earlier bounded F4 acceptance records; not rerun by F5-04 |
| Fresh AI execution | F5-05 T03 R2 durable verification PASS; synthetic manual assessment, actual worker evidence, SHAP payload and LIME CERTIFIED, accepted doctor review |
| Release | F5-06 T01 launcher R2 preflight PASS; publication and merge remain owner-controlled |

The database PDF is a physical column and FK reference, not an exhaustive catalog of indexes, triggers or check constraints. Original CREATE TABLE statements are preserved separately in `Schema_DDL_Reference.sql` for inspection only. It is **not a migration or restore script**; do not execute it against the operational database. API reference is an inventory, not a full OpenAPI contract. Training metrics are not present in the submitted evidence and are intentionally omitted. No screenshot, source publication, database modification, credential disclosure or test execution is implied by documentation generation.
