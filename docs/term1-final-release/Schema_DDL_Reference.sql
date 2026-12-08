-- READ ONLY DOCUMENTATION. NOT A MIGRATION OR RESTORE SCRIPT.
-- Extracted CREATE TABLE statements; indexes/triggers not inventoried.

CREATE TABLE a3_activation_state (
	singleton INTEGER NOT NULL, 
	state VARCHAR(8) NOT NULL, 
	grant_id VARCHAR(36), 
	grant_sha256 VARCHAR(64), 
	revocation_epoch INTEGER DEFAULT '0' NOT NULL, 
	reviewed_commit VARCHAR(40), 
	reviewed_tree VARCHAR(40), 
	deployment_id VARCHAR(36), 
	created_at VARCHAR(32) NOT NULL, 
	updated_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (singleton), 
	CONSTRAINT ck_a3_activation_state_singleton CHECK (singleton = 1), 
	CONSTRAINT ck_a3_activation_state_state CHECK (state IN ('DISABLED','ACTIVE','REVOKED')), 
	CONSTRAINT ck_a3_activation_state_epoch CHECK (revocation_epoch >= 0), 
	CONSTRAINT ck_a3_activation_state_consistency CHECK ((state = 'DISABLED' AND grant_id IS NULL AND grant_sha256 IS NULL  AND reviewed_commit IS NULL AND reviewed_tree IS NULL  AND deployment_id IS NULL AND revocation_epoch = 0) OR (state IN ('ACTIVE','REVOKED') AND grant_id IS NOT NULL  AND grant_sha256 IS NOT NULL AND reviewed_commit IS NOT NULL  AND reviewed_tree IS NOT NULL AND deployment_id IS NOT NULL))
);

CREATE TABLE a3_execution_evidence (
	result_id VARCHAR(36) NOT NULL, 
	result_sha256 VARCHAR(64) NOT NULL, 
	assessment_id VARCHAR(36) NOT NULL, 
	attempt_id VARCHAR(36) NOT NULL, 
	snapshot_id VARCHAR(36) NOT NULL, 
	generation INTEGER NOT NULL, 
	snapshot_sha256 VARCHAR(64) NOT NULL, 
	execution_id VARCHAR(64) NOT NULL, 
	dispatched_request_sha256 VARCHAR(64) NOT NULL, 
	executed_request_sha256 VARCHAR(64) NOT NULL, 
	fence_token_sha256 VARCHAR(64) NOT NULL, 
	worker_id VARCHAR(64) NOT NULL, 
	admission_scope_id VARCHAR(64) NOT NULL, 
	admission_deployment_id VARCHAR(64) NOT NULL, 
	artifact_manifest_sha256 VARCHAR(64) NOT NULL, 
	process_id INTEGER NOT NULL, 
	projected_at_monotonic_ns INTEGER NOT NULL, 
	normalized_inputs_sha256 VARCHAR(64) NOT NULL, 
	envelope_sha256 VARCHAR(64) NOT NULL, 
	record_index INTEGER NOT NULL, 
	scope_id VARCHAR(64) NOT NULL, 
	activation_commit_sha VARCHAR(40) NOT NULL, 
	reviewed_commit VARCHAR(40) NOT NULL, 
	reviewed_tree VARCHAR(40) NOT NULL, 
	deployment_id VARCHAR(64) NOT NULL, 
	publication_grant_id VARCHAR(36) NOT NULL, 
	publication_grant_sha256 VARCHAR(64) NOT NULL, 
	bundle_dir_name VARCHAR(128) NOT NULL, 
	manifest_sha256 VARCHAR(64) NOT NULL, 
	source_sha256 VARCHAR(64) NOT NULL, 
	model_id VARCHAR(128) NOT NULL, 
	model_version VARCHAR(32) NOT NULL, 
	protocol_id VARCHAR(128) NOT NULL, 
	execution_profile VARCHAR(128) NOT NULL, 
	receipt_json TEXT NOT NULL, 
	receipt_sha256 VARCHAR(64) NOT NULL, 
	evidence_sha256 VARCHAR(64) NOT NULL, 
	schema_version VARCHAR(48) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (result_id), 
	CONSTRAINT fk_execution_evidence_result FOREIGN KEY(result_id) REFERENCES inference_result (result_id) ON DELETE RESTRICT, 
	CONSTRAINT ck_execution_evidence_generation CHECK (generation >= 0), 
	CONSTRAINT ck_execution_evidence_record CHECK (record_index >= 0), 
	CONSTRAINT ux_execution_evidence_attempt UNIQUE (attempt_id)
);

CREATE TABLE a3_ocr_scope_grant (
	singleton INTEGER NOT NULL, 
	scope_id VARCHAR(48) NOT NULL, 
	state VARCHAR(16) NOT NULL, 
	grant_id VARCHAR(36) NOT NULL, 
	grant_sha256 VARCHAR(64) NOT NULL, 
	reviewed_commit VARCHAR(40) NOT NULL, 
	reviewed_tree VARCHAR(40) NOT NULL, 
	deployment_id VARCHAR(36) NOT NULL, 
	revocation_epoch INTEGER NOT NULL, 
	template_id VARCHAR(64) NOT NULL, 
	panel_id VARCHAR(32) NOT NULL, 
	panel_version VARCHAR(16) NOT NULL, 
	source_kind VARCHAR(40) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	revoked_at VARCHAR(32), 
	PRIMARY KEY (singleton), 
	CONSTRAINT ck_a3_ocr_scope_singleton CHECK (singleton = 1), 
	CONSTRAINT ck_a3_ocr_scope_state CHECK (state IN ('GRANTED','REVOKED')), 
	CONSTRAINT ck_a3_ocr_scope_epoch CHECK (revocation_epoch >= 1), 
	CONSTRAINT ck_a3_ocr_scope_template CHECK (template_id = 'CAI-DEMO-RESTING-CARDIAC-REPORT-V1'), 
	CONSTRAINT ck_a3_ocr_scope_panel CHECK (panel_id = 'da_a2_resting_v1' AND panel_version = '1.0.0'), 
	CONSTRAINT ck_a3_ocr_scope_source_kind CHECK (source_kind = 'synthetic_demo_ocr_confirmed'), 
	CONSTRAINT ck_a3_ocr_scope_consistency CHECK ((state = 'GRANTED' AND revoked_at IS NULL) OR (state = 'REVOKED' AND revoked_at IS NOT NULL))
);

CREATE TABLE a3_patient_b_grant (
	singleton INTEGER NOT NULL, 
	scope_id VARCHAR(48) NOT NULL, 
	state VARCHAR(16) NOT NULL, 
	grant_id VARCHAR(36) NOT NULL, 
	grant_sha256 VARCHAR(64) NOT NULL, 
	reviewed_commit VARCHAR(40) NOT NULL, 
	reviewed_tree VARCHAR(40) NOT NULL, 
	deployment_id VARCHAR(36) NOT NULL, 
	revocation_epoch INTEGER NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	revoked_at VARCHAR(32), 
	PRIMARY KEY (singleton), 
	CONSTRAINT ck_a3_patient_b_singleton CHECK (singleton = 1), 
	CONSTRAINT ck_a3_patient_b_state CHECK (state IN ('GRANTED','REVOKED')), 
	CONSTRAINT ck_a3_patient_b_scope CHECK (scope_id = 'EXC-TERM1-PATIENT-B-DISPLAY-V1'), 
	CONSTRAINT ck_a3_patient_b_consistency CHECK ((state = 'GRANTED' AND revoked_at IS NULL) OR (state = 'REVOKED' AND revoked_at IS NOT NULL))
);

