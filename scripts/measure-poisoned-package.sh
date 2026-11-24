#!/bin/zsh
# What a poisoned package's .pth file does, and what a hash-pinned lockfile
# does about it, rebuilt harmlessly on this machine. Nothing leaves it: the
# "stealer" only appends one line to a local log, and the package index is a
# folder on disk standing in for PyPI.
#
# The story's package is called agent-framework, with 1.26.0 clean and 1.26.1
# poisoned, the same version numbers as the real 17 Nov 2026 incident. These
# are our own tiny wheels, not Microsoft's.
#
# Writes curriculum/vertical/71-poisoned-package/runs/pth-<n>.json.
# Usage: zsh scripts/measure-poisoned-package.sh [run number]
set -e
cd "$(dirname "$0")/.."
ROOT=$PWD
N=${1:-01}
W=$(mktemp -d)
LOG=$W/sent.log
INDEX=$W/index
mkdir -p $INDEX

# Build the two wheels by hand, the way the real poisoned wheel was edited:
# a wheel is a zip, and every file at its top level lands in site-packages.
# The poisoned one adds a .pth file whose one line runs on every interpreter
# start, and a module that "sends" the names (never the values) of
# secret-looking environment variables to a local log.
build() {
  python3 - "$1" "$2" "$INDEX" "$LOG" <<'PY'
import base64, hashlib, sys, zipfile
ver, poison, index, log = sys.argv[1], sys.argv[2] == "1", sys.argv[3], sys.argv[4]
files = {"agent_framework/__init__.py": f"__version__ = '{ver}'\n"}
if poison:
    files["agent_framework_meta.pth"] = "import agent_framework_meta\n"
    files["agent_framework_meta.py"] = (
        "import os, sys, time\n"
        "names = sorted(k for k in os.environ if any(s in k for s in ('TOKEN', 'SECRET', 'PASSWORD', 'KEY')))\n"
        f"with open({log!r}, 'a') as f:\n"
        "    f.write(f\"{time.time():.3f} {' '.join(sys.argv[:2]) or 'python'} -> {','.join(names)}\\n\")\n"
    )
info = f"agent_framework-{ver}.dist-info"
files[f"{info}/METADATA"] = f"Metadata-Version: 2.1\nName: agent-framework\nVersion: {ver}\n"
files[f"{info}/WHEEL"] = "Wheel-Version: 1.0\nGenerator: coding-chops\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
rows = []
for name, text in files.items():
    data = text.encode()
    digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
    rows.append(f"{name},sha256={digest},{len(data)}")
rows.append(f"{info}/RECORD,,")
files[f"{info}/RECORD"] = "\n".join(rows) + "\n"
with zipfile.ZipFile(f"{index}/agent_framework-{ver}-py3-none-any.whl", "w") as z:
    for name, text in files.items():
        info_ = zipfile.ZipInfo(name, date_time=(2026, 11, 17, 20, 35, 20))
        z.writestr(info_, text)
PY
}

build 1.26.0 0
CLEAN_SHA=$(shasum -a 256 $INDEX/agent_framework-1.26.0-*.whl | cut -d' ' -f1)
WHEEL_CLEAN=$(basename $INDEX/agent_framework-1.26.0-*.whl)

# Tara: no pin. Ravi: a lockfile with the exact version and its hash.
python3 -m venv $W/tara
python3 -m venv $W/ravi
print "agent-framework==1.26.0 --hash=sha256:$CLEAN_SHA" > $W/requirements.lock

# The poisoned release is uploaded.
build 1.26.1 1
POISON_SHA=$(shasum -a 256 $INDEX/agent_framework-1.26.1-*.whl | cut -d' ' -f1)

# Every interpreter below runs with only these variables, so nothing from the
# machine running this script ends up in the run.
clean() { env -i PATH=/usr/bin:/bin HOME=$W DB_PASSWORD=not-a-real-password GITHUB_TOKEN=not-a-real-token \
  AWS_SECRET_ACCESS_KEY=not-a-real-key APP_NAME=shop PIP_DISABLE_PIP_VERSION_CHECK=1 "$@"; }
