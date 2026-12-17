"""Rebuild exambank/manifest.json from subjects/*/*.json. Usage: python3 build_manifest.py <exambank_root>"""
import json, os, sys, glob, datetime

bank = sys.argv[1]
ORDER = ["PATHO", "BLOOD", "MOLECULAR", "MICRO", "BIOCHEM", "IMMUNO"]
subjects = []
for d in sorted(glob.glob(os.path.join(bank, "subjects", "*")), key=lambda p: ORDER.index(os.path.basename(p)) if os.path.basename(p) in ORDER else 99):
    exams = []
    name = None
    for f in sorted(glob.glob(os.path.join(d, "*.json")), reverse=True):
        e = json.load(open(f))
        name = e["subject_name"]
        qs = e["questions"]
        exams.append({
            "file": os.path.relpath(f, bank),
            "exam_id": e["exam_id"], "year_roc": e["year_roc"], "year_ad": e["year_ad"], "session": e["session"],
            "question_count": e["question_count"], "active_count": e["active_count"],
            "media_count": sum(len(q["media"]) for q in qs),
            "explanations": {s: sum(1 for q in qs if q["explanation"]["status"] == s) for s in ("approved", "draft", "none")},
        })
    subjects.append({"code": os.path.basename(d), "name": name,
                     "active_total": sum(x["active_count"] for x in exams), "exams": exams})
manifest = {
    "schema_version": "exambank-v1",
    "updated_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds"),
    "subjects": subjects,
}
json.dump(manifest, open(os.path.join(bank, "manifest.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps([(s["code"], s["active_total"], len(s["exams"])) for s in subjects], ensure_ascii=False))
