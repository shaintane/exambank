"""Convert a subject's v2 source (source/<year>/session_<n>/questions.json) to exambank-v1.

Usage: python3 convert_v2.py <v2_root> <exambank_root> <SUBJECT_CODE> [fixes.json] [excluded.json]
"""
import json, os, re, shutil, sys, glob

v2, bank, code = sys.argv[1], sys.argv[2], sys.argv[3]
fixes = json.load(open(sys.argv[4])) if len(sys.argv) > 4 and os.path.exists(sys.argv[4]) else {}
excluded = json.load(open(sys.argv[5])) if len(sys.argv) > 5 and os.path.exists(sys.argv[5]) else {}

subj_dir = os.path.join(bank, "subjects", code)
os.makedirs(subj_dir, exist_ok=True)
LETTERS = ["A", "B", "C", "D"]


def clean(s):
    return re.sub(r"[ \t]*\n[ \t]*", "", s.replace("\xa0", " ")).strip() if isinstance(s, str) else s


for qfile in sorted(glob.glob(os.path.join(v2, "source", "*", "session_*", "questions.json"))):
    meta = json.load(open(os.path.join(os.path.dirname(qfile), "metadata.json")))
    year_ad, sess = meta["year_ad"], meta["session"]
    tag = f"{year_ad}-{sess}"
    out = []
    for q in json.load(open(qfile)):
        qid = q["question_id"]
        n = q["question_number"]
        opts = {k: clean(v) for k, v in q["options"].items()}
        stem = clean(q["question"])
        applied = []
        for fx in fixes.get(qid, []):
            target = stem if fx["field"] == "stem" else opts[fx["field"]]
            assert fx["from"] in target, (qid, fx)
            new = target.replace(fx["from"], fx["to"], 1)
            if fx["field"] == "stem":
                stem = new
            else:
                opts[fx["field"]] = new
            applied.append({"field": fx["field"], "from": fx["from"], "to": fx["to"], "reason": fx["reason"]})
        a = q["answer"]
        note = a.get("correction_note")
        acc = list(a["accepted"])
        override = fixes.get(qid + "#answer")
        if override:
            acc, scoring, note = override["accepted"], override["scoring"], override["note"]
        elif note and "一律給分" in note:
            acc, scoring = LETTERS[:], "all_accepted"
        else:
            scoring = "single" if len(acc) == 1 else "multiple_accepted"
        media = []
        for i, m in enumerate(q.get("media", []), 1):
            src = os.path.join(v2, m["file"])
            ext = os.path.splitext(src)[1]
            rel = f"media/{tag}/Q{n:03d}-{i}{ext}"
            os.makedirs(os.path.join(subj_dir, "media", tag), exist_ok=True)
            shutil.copyfile(src, os.path.join(subj_dir, rel))
            media.append({"file": rel, "role": "stem"})
        out.append({
            "id": qid, "number": n, "status": "active", "exclude_reason": None,
            "stem": stem, "options": opts,
            "answer": {"accepted": acc, "original": a["original"], "scoring": scoring,
                       "corrected": a["corrected"], "correction_note": note},
            "media": media,
            "explanation": {"text": "", "status": "none", "reviewed_by": None, "reviewed_at": None},
            "tags": {"chapter": None, "topic": None},
            "fixes": applied,
        })
    for n_str, reason in excluded.get(tag, {}).items():
        n = int(n_str)
        out.append({
            "id": f"MT-{tag}-{code}-{n:03d}", "number": n, "status": "excluded", "exclude_reason": reason,
            "stem": None, "options": {}, "answer": None, "media": [],
            "explanation": {"text": "", "status": "none", "reviewed_by": None, "reviewed_at": None},
            "tags": {"chapter": None, "topic": None}, "fixes": [],
        })
    out.sort(key=lambda x: x["number"])
    exam = {
        "schema_version": "exambank-v1",
        "exam_id": f"MT-{tag}-{code}",
        "subject_code": code,
        "subject_name": meta["subject_name"],
        "year_roc": meta["year_roc"], "year_ad": year_ad, "session": sess,
        "question_count": len(out),
        "active_count": sum(1 for x in out if x["status"] == "active"),
        "questions": out,
    }
    path = os.path.join(subj_dir, f"{tag}.json")
    # keep explanations already written in an existing file
    if os.path.exists(path):
        old = {x["id"]: x for x in json.load(open(path))["questions"]}
        for x in out:
            if x["id"] in old and old[x["id"]]["explanation"]["status"] != "none":
                x["explanation"] = old[x["id"]]["explanation"]
                x["tags"] = old[x["id"]]["tags"]
    json.dump(exam, open(path, "w"), ensure_ascii=False, indent=1)
    print(path, exam["question_count"], exam["active_count"])
