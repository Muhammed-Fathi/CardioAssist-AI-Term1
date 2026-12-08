# Demo Guide — Term 1

## Before the presentation

- Run the private F5-03 R2 preflight and start the three services on the provisioned owner workstation. Keep the consoles open. Confirm local UI and backend health.
- Use existing synthetic demo accounts and saved results. Do not expose credentials, grants or protected files on screen.
- Confirm the selected language and theme. Have the architecture and ERD PDFs available.

## Read-only presentation path (available with AI worker off)

1. Show the portal selection and switch Light/Dark and English/Arabic. Explain that these changes are presentation-only.
2. Patient: open Home, assessment list, saved result, report and follow-up/history. Explain manual and confirmed OCR intake; do not submit a new case on this path.
3. Doctor: sign in with the assigned demo doctor, view an existing assessment and its authorized research explanation and review. Show the previously recorded educational follow-up.
4. Admin: show the account management interface without creating or changing an account.
5. Explain architecture, database relationships and authorization boundaries. Explain the five-field Cleveland research input and why SHAP/LIME are not medical diagnoses.

## New-inference demo (fresh authorization required for each additional run)

If a fresh live inference is required, prepare a new current-baseline authorized worker and designated synthetic case before the presentation. Verify that the current assignment, consent, grant and protected model binding are valid. Use the real application intake, observe result persistence and confirm the authorized view. If unavailable, report the refusal honestly and use the saved-results demonstration. Do not simulate a successful model call.

A new assessment/review changes the pinned baseline; revalidate or update the operational launcher in a controlled follow-up, never reset the database merely to satisfy the old baseline.

## Closing checks

Record actual start, API health, role access, theme/language switching, results visibility and any new-inference evidence separately. Stop services only via their own consoles when finished. Publication/merge remains owner-controlled.
