"""Turns on SOC Tycoon's in-game "update available" message by itself.

soc-tycoon/upcoming.json lists prepared releases (written by the game's tools/publish-version.ps1).
When Google Play's public page shows one of them, its details are copied to soc-tycoon/version.json,
which is the file the game reads. Nothing is announced before players can really download it.
"""
import json, pathlib, re, sys, urllib.request

STORE = "https://play.google.com/store/apps/details?id=com.genquestgames.soctycoon&hl=en&gl=US"
FIELDS = ("latestCode", "latestName", "whatsNew", "minCode")


def store_version(html):
    found = set(re.findall(r'\[\[\["(\d+(?:\.\d+)+)"\]\]', html))
    if len(found) != 1:
        raise ValueError("could not read one version from the store page: %s" % sorted(found))
    return found.pop()


def decide(live, upcoming, store_name):
    """The new version.json, or None when nothing has to change."""
    if store_name == live["latestName"]:
        return None
    for r in upcoming:
        if r["latestName"] == store_name:
            if r["latestCode"] <= live["latestCode"]:
                return None  # the store page is showing an older copy: never go back
            if not 0 <= r["minCode"] <= r["latestCode"]:
                raise ValueError("bad minCode for " + store_name)
            return {k: r[k] for k in FIELDS}
    if tuple(map(int, store_name.split("."))) < tuple(map(int, live["latestName"].split("."))):
        return None
    raise ValueError("Google Play shows %s, but upcoming.json has no details for it. "
                     "Run tools/publish-version.ps1 in the game's folder." % store_name)


def main():
    folder = pathlib.Path("soc-tycoon")
    read = lambda n: json.loads((folder / n).read_text(encoding="utf-8-sig"))
    req = urllib.request.Request(STORE, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        name = store_version(r.read().decode("utf-8"))
    new = decide(read("version.json"), read("upcoming.json"), name)
    if new is None:
        print("Google Play shows %s: nothing to change" % name)
        return
    (folder / "version.json").write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Announcing %s (code %d)" % (name, new["latestCode"]))


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        sys.exit("::error::%s" % e)
