import json, subprocess, sys, time, urllib.request, urllib.error

found = json.loads(subprocess.check_output(["sprite-env", "connectors", "find", "pinecone"]))
BASE, INDEX = found["connector"]["gateway_base_url"], "scout-memory"

def call(path, body=None):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode() if body else None,
        {"Content-Type": "application/json", "X-Pinecone-Api-Version": "2025-10"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{path} failed: {e.code} {e.read().decode()[:300]}")

def embed(texts, kind):
    out = call("/embed", {"model": "multilingual-e5-large",
        "parameters": {"input_type": kind, "truncate": "END"},
        "inputs": [{"text": t} for t in texts]})
    return [d["values"] for d in out["data"]]

if INDEX not in [i["name"] for i in call("/indexes").get("indexes", [])]:
    print("Creating Scout's memory...")
    call("/indexes", {"name": INDEX, "dimension": 1024, "metric": "cosine",
        "spec": {"serverless": {"cloud": "aws", "region": "us-east-1"}}})
while not call(f"/indexes/{INDEX}")["status"]["ready"]:
    time.sleep(3)

# Sample data only: skips the DM pitch, very short lines and repeats
rows = {t: u for u, t, r in json.load(open("demo.json")) if "dm me" not in t.lower() and len(t.split()) >= 4}
vectors = embed(list(rows), "passage")
call(f"/indexes/{INDEX}/vectors/upsert", {"vectors": [
    {"id": f"demo-{i}", "values": v, "metadata": {"member": u, "text": t}}
    for i, ((t, u), v) in enumerate(zip(rows.items(), vectors))]})
print(f"Saved {len(rows)} sample messages to memory")
time.sleep(10)

while True:
    q = input("\nSearch memory (Enter to quit)> ").strip()
    if not q:
        break
    result = call(f"/indexes/{INDEX}/query", {"vector": embed([q], "query")[0], "topK": 3, "includeMetadata": True})
    for m in result.get("matches", []):
        print(f"- {m['metadata']['member']}: \"{m['metadata']['text']}\"")
