"""Rebuild tidy AAA metro and state tables from the git history of a clone of
lykmapipo/US-Gas-Prices. Reads blobs only; nothing from the clone is executed.
Usage: python -I build_metros.py CLONE_DIR OUT_DIR
"""
import csv, io, subprocess, sys, datetime as dt
from collections import Counter
repo, out = sys.argv[1:3]
MIDWEST = {"OH","IN","KY","MI","IL","WI","MO","MN","IA","PA","WV"}

ABBR = {}  # filled from the newest state file

def git(*a, **k):
    return subprocess.run(["git","-C",repo,*a],check=True,capture_output=True,**k).stdout

def load(kind):
    log = git("log","--no-renames","--diff-filter=AM","--format=@%H %ct","--raw","--no-abbrev",
              "--","data/%s-daily-averages" % kind).decode()
    newest, first, nver, t = {}, {}, Counter(), None
    for line in log.splitlines():
        if line.startswith("@"): t = int(line.split()[1]); continue
        if not line: continue
        meta, path = line.split("\t"); name = path.split("/")[-1]
        try: d = dt.date.fromisoformat(name[:-4])
        except ValueError: continue
        newest.setdefault(d, meta.split()[3]); first[d] = t; nver[d] += 1
    raw = git("cat-file","--batch",input="".join(b+"\n" for b in newest.values()).encode())
    pos, rows, bad = 0, [], Counter()
    for d in newest:
        end = raw.index(b"\n",pos); size = int(raw[pos:end].split()[2])
        text = raw[end+1:end+1+size].decode("utf-8-sig"); pos = end+2+size
        reader = csv.DictReader(io.StringIO(text))
        if "Regular" not in (reader.fieldnames or []) or "State-Name" not in reader.fieldnames:
            bad["file with other columns: %s" % reader.fieldnames] += 1; continue
        for r in reader:
            if (r.get("Date") or "").strip() not in ("", d.isoformat()): bad["file/row date mismatch"] += 1
            v = (r.get("Regular") or "").strip().lstrip("$")
            try: v = float(v)
            except ValueError: bad["unparseable price"] += 1; continue
            if not 1 < v < 8: bad["out of range"] += 1; print("dropped", d, dict(r)); continue
            rows.append((d.isoformat(), (r.get("State-Abbreviation") or ABBR.get(r["State-Name"].strip(), r["State-Name"])).strip(), (r.get("Metro-Name") or "").strip(), v))
    print(kind, "files", len(newest), "rows", len(rows), "problems", dict(bad), "files with >1 version", sum(n>1 for n in nver.values()))
    return sorted(rows), first, nver

def write(name, head, rows):
    with open(out+"/"+name,"w",newline="") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)
    print(name, len(rows))

m, mf, mv = load("metro")
# some state files have no abbreviation column: learn name -> abbreviation from the newest file
top = git("ls-tree","-r","--name-only","HEAD","data/state-daily-averages").decode().split()
newfile = [p for p in top if p.endswith(".csv")][-1]
ABBR = {r["State-Name"].strip(): r["State-Abbreviation"].strip()
        for r in csv.DictReader(io.StringIO(git("show","HEAD:"+newfile).decode("utf-8-sig")))}
s, sf, sv = load("state")
print("duplicate metro keys", len(m)-len({r[:3] for r in m}), "duplicate state keys", len(s)-len({r[:2] for r in s}))
write("aaa_metro_regular_all_us.csv",["date","state","metro","regular"],m)
write("aaa_metro_regular_midwest.csv",["date","state","metro","regular"],[r for r in m if r[1] in MIDWEST])
write("aaa_state_regular_all_us.csv",["date","state","regular"],[(a,b,v) for a,b,_,v in s])
iso = lambda t: dt.datetime.fromtimestamp(t,dt.timezone.utc).isoformat()
write("aaa_collection_times.csv",["kind","date","first_commit_utc","versions"],
      [("metro",d,iso(mf[d]),mv[d]) for d in sorted(mf)]+[("state",d,iso(sf[d]),sv[d]) for d in sorted(sf)])