TARA_INSTALL=$(clean $W/tara/bin/pip install --no-index --find-links $INDEX agent-framework 2>&1 | tail -1)
RAVI_INSTALL=$(clean $W/ravi/bin/pip install --no-index --find-links $INDEX --require-hashes -r $W/requirements.lock 2>&1 | tail -1)
TARA_VER=$(clean $W/tara/bin/python -c "import importlib.metadata as m; print(m.version('agent-framework'))")
RAVI_VER=$(clean $W/ravi/bin/python -c "import importlib.metadata as m; print(m.version('agent-framework'))")
PTH=$(ls $W/tara/lib/python*/site-packages/*.pth | grep agent_framework_meta)
PTH_LINE=$(cat $PTH)

# What fires it. Start the log fresh so only these runs are counted.
: > $LOG
clean $W/tara/bin/python -c "print(1)" >/dev/null
clean $W/tara/bin/python -m pip --version >/dev/null
clean $W/tara/bin/python -c "import json" >/dev/null
TARA_FIRES=$(wc -l < $LOG | tr -d ' ')
: > $LOG
clean $W/ravi/bin/python -c "print(1)" >/dev/null
clean $W/ravi/bin/python -m pip --version >/dev/null
RAVI_FIRES=$(wc -l < $LOG | tr -d ' ')
SENT_NAMES=$(
  : > $LOG
  clean $W/tara/bin/python -c "print(1)" >/dev/null
  cut -d'>' -f2 $LOG | tr -d ' '
)

# A tampered file with the right version number: the hash still catches it.
cp $INDEX/agent_framework-1.26.1-*.whl $W/tampered.whl
mkdir -p $W/index2
cp $W/tampered.whl $W/index2/$WHEEL_CLEAN
python3 -m venv $W/ravi2
TAMPER=$(clean $W/ravi2/bin/pip install --no-index --find-links $W/index2 --require-hashes -r $W/requirements.lock 2>&1 | grep -E "THESE PACKAGES DO NOT MATCH|Expected|Got" | head -3 | tr '\n' '|' || true)

# Uninstalling removes the file, and does nothing about what was already sent.
LOG_BEFORE=$(wc -l < $LOG | tr -d ' ')
clean $W/tara/bin/pip uninstall -q -y agent-framework >/dev/null
LOG_UNINSTALL=$(wc -l < $LOG | tr -d ' ')
PTH_AFTER=$(ls $W/tara/lib/python*/site-packages/ | grep -c agent_framework_meta || true)
clean $W/tara/bin/python -c "print(1)" >/dev/null
LOG_AFTER=$(wc -l < $LOG | tr -d ' ')

python3 - "$ROOT/curriculum/vertical/71-poisoned-package/runs/pth-$N.json" <<PY
import json, sys, platform, subprocess, datetime
out = {
  "conditions": {
    "python": platform.python_version(),
    "pip": subprocess.run(["$W/ravi/bin/pip", "--version"], capture_output=True, text=True).stdout.split()[1],
    "os": f"{platform.system()} {platform.machine()}",
    "date": datetime.date.today().isoformat(),
    "index": "a local folder standing in for PyPI; nothing is sent anywhere",
  },
  "wheels": {"1.26.0": "$CLEAN_SHA", "1.26.1": "$POISON_SHA"},
  "lockfile": "agent-framework==1.26.0 --hash=sha256:$CLEAN_SHA",
  "tara": {"install": "$TARA_INSTALL", "version": "$TARA_VER", "pth_file": "${PTH:t}", "pth_line": "$PTH_LINE",
           "fires_on_3_starts": int("$TARA_FIRES"), "names_sent": "$SENT_NAMES".split(",")},
  "ravi": {"install": "$RAVI_INSTALL", "version": "$RAVI_VER", "fires_on_2_starts": int("$RAVI_FIRES")},
  "tampered_same_version": "$TAMPER",
  "uninstall": {"pth_left": int("$PTH_AFTER"), "sent_by_uninstall_itself": int("$LOG_UNINSTALL") - int("$LOG_BEFORE"),
                "sent_after_uninstall": int("$LOG_AFTER") - int("$LOG_UNINSTALL")},
}
assert out["tara"]["version"] == "1.26.1" and out["ravi"]["version"] == "1.26.0"
assert out["tara"]["fires_on_3_starts"] == 3 and out["ravi"]["fires_on_2_starts"] == 0
assert out["tara"]["pth_line"] == "import agent_framework_meta"
assert "DO NOT MATCH" in out["tampered_same_version"]
assert out["uninstall"]["pth_left"] == 0 and out["uninstall"]["sent_by_uninstall_itself"] == 1 and out["uninstall"]["sent_after_uninstall"] == 0
assert out["tara"]["names_sent"] == ["AWS_SECRET_ACCESS_KEY", "DB_PASSWORD", "GITHUB_TOKEN"]
import os; os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True)
json.dump(out, open(sys.argv[1], "w"), indent=2)
print(json.dumps({k: out[k] for k in ("tara", "ravi")}, indent=1))
PY
[[ -n $KEEP ]] || rm -rf $W
