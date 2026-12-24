"""Creates a demo doctor and a patient invitation on the LOCAL demo backend.

Usage:  python make_invite.py "<RUN_ROOT>" <PORT>
"""
import datetime
import json
import random
import sys
import time
import urllib.error
import urllib.request
import uuid

run_root, port = sys.argv[1], sys.argv[2]
base = f"http://127.0.0.1:{port}"


def post(path, body, token=None):
    request = urllib.request.Request(base + path, data=json.dumps(body).encode())
    request.add_header("Content-Type", "application/json")
    request.add_header("Idempotency-Key", str(uuid.uuid4()))
    if token:
        request.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(request) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        sys.exit(f"{path} failed: {error.code} {error.read().decode()}")


def login(email, password):
    return post("/v1/auth/login", {"email": email, "password": password})["session_token"]


with open(f"{run_root}/credentials.json", encoding="utf-8") as file:
    admin = json.load(file)

stamp = int(time.time())
doctor_email = f"doctor{stamp}@cardioassist.local"
doctor_password = "Doctor-pass-123456"
subject = f"DEMO-ID-{random.randint(100000, 999999)}"

admin_token = login(admin["admin_email"], admin["admin_password"])
doctor = post(
    "/v1/admin/doctors",
    {"email": doctor_email, "display_name": "Dr Demo",
     "temp_password_policy": "one_time_secret"},
    admin_token,
)
temporary = login(doctor_email, doctor["temp_secret"])
post("/v1/me/password",
     {"current_password": doctor["temp_secret"], "new_password": doctor_password},
     temporary)
doctor_token = login(doctor_email, doctor_password)

visit_time = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=30)
visit = post(
    "/v1/doctor/verified-visits",
    {"visit_ref": f"VISIT-{stamp}", "subject_identifier": subject,
     "asserted_visit_at": visit_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
     "attestation_code": "PRIOR_IN_PERSON_VISIT_DEMO"},
    doctor_token,
)
invite = post(f"/v1/doctor/verified-visits/{visit['visit_id']}/invitations",
              {"subject_identifier": subject}, doctor_token)

print("\n--- Use these on the Create Account screen ---")
print("Access code        :", invite["access_code"])
print("Patient identifier :", subject)
print("Email (any name)   : patient%d@cardioassist.local" % stamp)
print("Password           : Patient-pass-123456")
print("\nDoctor login:", doctor_email, "/", doctor_password)