CREATE TABLE a3_publication_grant (
	singleton INTEGER NOT NULL, 
	state VARCHAR(16) NOT NULL, 
	grant_id VARCHAR(36) NOT NULL, 
	grant_sha256 VARCHAR(64) NOT NULL, 
	deployment_id VARCHAR(36) NOT NULL, 
	reviewed_commit VARCHAR(40) NOT NULL, 
	reviewed_tree VARCHAR(40) NOT NULL, 
	epoch INTEGER NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	revoked_at VARCHAR(32), 
	PRIMARY KEY (singleton), 
	CONSTRAINT ck_a3_publication_grant_singleton CHECK (singleton = 1), 
	CONSTRAINT ck_a3_publication_grant_state CHECK (state IN ('GRANTED','REVOKED')), 
	CONSTRAINT ck_a3_publication_grant_epoch CHECK (epoch >= 1), 
	CONSTRAINT ck_a3_publication_grant_consistency CHECK ((state = 'GRANTED' AND revoked_at IS NULL) OR (state = 'REVOKED' AND revoked_at IS NOT NULL))
);

CREATE TABLE admin_bootstrap_record (
	bootstrap_id VARCHAR(36) NOT NULL, 
	user_id VARCHAR(36) NOT NULL, 
	email_norm VARCHAR(254) NOT NULL, 
	bootstrapped_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (bootstrap_id), 
	FOREIGN KEY(user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT
);

CREATE TABLE alembic_version (
	version_num VARCHAR(32) NOT NULL, 
	CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

CREATE TABLE "assessment" (
	assessment_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	health_profile_id VARCHAR(36) NOT NULL, 
	snapshot_id VARCHAR(36) NOT NULL, 
	assignment_id VARCHAR(36) NOT NULL, 
	consent_id VARCHAR(36) NOT NULL, 
	reassessment_of_id VARCHAR(36), 
	reassessment_reason VARCHAR(128), 
	panel_id VARCHAR(64) NOT NULL, 
	panel_version VARCHAR(16) NOT NULL, 
	source_contract_version VARCHAR(32) NOT NULL, 
	source_kind VARCHAR(48) NOT NULL, 
	stage_complete BOOLEAN NOT NULL, 
	status VARCHAR(36) NOT NULL, 
	reason_code VARCHAR(64), 
	active_attempt_id VARCHAR(36), 
	current_generation INTEGER NOT NULL, 
	current_result_id VARCHAR(36), 
	review_state VARCHAR(32) NOT NULL, 
	review_version INTEGER NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	updated_at VARCHAR(32) NOT NULL,
    current_review_id VARCHAR(36),
    PRIMARY KEY (assessment_id), 
	CONSTRAINT fk_assessment_patient FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_health_profile FOREIGN KEY(health_profile_id, patient_id) REFERENCES health_profile (health_profile_id, patient_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_snapshot_profile_patient FOREIGN KEY(snapshot_id, health_profile_id, patient_id) REFERENCES assessment_snapshot (snapshot_id, health_profile_id, patient_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_assignment FOREIGN KEY(assignment_id) REFERENCES doctor_patient_assignment (assignment_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_consent FOREIGN KEY(consent_id) REFERENCES consent_record (consent_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_reassessment FOREIGN KEY(reassessment_of_id) REFERENCES assessment (assessment_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_assessment_id_assignment UNIQUE (assessment_id, assignment_id), 
	CONSTRAINT ux_assessment_id_patient UNIQUE (assessment_id, patient_id), 
	CONSTRAINT ux_assessment_id_snapshot UNIQUE (assessment_id, snapshot_id), 
	CONSTRAINT ux_assessment_snapshot_id UNIQUE (snapshot_id), 
	CONSTRAINT ux_assessment_active_attempt UNIQUE (active_attempt_id), 
	CONSTRAINT ux_assessment_current_result UNIQUE (current_result_id), 
	CONSTRAINT ck_assessment_reassessment_pair CHECK ((reassessment_of_id IS NULL AND reassessment_reason IS NULL) OR (reassessment_of_id IS NOT NULL AND reassessment_reason IS NOT NULL)), 
	CONSTRAINT ck_assessment_contract_identity CHECK (panel_id = 'da_a2_resting_v1' AND panel_version = '1.0.0' AND source_contract_version = 'term1.c2.intake/v1' AND source_kind IN ('synthetic_demo_patient_manual','synthetic_demo_ocr_confirmed')), 
	CONSTRAINT ck_assessment_generation CHECK (current_generation >= 0), 
	CONSTRAINT ck_assessment_review_state CHECK (review_state IN ('NOT_REVIEWED','ACCEPTED','REJECTED','REASSESSMENT_REQUESTED')), 
	CONSTRAINT ck_assessment_review_version CHECK ((review_state = 'NOT_REVIEWED' AND review_version = 0 AND current_review_id IS NULL) OR (review_state IN ('ACCEPTED','REJECTED','REASSESSMENT_REQUESTED') AND review_version = 1 AND current_review_id IS NOT NULL)), 
	CONSTRAINT ck_assessment_status CHECK (status IN ('DRAFT','INPUT_VALIDATED','INFERENCE_RUNNING','INFERENCE_SUCCEEDED','PENDING_REVIEW','INFERENCE_ABSTAINED','INFERENCE_UNAVAILABLE','INFERENCE_ERROR')), 
	CONSTRAINT ck_assessment_status_reason CHECK (((status = 'INFERENCE_ABSTAINED' AND reason_code IS NOT NULL AND reason_code = 'optional_panel_field_missing' AND stage_complete = 0) OR (status = 'INFERENCE_UNAVAILABLE' AND reason_code IS NOT NULL AND reason_code IN ('real_ai_not_authorized','authorization_withdrawn')) OR (status = 'INFERENCE_ERROR' AND reason_code IS NOT NULL AND reason_code IN ('lease_expired','worker_error','malformed_worker_response','artifact_integrity_failed')) OR (status NOT IN ('INFERENCE_ABSTAINED','INFERENCE_UNAVAILABLE','INFERENCE_ERROR') AND reason_code IS NULL))), 
	CONSTRAINT ck_assessment_pointer CHECK (((status = 'INFERENCE_RUNNING' AND active_attempt_id IS NOT NULL AND current_result_id IS NULL) OR (status IN ('INFERENCE_SUCCEEDED','PENDING_REVIEW') AND active_attempt_id IS NULL AND current_result_id IS NOT NULL) OR (status IN ('DRAFT','INPUT_VALIDATED','INFERENCE_ABSTAINED','INFERENCE_UNAVAILABLE','INFERENCE_ERROR') AND active_attempt_id IS NULL AND current_result_id IS NULL)))
,
    CONSTRAINT ux_assessment_id_current_review UNIQUE (assessment_id, current_review_id),
    CONSTRAINT fk_assessment_current_review
      FOREIGN KEY (assessment_id, current_review_id)
      REFERENCES assessment_review (assessment_id, review_id)
      ON DELETE RESTRICT DEFERRABLE INITIALLY DEFERRED
);

CREATE TABLE assessment_document (
	binding_id VARCHAR(36) NOT NULL, 
	assessment_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	document_id VARCHAR(36) NOT NULL, 
	extraction_id VARCHAR(36), 
	extraction_version INTEGER, 
	document_sha256_at_bind VARCHAR(64) NOT NULL, 
	attachment_role VARCHAR(32) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (binding_id), 
	CONSTRAINT fk_assessment_document_assessment FOREIGN KEY(assessment_id, patient_id) REFERENCES assessment (assessment_id, patient_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_document_document FOREIGN KEY(document_id, patient_id) REFERENCES medical_document (document_id, patient_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_document_extraction FOREIGN KEY(extraction_id, document_id, extraction_version) REFERENCES document_extraction (extraction_id, document_id, extraction_version) ON DELETE RESTRICT, 
	CONSTRAINT ux_assessment_document_pair UNIQUE (assessment_id, document_id), 
	CONSTRAINT ux_assessment_document_ass_binding UNIQUE (assessment_id, binding_id), 
	CONSTRAINT ck_assessment_document_role CHECK (attachment_role IN ('SUPPORTING_REPORT','OCR_SOURCE_REPORT','UNRELATED_LAB_ATTACHMENT')), 
	CONSTRAINT ck_assessment_document_extraction_pair CHECK ((extraction_id IS NULL AND extraction_version IS NULL AND attachment_role != 'OCR_SOURCE_REPORT') OR (extraction_id IS NOT NULL AND extraction_version IS NOT NULL))
);

CREATE TABLE assessment_review (
    review_id VARCHAR(36) NOT NULL,
    assessment_id VARCHAR(36) NOT NULL,
    assignment_id VARCHAR(36) NOT NULL,
    reviewer_user_id VARCHAR(36) NOT NULL,
    decision VARCHAR(32) NOT NULL,
    reason_code VARCHAR(64) NOT NULL,
    rationale VARCHAR(500) NOT NULL,
    idempotency_key_hash VARCHAR(64) NOT NULL,
    recorded_at VARCHAR(32) NOT NULL,
    PRIMARY KEY (review_id),
    CONSTRAINT fk_assessment_review_assignment
      FOREIGN KEY (assessment_id, assignment_id)
      REFERENCES assessment (assessment_id, assignment_id) ON DELETE RESTRICT,
    CONSTRAINT fk_assessment_review_current_pointer
      FOREIGN KEY (assessment_id, review_id)
      REFERENCES assessment (assessment_id, current_review_id)
      ON DELETE RESTRICT DEFERRABLE INITIALLY DEFERRED,
    CONSTRAINT fk_assessment_review_reviewer
      FOREIGN KEY (reviewer_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT,
    CONSTRAINT ck_assessment_review_decision
      CHECK (decision IN ('ACCEPTED','REJECTED','REASSESSMENT_REQUESTED')),
    CONSTRAINT ck_assessment_review_reason CHECK (
      (decision = 'ACCEPTED' AND reason_code = 'REVIEW_COMPLETE') OR
      (decision = 'REJECTED' AND reason_code IN
        ('OUT_OF_SCOPE','UNSUPPORTED_INPUT','DUPLICATE_OR_SUPERSEDED')) OR
      (decision = 'REASSESSMENT_REQUESTED' AND reason_code IN
        ('INPUT_CLARIFICATION_REQUESTED','DOCUMENT_CLARIFICATION_REQUESTED',
         'UPDATED_INFORMATION_REQUESTED'))
    ),
    CONSTRAINT ck_assessment_review_rationale
      CHECK (length(rationale) BETWEEN 1 AND 500),
    CONSTRAINT ck_assessment_review_idempotency_hash
      CHECK (length(idempotency_key_hash) = 64 AND idempotency_key_hash NOT GLOB '*[^0-9a-f]*'),
    CONSTRAINT ux_assessment_review_assessment UNIQUE (assessment_id),
    CONSTRAINT ux_assessment_review_id_assessment UNIQUE (review_id, assessment_id),
    CONSTRAINT ux_assessment_review_ass_assignment_review
      UNIQUE (assessment_id, assignment_id, review_id),
    CONSTRAINT ux_assessment_review_idempotency UNIQUE (idempotency_key_hash)
);

CREATE TABLE assessment_snapshot (
	snapshot_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	health_profile_id VARCHAR(36) NOT NULL, 
	panel_id VARCHAR(64) NOT NULL, 
	panel_version VARCHAR(16) NOT NULL, 
	panel_contract_sha256 VARCHAR(64) NOT NULL, 
	schema_version VARCHAR(32) NOT NULL, 
	schema_sha256 VARCHAR(64) NOT NULL, 
	source_contract_version VARCHAR(32) NOT NULL, 
	source_kind VARCHAR(48) NOT NULL, 
	snapshot_json JSON NOT NULL, 
	snapshot_sha256 VARCHAR(64) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (snapshot_id), 
	CONSTRAINT fk_assessment_snapshot_patient FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_assessment_snapshot_profile FOREIGN KEY(health_profile_id, patient_id) REFERENCES health_profile (health_profile_id, patient_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_snapshot_id_patient UNIQUE (snapshot_id, patient_id), 
	CONSTRAINT ux_snapshot_id_profile_patient UNIQUE (snapshot_id, health_profile_id, patient_id), 
	CONSTRAINT ck_snapshot_source_kind CHECK (source_kind IN ('synthetic_demo_patient_manual','synthetic_demo_ocr_confirmed')), 
	CONSTRAINT ck_snapshot_json_valid CHECK (json_valid(snapshot_json)), 
	CONSTRAINT ck_snapshot_contract_identity CHECK (panel_id = 'da_a2_resting_v1' AND panel_version = '1.0.0' AND panel_contract_sha256 = 'c18ad4cd2cf08f6fefb2e340573760da7000bc1d8eb4ad38783b873c018e57b8' AND schema_version = 'term1.c2.snapshot/v1' AND source_contract_version = 'term1.c2.intake/v1')
);

CREATE TABLE audit_event (
	audit_record_id VARCHAR(36) NOT NULL, 
	observation_record_id VARCHAR(36) NOT NULL, 
	event_id VARCHAR(36) NOT NULL, 
	event_type VARCHAR(64) NOT NULL, 
	path VARCHAR(128) NOT NULL, 
	request_id VARCHAR(36) NOT NULL, 
	payload_sha256 VARCHAR(64) NOT NULL, 
	recorded_at VARCHAR(40) NOT NULL, 
	PRIMARY KEY (audit_record_id), 
	FOREIGN KEY(observation_record_id) REFERENCES monitoring_observation (record_id) ON DELETE RESTRICT, 
	CONSTRAINT uq_audit_event_observation_record UNIQUE (observation_record_id)
);

CREATE TABLE consent_record (
	consent_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	kind VARCHAR(32) NOT NULL, 
	scope VARCHAR(48) NOT NULL, 
	acknowledged_at VARCHAR(32) NOT NULL, 
	revoked_at VARCHAR(32), 
	revoked_reason VARCHAR(64), 
	contract_version VARCHAR(64) NOT NULL, 
	PRIMARY KEY (consent_id), 
	CONSTRAINT ck_consent_record_kind_scope CHECK (kind = 'synthetic_demo' AND scope = 'patient_wide_synthetic_demo'), 
	FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT
);

CREATE TABLE doctor_patient_assignment (
	assignment_id VARCHAR(36) NOT NULL, 
	doctor_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	assigned_at VARCHAR(32) NOT NULL, 
	revoked_at VARCHAR(32), 
	revoked_by_user_id VARCHAR(36), 
	revoked_by_role VARCHAR(16), 
	reason_code VARCHAR(64), 
	PRIMARY KEY (assignment_id), 
	FOREIGN KEY(doctor_id) REFERENCES doctor_profile (doctor_id) ON DELETE RESTRICT, 
	FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT, 
	FOREIGN KEY(revoked_by_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT
);

CREATE TABLE doctor_profile (
	doctor_id VARCHAR(36) NOT NULL, 
	user_id VARCHAR(36) NOT NULL, 
	display_name VARCHAR(128) NOT NULL, 
	active BOOLEAN NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (doctor_id), 
	FOREIGN KEY(user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_doctor_profile_user UNIQUE (user_id)
);

CREATE TABLE document_acknowledgement (
    acknowledgement_id VARCHAR(36) NOT NULL,
    assignment_id VARCHAR(36) NOT NULL,
    assessment_id VARCHAR(36) NOT NULL,
    document_id VARCHAR(36) NOT NULL,
    binding_id VARCHAR(36) NOT NULL,
    extraction_id VARCHAR(36),
    extraction_version INTEGER,
    extraction_event_id VARCHAR(36) NOT NULL,
    actor_user_id VARCHAR(36) NOT NULL,
    acknowledged_at VARCHAR(32) NOT NULL,
    idempotency_key_hash VARCHAR(64) NOT NULL,
    PRIMARY KEY (acknowledgement_id),
    CONSTRAINT fk_doc_ack_assessment_assignment
      FOREIGN KEY (assessment_id, assignment_id)
      REFERENCES assessment (assessment_id, assignment_id) ON DELETE RESTRICT,
    CONSTRAINT fk_doc_ack_binding
      FOREIGN KEY (assessment_id, binding_id)
      REFERENCES assessment_document (assessment_id, binding_id) ON DELETE RESTRICT,
    CONSTRAINT fk_doc_ack_extraction_pair
      FOREIGN KEY (extraction_id, document_id, extraction_version)
      REFERENCES document_extraction (extraction_id, document_id, extraction_version)
      ON DELETE RESTRICT,
    CONSTRAINT fk_doc_ack_event
      FOREIGN KEY (extraction_event_id) REFERENCES extraction_event (event_id)
      ON DELETE RESTRICT DEFERRABLE INITIALLY DEFERRED,
    CONSTRAINT fk_doc_ack_actor
      FOREIGN KEY (actor_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT,
    CONSTRAINT ck_doc_ack_extraction_pair CHECK (
      (extraction_id IS NULL AND extraction_version IS NULL) OR
      (extraction_id IS NOT NULL AND extraction_version IS NOT NULL)
    ),
    CONSTRAINT ck_doc_ack_idempotency_hash
      CHECK (length(idempotency_key_hash) = 64 AND idempotency_key_hash NOT GLOB '*[^0-9a-f]*'),
    CONSTRAINT ux_doc_ack_assignment_assessment_binding
      UNIQUE (assignment_id, assessment_id, binding_id),
    CONSTRAINT ux_doc_ack_event UNIQUE (extraction_event_id),
    CONSTRAINT ux_doc_ack_idempotency UNIQUE (idempotency_key_hash)
);

CREATE TABLE document_extraction (
	extraction_id VARCHAR(36) NOT NULL, 
	document_id VARCHAR(36) NOT NULL, 
	extraction_version INTEGER NOT NULL, 
	document_sha256 VARCHAR(64) NOT NULL, 
	extraction_mode VARCHAR(24) NOT NULL, 
	template_id VARCHAR(64), 
	template_version VARCHAR(16), 
	engine_name VARCHAR(48) NOT NULL, 
	engine_version VARCHAR(64) NOT NULL, 
	extraction_status VARCHAR(32) NOT NULL, 
	is_confirmed BOOLEAN NOT NULL, 
	confirmed_values_sha256 VARCHAR(64), 
	extracted_text_bytes INTEGER NOT NULL, 
	raw_text_sha256 VARCHAR(64), 
	raw_text_excerpt_json JSON NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	confirmed_at VARCHAR(32), 
	confirmed_envelope_json JSON, 
	PRIMARY KEY (extraction_id), 
	CONSTRAINT ux_document_extraction_version UNIQUE (document_id, extraction_version), 
	CONSTRAINT ux_extraction_id_doc_ver UNIQUE (extraction_id, document_id, extraction_version), 
	CONSTRAINT ux_extraction_id_document UNIQUE (extraction_id, document_id), 
	CONSTRAINT ck_document_extraction_version CHECK (extraction_version >= 1), 
	CONSTRAINT ck_document_extraction_mode CHECK (extraction_mode IN ('PDF_TEXT','RASTER_OCR','FAILED')), 
	CONSTRAINT ck_document_extraction_status CHECK (extraction_status IN ('EXTRACTED_DRAFT','NEEDS_MANUAL_REVIEW','UNSUPPORTED_TEMPLATE','CONFIRMED_BY_PATIENT','FAILED')), 
	CONSTRAINT ck_document_extraction_text_bytes CHECK (extracted_text_bytes >= 0 AND extracted_text_bytes <= 1048576), 
	CONSTRAINT ck_document_extraction_confirmation CHECK ((is_confirmed = 1 AND confirmed_values_sha256 IS NOT NULL AND confirmed_envelope_json IS NOT NULL AND confirmed_at IS NOT NULL AND extraction_status = 'CONFIRMED_BY_PATIENT') OR (is_confirmed = 0 AND confirmed_values_sha256 IS NULL AND confirmed_envelope_json IS NULL AND confirmed_at IS NULL AND extraction_status != 'CONFIRMED_BY_PATIENT')), 
	FOREIGN KEY(document_id) REFERENCES medical_document (document_id) ON DELETE RESTRICT
);

CREATE TABLE document_inflight_operation (
	inflight_id VARCHAR(36) NOT NULL, 
	replay_scope VARCHAR(16) NOT NULL, 
	key_hash VARCHAR(64) NOT NULL, 
	actor_binding VARCHAR(80) NOT NULL, 
	operation VARCHAR(64) NOT NULL, 
	target_ref VARCHAR(160) NOT NULL, 
	request_fingerprint VARCHAR(64) NOT NULL, 
	actor_user_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	document_id VARCHAR(36) NOT NULL, 
	state VARCHAR(16) NOT NULL, 
	fence_token INTEGER NOT NULL, 
	lease_owner VARCHAR(36) NOT NULL, 
	lease_expires_at VARCHAR(32) NOT NULL, 
	attempt_count INTEGER NOT NULL, 
	failure_code VARCHAR(64), 
	created_at VARCHAR(32) NOT NULL, 
	updated_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (inflight_id), 
	CONSTRAINT ux_inflight_replay_identity UNIQUE (replay_scope, key_hash, actor_binding, operation, target_ref), 
	CONSTRAINT ux_inflight_document_operation UNIQUE (document_id, operation), 
	CONSTRAINT ck_inflight_state CHECK (state IN ('IN_FLIGHT','FAILED')), 
	CONSTRAINT ck_inflight_fence_token CHECK (fence_token >= 1), 
	CONSTRAINT ck_inflight_attempt_count CHECK (attempt_count >= 1), 
	FOREIGN KEY(actor_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT, 
	FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT, 
	FOREIGN KEY(document_id) REFERENCES medical_document (document_id) ON DELETE RESTRICT
);

CREATE TABLE durable_idempotency (
	replay_id VARCHAR(36) NOT NULL, 
	replay_scope VARCHAR(16) NOT NULL, 
	key_hash VARCHAR(64) NOT NULL, 
	actor_binding VARCHAR(96) NOT NULL, 
	operation VARCHAR(96) NOT NULL, 
	target_ref VARCHAR(64) NOT NULL, 
	request_fingerprint VARCHAR(64) NOT NULL, 
	secret_fingerprints_json JSON NOT NULL, 
	response_public_json JSON NOT NULL, 
	status_code INTEGER NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	expires_at VARCHAR(32) NOT NULL, 
	secret_disclosed BOOLEAN NOT NULL, 
	PRIMARY KEY (replay_id), 
	CONSTRAINT ck_durable_idempotency_scope CHECK (replay_scope IN ('user','anonymous')), 
	CONSTRAINT ux_durable_idempotency_identity UNIQUE (replay_scope, key_hash, actor_binding, operation, target_ref)
);

CREATE TABLE extraction_event (
	event_id VARCHAR(36) NOT NULL, 
	document_id VARCHAR(36) NOT NULL, 
	extraction_id VARCHAR(36), 
	extraction_version INTEGER, 
	event_type VARCHAR(32) NOT NULL, 
	actor_user_id VARCHAR(36) NOT NULL, 
	actor_role VARCHAR(16) NOT NULL, 
	field_diffs_json JSON NOT NULL, 
	recorded_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (event_id), 
	CONSTRAINT fk_extraction_event_extraction FOREIGN KEY(extraction_id, document_id, extraction_version) REFERENCES document_extraction (extraction_id, document_id, extraction_version) ON DELETE RESTRICT, 
	CONSTRAINT ck_extraction_event_type CHECK (event_type IN ('UPLOADED','EXTRACTED','EXTRACTION_FAILED','PATIENT_EDITED','PATIENT_CONFIRMED','EDITED_AND_CONFIRMED','DOCTOR_ACKNOWLEDGED')), 
	CONSTRAINT ck_extraction_event_pair CHECK ((extraction_id IS NULL AND extraction_version IS NULL) OR (extraction_id IS NOT NULL AND extraction_version IS NOT NULL)), 
	FOREIGN KEY(document_id) REFERENCES medical_document (document_id) ON DELETE RESTRICT, 
	FOREIGN KEY(actor_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT
);

CREATE TABLE extraction_field (
	field_record_id VARCHAR(36) NOT NULL, 
	extraction_id VARCHAR(36) NOT NULL, 
	document_id VARCHAR(36) NOT NULL, 
	field_name VARCHAR(64) NOT NULL, 
	page_number INTEGER NOT NULL, 
	region_json JSON, 
	raw_value_text VARCHAR(128), 
	parsed_value_json JSON, 
	confirmed_value_json JSON, 
	unit VARCHAR(32), 
	confidence FLOAT, 
	parse_status VARCHAR(32) NOT NULL, 
	conflict_flag BOOLEAN NOT NULL, 
	field_provenance VARCHAR(40) NOT NULL, 
	confirmed_unit VARCHAR(32), 
	missing_reason VARCHAR(32), 
	PRIMARY KEY (field_record_id), 
	CONSTRAINT fk_extraction_field_parent FOREIGN KEY(extraction_id, document_id) REFERENCES document_extraction (extraction_id, document_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_extraction_field_name UNIQUE (extraction_id, field_name), 
	CONSTRAINT ck_extraction_field_page CHECK (page_number >= 1 AND page_number <= 3), 
	CONSTRAINT ck_extraction_field_parse_status CHECK (parse_status IN ('PARSED','LOW_CONFIDENCE','CONFLICT_REVIEW_REQUIRED','INVALID_VALUE','MISSING','UNRELATED_IGNORED')), 
	CONSTRAINT ck_extraction_field_provenance CHECK (field_provenance IN ('OCR_EXTRACTED_UNCONFIRMED','OCR_EXTRACTED_PATIENT_CONFIRMED','PATIENT_ENTERED_FROM_OCR_DRAFT','UNRELATED_NON_MODEL_FIELD')), 
	CONSTRAINT ck_extraction_field_missing_reason CHECK (missing_reason IS NULL OR missing_reason IN ('not_measured','not_available_at_time','unknown','not_provided')), 
	FOREIGN KEY(document_id) REFERENCES medical_document (document_id) ON DELETE RESTRICT
);

CREATE TABLE follow_up_message (
    message_id VARCHAR(36) NOT NULL,
    assessment_id VARCHAR(36) NOT NULL,
    assignment_id VARCHAR(36) NOT NULL,
    review_id VARCHAR(36) NOT NULL,
    author_user_id VARCHAR(36) NOT NULL,
    body VARCHAR(2000) NOT NULL,
    prescription_json JSON,
    idempotency_key_hash VARCHAR(64) NOT NULL,
    created_at VARCHAR(32) NOT NULL,
    PRIMARY KEY (message_id),
    CONSTRAINT fk_follow_up_review_scope
      FOREIGN KEY (assessment_id, assignment_id, review_id)
      REFERENCES assessment_review (assessment_id, assignment_id, review_id)
      ON DELETE RESTRICT,
    CONSTRAINT fk_follow_up_author
      FOREIGN KEY (author_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT,
    CONSTRAINT ck_follow_up_body CHECK (length(body) BETWEEN 1 AND 2000),
    CONSTRAINT ck_follow_up_prescription_json
      CHECK (prescription_json IS NULL OR json_valid(prescription_json)),
    CONSTRAINT ck_follow_up_idempotency_hash
      CHECK (length(idempotency_key_hash) = 64 AND idempotency_key_hash NOT GLOB '*[^0-9a-f]*'),
    CONSTRAINT ux_follow_up_review UNIQUE (review_id),
    CONSTRAINT ux_follow_up_message_assessment_review
      UNIQUE (message_id, assessment_id, review_id),
    CONSTRAINT ux_follow_up_idempotency UNIQUE (idempotency_key_hash)
);

CREATE TABLE health_profile (
	health_profile_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	version_number INTEGER NOT NULL, 
	status VARCHAR(24) NOT NULL, 
	superseded_at VARCHAR(32), 
	panel_id VARCHAR(64) NOT NULL, 
	panel_version VARCHAR(16) NOT NULL, 
	schema_version VARCHAR(32) NOT NULL, 
	fields_json JSON NOT NULL, 
	provenance_json JSON NOT NULL, 
	profile_sha256 VARCHAR(64) NOT NULL, 
	actor_user_id VARCHAR(36) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (health_profile_id), 
	CONSTRAINT fk_health_profile_patient FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_health_profile_actor FOREIGN KEY(actor_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT, 
	CONSTRAINT ck_health_profile_version CHECK (version_number >= 1), 
	CONSTRAINT ux_health_profile_patient_version UNIQUE (patient_id, version_number), 
	CONSTRAINT ux_health_profile_id_patient UNIQUE (health_profile_id, patient_id), 
	CONSTRAINT ck_health_profile_status CHECK (status IN ('DRAFT','COMPLETE','SUPERSEDED')), 
	CONSTRAINT ck_health_profile_supersession CHECK ((status = 'SUPERSEDED' AND superseded_at IS NOT NULL) OR (status IN ('DRAFT','COMPLETE') AND superseded_at IS NULL))
);

CREATE TABLE "identity_key_check" (
	check_id VARCHAR(36) NOT NULL, 
	purpose VARCHAR(32) NOT NULL, 
	key_id VARCHAR(64) NOT NULL, 
	key_check_hash VARCHAR(64) NOT NULL, 
	alg VARCHAR(32) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	activated_at VARCHAR(32) NOT NULL, 
	retired_at VARCHAR(32), 
	PRIMARY KEY (check_id), 
	CONSTRAINT ux_identity_key_check_purpose_key UNIQUE (purpose, key_id), 
	CONSTRAINT ux_identity_key_check_purpose_hash UNIQUE (purpose, key_check_hash), 
	CONSTRAINT ck_identity_key_check_purpose CHECK (purpose IN ('identity_match','subject_canonical','pepper_binding'))
);

CREATE TABLE inference_attempt (
	attempt_id VARCHAR(36) NOT NULL, 
	assessment_id VARCHAR(36) NOT NULL, 
	generation INTEGER NOT NULL, 
	attempt_idempotency_hash VARCHAR(64) NOT NULL, 
	worker_id VARCHAR(64) NOT NULL, 
	fence_token VARCHAR(64) NOT NULL, 
	state VARCHAR(36) NOT NULL, 
	reason_code VARCHAR(64), 
	leased_at VARCHAR(32) NOT NULL, 
	lease_until VARCHAR(32) NOT NULL, 
	completed_at VARCHAR(32), 
	PRIMARY KEY (attempt_id), 
	CONSTRAINT fk_inference_attempt_assessment FOREIGN KEY(assessment_id) REFERENCES assessment (assessment_id) ON DELETE RESTRICT, 
	CONSTRAINT ck_inference_attempt_generation CHECK (generation >= 0), 
	CONSTRAINT ck_inference_attempt_lease_order CHECK (lease_until > leased_at), 
	CONSTRAINT ck_inference_attempt_state CHECK (state IN ('INFERENCE_RUNNING','INFERENCE_SUCCEEDED','INFERENCE_ABSTAINED','INFERENCE_UNAVAILABLE','INFERENCE_ERROR')), 
	CONSTRAINT ck_inference_attempt_state_reason CHECK ((state = 'INFERENCE_RUNNING' AND reason_code IS NULL AND completed_at IS NULL) OR (state = 'INFERENCE_SUCCEEDED' AND reason_code IS NULL AND completed_at IS NOT NULL) OR (state = 'INFERENCE_ABSTAINED' AND reason_code IS NOT NULL AND reason_code = 'optional_panel_field_missing' AND completed_at IS NOT NULL) OR (state = 'INFERENCE_UNAVAILABLE' AND reason_code IS NOT NULL AND reason_code IN ('real_ai_not_authorized','authorization_withdrawn') AND completed_at IS NOT NULL) OR (state = 'INFERENCE_ERROR' AND reason_code IS NOT NULL AND reason_code IN ('lease_expired','worker_error','malformed_worker_response','artifact_integrity_failed') AND completed_at IS NOT NULL)), 
	CONSTRAINT ux_inference_attempt_assessment_gen UNIQUE (assessment_id, generation), 
	CONSTRAINT ux_inference_attempt_idempotency UNIQUE (assessment_id, attempt_idempotency_hash), 
	CONSTRAINT ux_inference_attempt_id_gen_pair UNIQUE (assessment_id, attempt_id, generation)
);

CREATE TABLE inference_result (
	result_id VARCHAR(36) NOT NULL, 
	assessment_id VARCHAR(36) NOT NULL, 
	attempt_id VARCHAR(36) NOT NULL, 
	generation INTEGER NOT NULL, 
	snapshot_id VARCHAR(36) NOT NULL, 
	snapshot_sha256 VARCHAR(64) NOT NULL, 
	schema_version VARCHAR(32) NOT NULL, 
	panel_id VARCHAR(64) NOT NULL, 
	panel_version VARCHAR(16) NOT NULL, 
	panel_contract_sha256 VARCHAR(64) NOT NULL, 
	source_contract_version VARCHAR(32) NOT NULL, 
	source_kind VARCHAR(48) NOT NULL, 
	model_id VARCHAR(64) NOT NULL, 
	model_version VARCHAR(32) NOT NULL, 
	protocol_id VARCHAR(64) NOT NULL, 
	execution_profile VARCHAR(48) NOT NULL, 
	bundle_dir_name VARCHAR(128) NOT NULL, 
	manifest_sha256 VARCHAR(64) NOT NULL, 
	source_sha256 VARCHAR(64) NOT NULL, 
	model_joblib_sha256 VARCHAR(64) NOT NULL, 
	preprocessing_json_sha256 VARCHAR(64) NOT NULL, 
	calibration_json_sha256 VARCHAR(64) NOT NULL, 
	shap_background_sha256 VARCHAR(64) NOT NULL, 
	evaluation_summary_sha256 VARCHAR(64) NOT NULL, 
	protocol_md_sha256 VARCHAR(64) NOT NULL, 
	serving_eligibility VARCHAR(32) NOT NULL, 
	clinical_use_authorized BOOLEAN NOT NULL, 
	raw_model_score FLOAT NOT NULL, 
	raw_model_log_odds FLOAT, 
	calibrated_research_score FLOAT NOT NULL, 
	calibrated_log_odds FLOAT NOT NULL, 
	calibration_meta_json JSON NOT NULL, 
	shap_json JSON NOT NULL, 
	lime_status VARCHAR(32) NOT NULL, 
	lime_json JSON, 
	lime_meta_json JSON NOT NULL, 
	fold_dispersion_json JSON NOT NULL, 
	limitations_json JSON NOT NULL, 
	result_sha256 VARCHAR(64) NOT NULL, 
	published_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (result_id), 
	CONSTRAINT fk_inference_result_assessment FOREIGN KEY(assessment_id, snapshot_id) REFERENCES assessment (assessment_id, snapshot_id) ON DELETE RESTRICT, 
	CONSTRAINT fk_inference_result_attempt FOREIGN KEY(assessment_id, attempt_id, generation) REFERENCES inference_attempt (assessment_id, attempt_id, generation) ON DELETE RESTRICT, 
	CONSTRAINT fk_inference_result_snapshot FOREIGN KEY(snapshot_id) REFERENCES assessment_snapshot (snapshot_id) ON DELETE RESTRICT, 
	CONSTRAINT ck_inference_result_generation CHECK (generation >= 0), 
	CONSTRAINT ux_inference_result_attempt UNIQUE (attempt_id), 
	CONSTRAINT ux_inference_result_ass_snap_res UNIQUE (assessment_id, snapshot_id, result_id), 
	CONSTRAINT ck_inference_result_serving_eligibility CHECK (serving_eligibility = 'RESEARCH_ONLY'), 
	CONSTRAINT ck_inference_result_clinical_use CHECK (clinical_use_authorized = 0)
);

CREATE TABLE invitation_attempt (
	attempt_id VARCHAR(36) NOT NULL, 
	invitation_id VARCHAR(36), 
	bucket_key_hash VARCHAR(64) NOT NULL, 
	outcome_code VARCHAR(32) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (attempt_id), 
	FOREIGN KEY(invitation_id) REFERENCES patient_invitation (invitation_id) ON DELETE RESTRICT
);

CREATE TABLE invitation_redemption (
	redemption_id VARCHAR(36) NOT NULL, 
	invitation_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	assignment_id VARCHAR(36) NOT NULL, 
	redeemed_at VARCHAR(32) NOT NULL, 
	flow VARCHAR(16) NOT NULL, 
	PRIMARY KEY (redemption_id), 
	CONSTRAINT ck_invitation_redemption_flow CHECK (flow IN ('register','link')), 
	FOREIGN KEY(invitation_id) REFERENCES patient_invitation (invitation_id) ON DELETE RESTRICT, 
	FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT, 
	FOREIGN KEY(assignment_id) REFERENCES doctor_patient_assignment (assignment_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_invitation_redemption_invitation UNIQUE (invitation_id)
);

CREATE TABLE login_attempt (
	attempt_id VARCHAR(36) NOT NULL, 
	bucket_kind VARCHAR(16) NOT NULL, 
	bucket_key_hash VARCHAR(64) NOT NULL, 
	outcome VARCHAR(16) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (attempt_id), 
	CONSTRAINT ck_login_attempt_bucket_kind CHECK (bucket_kind IN ('account','source'))
);

CREATE TABLE medical_document (
	document_id VARCHAR(36) NOT NULL, 
	patient_id VARCHAR(36) NOT NULL, 
	uploaded_by_user_id VARCHAR(36) NOT NULL, 
	document_kind VARCHAR(48) NOT NULL, 
	fixture_template_id VARCHAR(64) NOT NULL, 
	fixture_file_sha256 VARCHAR(64) NOT NULL, 
	original_filename_sanitized VARCHAR(128) NOT NULL, 
	declared_media_type VARCHAR(64) NOT NULL, 
	byte_size INTEGER NOT NULL, 
	page_count INTEGER NOT NULL, 
	content_sha256 VARCHAR(64), 
	storage_key VARCHAR(160) NOT NULL, 
	upload_status VARCHAR(24) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	pixel_width INTEGER, 
	pixel_height INTEGER, 
	staging_key VARCHAR(200), 
	reclaim_at VARCHAR(32), 
	validated_at VARCHAR(32), 
	PRIMARY KEY (document_id), 
	CONSTRAINT ux_medical_document_id_patient UNIQUE (document_id, patient_id), 
	CONSTRAINT ux_medical_document_storage_key UNIQUE (storage_key), 
	CONSTRAINT ck_medical_document_kind CHECK (document_kind IN ('RESTING_CARDIAC_DEMO_REPORT','UNRELATED_LAB_DEMO_REPORT')), 
	CONSTRAINT ck_medical_document_upload_status CHECK (upload_status IN ('PENDING_SCAN','STORED','UPLOAD_FAILED','SUPERSEDED')), 
	CONSTRAINT ck_medical_document_media_type CHECK (declared_media_type IN ('application/pdf','image/png','image/jpeg')), 
	CONSTRAINT ck_medical_document_byte_size CHECK (byte_size >= 0 AND byte_size <= 5242880), 
	CONSTRAINT ck_medical_document_page_count CHECK (page_count >= 0 AND page_count <= 3), 
	FOREIGN KEY(patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT, 
	FOREIGN KEY(uploaded_by_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT
);

CREATE TABLE monitoring_metric (
	metric_record_id VARCHAR(36) NOT NULL, 
	observation_record_id VARCHAR(36) NOT NULL, 
	ordinal INTEGER NOT NULL, 
	metric_id VARCHAR(64) NOT NULL, 
	value_json JSON NOT NULL, 
	unit VARCHAR(32) NOT NULL, 
	recorded_at VARCHAR(40), 
	quality_note VARCHAR(200), 
	PRIMARY KEY (metric_record_id), 
	FOREIGN KEY(observation_record_id) REFERENCES monitoring_observation (record_id) ON DELETE RESTRICT, 
	CONSTRAINT uq_monitoring_metric_observation_ordinal UNIQUE (observation_record_id, ordinal)
);

CREATE TABLE monitoring_observation (
	record_id VARCHAR(36) NOT NULL, 
	observation_id VARCHAR(36) NOT NULL, 
	request_id VARCHAR(36) NOT NULL, 
	patient_ref VARCHAR(128) NOT NULL, 
	consent_id VARCHAR(128) NOT NULL, 
	observed_at VARCHAR(40) NOT NULL, 
	source VARCHAR(32) NOT NULL, 
	source_detail VARCHAR(200), 
	recorded_at VARCHAR(40) NOT NULL, 
	PRIMARY KEY (record_id)
);

CREATE TABLE notification_record (
    notification_id VARCHAR(36) NOT NULL,
    recipient_user_id VARCHAR(36) NOT NULL,
    patient_id VARCHAR(36) NOT NULL,
    assessment_id VARCHAR(36) NOT NULL,
    review_id VARCHAR(36) NOT NULL,
    message_id VARCHAR(36),
    notification_type VARCHAR(48) NOT NULL,
    system_event_key VARCHAR(36),
    idempotency_key_hash VARCHAR(64) NOT NULL,
    delivery_state VARCHAR(16) NOT NULL,
    version INTEGER NOT NULL,
    created_at VARCHAR(32) NOT NULL,
    read_at VARCHAR(32),
    PRIMARY KEY (notification_id),
    CONSTRAINT fk_notification_assessment_patient
      FOREIGN KEY (assessment_id, patient_id)
      REFERENCES assessment (assessment_id, patient_id) ON DELETE RESTRICT,
    CONSTRAINT fk_notification_review_source
      FOREIGN KEY (assessment_id, review_id)
      REFERENCES assessment_review (assessment_id, review_id) ON DELETE RESTRICT,
    CONSTRAINT fk_notification_follow_up_source
      FOREIGN KEY (message_id, assessment_id, review_id)
      REFERENCES follow_up_message (message_id, assessment_id, review_id) ON DELETE RESTRICT,
    CONSTRAINT fk_notification_recipient
      FOREIGN KEY (recipient_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT,
    CONSTRAINT fk_notification_patient
      FOREIGN KEY (patient_id) REFERENCES patient_profile (patient_id) ON DELETE RESTRICT,
    CONSTRAINT ck_notification_type
      CHECK (notification_type IN ('FOLLOW_UP_AVAILABLE','system_review_recorded')),
    CONSTRAINT ck_notification_source_kind CHECK (
      (notification_type = 'FOLLOW_UP_AVAILABLE' AND message_id IS NOT NULL
       AND system_event_key IS NULL) OR
      (notification_type = 'system_review_recorded' AND message_id IS NULL
       AND system_event_key IS NOT NULL)
    ),
    CONSTRAINT ck_notification_state
      CHECK (delivery_state IN ('PENDING','DELIVERED','READ')),
    CONSTRAINT ck_notification_version CHECK (version BETWEEN 0 AND 2),
    CONSTRAINT ck_notification_state_version_pair CHECK (
      (delivery_state = 'PENDING' AND version = 0 AND read_at IS NULL) OR
      (delivery_state = 'DELIVERED' AND version = 1 AND read_at IS NULL) OR
      (delivery_state = 'READ' AND version IN (1,2) AND read_at IS NOT NULL)
    ),
    CONSTRAINT ck_notification_idempotency_hash
      CHECK (length(idempotency_key_hash) = 64 AND idempotency_key_hash NOT GLOB '*[^0-9a-f]*'),
    CONSTRAINT ux_notification_message UNIQUE (message_id),
    CONSTRAINT ux_notification_system_event UNIQUE (system_event_key),
    CONSTRAINT ux_notification_idempotency UNIQUE (idempotency_key_hash)
);

CREATE TABLE patient_identity (
	identity_id VARCHAR(36) NOT NULL, 
	identifier_key_id VARCHAR(64) NOT NULL, 
	identifier_hmac VARCHAR(64) NOT NULL, 
	canonical_subject_id VARCHAR(64) NOT NULL, 
	subject_label VARCHAR(32) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (identity_id), 
	CONSTRAINT ux_patient_identity_hmac UNIQUE (identifier_hmac), 
	CONSTRAINT ux_patient_identity_subject UNIQUE (canonical_subject_id)
);

CREATE TABLE patient_invitation (
	invitation_id VARCHAR(36) NOT NULL, 
	visit_id VARCHAR(36) NOT NULL, 
	issued_by_user_id VARCHAR(36) NOT NULL, 
	token_verifier_sha256 VARCHAR(64) NOT NULL, 
	subject_identifier_hmac VARCHAR(64) NOT NULL, 
	identifier_key_id VARCHAR(64) NOT NULL, 
	issued_at VARCHAR(32) NOT NULL, 
	expires_at VARCHAR(32) NOT NULL, 
	consumed_at VARCHAR(32), 
	revoked_at VARCHAR(32), 
	attempt_count INTEGER NOT NULL, 
	max_attempts INTEGER NOT NULL, 
	revoked_reason VARCHAR(64), 
	PRIMARY KEY (invitation_id), 
	CONSTRAINT ck_patient_invitation_not_consumed_and_revoked CHECK (consumed_at IS NULL OR revoked_at IS NULL), 
	CONSTRAINT ck_patient_invitation_attempts CHECK (attempt_count >= 0 AND max_attempts >= 1 AND attempt_count <= max_attempts), 
	FOREIGN KEY(visit_id) REFERENCES verified_visit (visit_id) ON DELETE RESTRICT, 
	FOREIGN KEY(issued_by_user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_patient_invitation_verifier UNIQUE (token_verifier_sha256)
);

CREATE TABLE patient_profile (
	patient_id VARCHAR(36) NOT NULL, 
	user_id VARCHAR(36) NOT NULL, 
	patient_identity_id VARCHAR(36) NOT NULL, 
	display_label VARCHAR(128) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (patient_id), 
	FOREIGN KEY(user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT, 
	FOREIGN KEY(patient_identity_id) REFERENCES patient_identity (identity_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_patient_profile_user UNIQUE (user_id), 
	CONSTRAINT ux_patient_profile_identity UNIQUE (patient_identity_id)
);

CREATE TABLE session (
	session_id VARCHAR(36) NOT NULL, 
	user_id VARCHAR(36) NOT NULL, 
	token_verifier_sha256 VARCHAR(64) NOT NULL, 
	session_key_id VARCHAR(64) NOT NULL, 
	created_at VARCHAR(32) NOT NULL, 
	expires_at VARCHAR(32) NOT NULL, 
	last_seen_at VARCHAR(32) NOT NULL, 
	revoked_at VARCHAR(32), 
	revoked_reason VARCHAR(64), 
	PRIMARY KEY (session_id), 
	FOREIGN KEY(user_id) REFERENCES user_account (user_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_session_token_verifier UNIQUE (token_verifier_sha256)
);

CREATE TABLE user_account (
	user_id VARCHAR(36) NOT NULL, 
	email_norm VARCHAR(254) NOT NULL, 
	role VARCHAR(16) NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	password_alg VARCHAR(32) NOT NULL, 
	password_version INTEGER NOT NULL, 
	password_iterations INTEGER NOT NULL, 
	password_salt_b64 VARCHAR(64) NOT NULL, 
	password_verifier_b64 VARCHAR(64) NOT NULL, 
	password_change_required BOOLEAN NOT NULL, 
	status_reason_code VARCHAR(64), 
	created_at VARCHAR(32) NOT NULL, 
	password_changed_at VARCHAR(32), 
	status_changed_at VARCHAR(32), 
	last_login_at VARCHAR(32), 
	PRIMARY KEY (user_id), 
	CONSTRAINT ck_user_account_role CHECK (role IN ('admin','doctor','patient')), 
	CONSTRAINT ck_user_account_status CHECK (status IN ('ACTIVE','SUSPENDED','DISABLED')), 
	CONSTRAINT ck_user_account_kdf_parameters CHECK (password_iterations >= 1 AND password_version >= 1), 
	CONSTRAINT ux_user_account_email_norm UNIQUE (email_norm)
);

CREATE TABLE verified_visit (
	visit_id VARCHAR(36) NOT NULL, 
	doctor_id VARCHAR(36) NOT NULL, 
	visit_ref VARCHAR(128) NOT NULL, 
	subject_identifier_hmac VARCHAR(64) NOT NULL, 
	identifier_key_id VARCHAR(64) NOT NULL, 
	subject_label VARCHAR(32) NOT NULL, 
	asserted_visit_at VARCHAR(32) NOT NULL, 
	attested_at VARCHAR(32) NOT NULL, 
	attestation_code VARCHAR(64) NOT NULL, 
	note_code VARCHAR(64), 
	PRIMARY KEY (visit_id), 
	CONSTRAINT ck_verified_visit_attestation CHECK (attestation_code IN ('PRIOR_IN_PERSON_VISIT_DEMO','PRIOR_TELEHEALTH_VISIT_DEMO')), 
	FOREIGN KEY(doctor_id) REFERENCES doctor_profile (doctor_id) ON DELETE RESTRICT, 
	CONSTRAINT ux_verified_visit_doctor_ref UNIQUE (doctor_id, visit_ref)
);

CREATE TABLE workflow_audit_event (
	audit_id VARCHAR(36) NOT NULL, 
	event_type VARCHAR(48) NOT NULL, 
	actor_user_id VARCHAR(36), 
	subject_type VARCHAR(40) NOT NULL, 
	subject_id VARCHAR(36), 
	request_id VARCHAR(36), 
	code VARCHAR(48), 
	outcome VARCHAR(16) NOT NULL, 
	payload_sha256 VARCHAR(64) NOT NULL, 
	recorded_at VARCHAR(32) NOT NULL, 
	PRIMARY KEY (audit_id), 
	CONSTRAINT ck_workflow_audit_outcome CHECK (outcome IN ('SUCCESS','FAILED','DENIED','NOT_FOUND','CONFLICT','RATE_LIMITED'))
);
