# AI Model Documentation

## Accepted research scope

The project integrates the original D-047 Cleveland research artifact, identified in the previous owner-local handoff as `cai_real_cleveland_d047_20261027T070610Z_deffa577` and model ID `cai_real_da-a2_da_a2_resting_v1`. It is used with synthetic submitted inputs for an educational demonstration, not as a validated clinical predictor. The current evidence inventory does not contain the model binary or training/evaluation files.

## Input contract

Five recorded inputs (names describe the inputs, not the exact encoded model column order): age, recorded sex, chest-pain category, resting blood pressure and resting ECG category. Manual intake or confirmed OCR values are bound to an immutable snapshot. Category encoding, units, accepted ranges, missingness, and feature order must follow the approved source-specific panel and model metadata. Do not copy encodings from another dataset or infer them from labels.

## Execution and explanation

1. Backend validates and binds the intake to assessment, consent and assignment context.
2. Current scoped authorization and verified artifact admission gate the isolated worker.
3. The worker uses the protected model bundle, preprocessing and calibration components, then returns bounded execution evidence.
4. The backend persists results and provenance. The schema records model identifiers, bundle and component hashes, raw/calibrated research outputs, SHAP data, LIME status and limitations.
5. Authorized read projections present the stored result in English or Arabic. The UI does not retrain the model or run inference when switching language/theme.

SHAP explains feature contributions to a particular model output. Relative absolute attribution shares are not probabilities of disease. LIME is a local surrogate explanation; quality status or withheld weights must be respected. A status such as CERTIFIED refers to a research explanation contract, not a clinical certification. A research score is not a patient-specific clinical risk estimate.

## Evidence and limitations

The earlier F4 record contains successful manual and raster-OCR inference demonstrations with persisted result/evidence and doctor review. The current F5-04 schema independently confirms the relevant storage structure, not the scientific performance of the model. Training dataset size, estimator family, split, metrics (accuracy, AUROC, sensitivity, specificity, calibration), external validation and exact encoded feature order are **not established by this inventory**. Consult the accepted D-047 model card, evaluation summary and protocol before adding those figures. Do not report invented performance results. A five-field panel and a small source dataset do not establish generalization, causal validity or clinical utility.

The ordinary three-service launcher does not start the AI worker. New execution remains a separately authorized demo step. Do not reuse expired one-shot execution grants, disable access gates or publish protected artifacts.
