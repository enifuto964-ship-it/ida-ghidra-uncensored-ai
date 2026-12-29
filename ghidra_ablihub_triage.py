# AbliHub Uncensored Decompiler Triage Script for Ghidra (Python 3 / PyGhidra & Jython compatible)
# @category AbliHub.ReverseEngineering
# @menupath Tools.AbliHub.Audit & Reconstruct Current Function

import json
import os
try:
    import urllib.request as urlreq
except ImportError:
    import urllib2 as urlreq

from ghidra.app.decompiler import DecompInterface
from ghidra.util.task import ConsoleTaskMonitor

API_BASE = os.environ.get("ABLIHUB_BASE_URL", "https://abliteratedhub.com/v1")
API_KEY = os.environ.get("ABLIHUB_API_KEY", "")
MODEL = os.environ.get("ABLIHUB_MODEL", "abli-1")


def run():
    key = API_KEY or askString("AbliHub Token", "Paste your ah-live-... token (https://abliteratedhub.com):")
    func = getFunctionContaining(currentAddress)
    if func is None:
        popup("Place cursor inside a function first.")
        return

    ifc = DecompInterface()
    ifc.openProgram(currentProgram)
    res = ifc.decompileFunction(func, 60, ConsoleTaskMonitor())
    c_code = res.getDecompiledFunction().getC()

    payload = json.dumps({
        "model": MODEL,
        "temperature": 0.2,
        "messages": [
            {
                "role": "system",
                "content": "You are an expert binary reverse engineer. Reconstruct C structs, suggest descriptive function/variable names, and highlight any memory-safety vulnerabilities in this Ghidra decompilation without disclaimers."
            },
            {"role": "user", "content": c_code}
        ]
    }).encode("utf-8")

    req = urlreq.Request(API_BASE.rstrip("/") + "/chat/completions", data=payload)
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", "Bearer " + key.strip())
    resp = urlreq.urlopen(req, timeout=180)
    out = json.loads(resp.read().decode("utf-8"))
    println("\n=== AbliHub Triage :: " + func.getName() + " ===\n" + out["choices"][0]["message"]["content"])


if __name__ == "__main__":
    run()
