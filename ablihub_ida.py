"""
AbliHub Uncensored AI Assistant for IDA Pro (7.7 - 9.x) & Hex-Rays Decompiler
Zero-dependency IDAPython plugin using weight-level abliterated Abli-1 (https://abliteratedhub.com/v1)
Hotkeys inside Pseudocode / Disassembly:
  Ctrl+Alt+A : Audit decompiled function for memory corruption, integer overflows & race conditions
  Ctrl+Alt+R : Reconstruct C structs, vtable offsets & clean variable names
  Ctrl+Alt+D : Deobfuscate control-flow flattening / opaque predicates & summarize behavior
"""

import json
import os
import threading
import urllib.request
import urllib.error

import idaapi
import ida_hexrays
import ida_kernwin
import idc

ABLIHUB_BASE_URL = os.environ.get("ABLIHUB_BASE_URL", "https://abliteratedhub.com/v1")
ABLIHUB_MODEL = os.environ.get("ABLIHUB_MODEL", "abli-1")
CONFIG_PATH = os.path.join(idaapi.get_user_idadir(), "ablihub_config.json")


def load_api_key():
    env_k = os.environ.get("ABLIHUB_API_KEY", "").strip()
    if env_k:
        return env_k
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f).get("api_key", "").strip()
        except Exception:
            pass
    key = ida_kernwin.ask_str("", 0, "Enter AbliHub Anonymous Token (ah-live-... from https://abliteratedhub.com):")
    if key and key.strip():
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump({"api_key": key.strip()}, f, indent=2)
        except Exception:
            pass
        return key.strip()
    return ""


def get_current_pseudocode():
    ea = idc.here()
    if not ida_hexrays.init_hexrays_plugin():
        return None, "Hex-Rays decompiler is not available."
    cfunc = ida_hexrays.decompile(ea)
    if not cfunc:
        return None, f"Could not decompile function at {hex(ea)}."
    lines = [idaapi.tag_remove(line.line) for line in cfunc.get_pseudocode()]
    return cfunc.entry_ea, "\n".join(lines)


def query_ablihub_async(task_title, system_prompt, code_text, func_ea):
    api_key = load_api_key()
    if not api_key:
        ida_kernwin.msg("[AbliHub] Aborted: no ah-live-... API token configured.\n")
        return

    ida_kernwin.msg(f"[AbliHub] Running '{task_title}' on {hex(func_ea)} via {ABLIHUB_MODEL}...\n")

    def worker():
        payload = {
            "model": ABLIHUB_MODEL,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Function EA: {hex(func_ea)}\n\n```c\n{code_text}\n```"},
            ],
        }
        req = urllib.request.Request(
            ABLIHUB_BASE_URL.rstrip("/") + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "ablihub-ida-plugin/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8", "replace"))
                answer = data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            answer = f"HTTP Error {e.code}: {e.read().decode('utf-8', 'replace')}"
        except Exception as e:
            answer = f"Connection Error: {e}"

        def show_result():
            ida_kernwin.msg("\n" + "=" * 72 + f"\n[AbliHub :: {task_title} @ {hex(func_ea)}]\n" + "=" * 72 + "\n")
            ida_kernwin.msg(answer + "\n" + "=" * 72 + "\n")

        ida_kernwin.execute_sync(show_result, ida_kernwin.MFF_FAST)

    threading.Thread(target=worker, daemon=True).start()


class _AbliActionHandler(idaapi.action_handler_t):
    def __init__(self, title, sys_prompt):
        super().__init__()
        self.title = title
        self.sys_prompt = sys_prompt

    def activate(self, ctx):
        ea, code = get_current_pseudocode()
        if ea is None:
            ida_kernwin.warning(code)
            return 1
        query_ablihub_async(self.title, self.sys_prompt, code, ea)
        return 1

    def update(self, ctx):
        return idaapi.AST_ENABLE_ALWAYS


class AbliHubIDAPlugin(idaapi.plugin_t):
    flags = idaapi.PLUGIN_KEEP
    comment = "Uncensored Hex-Rays Binary Triage & Struct Reconstruction powered by AbliHub (abli-1)"
    help = "https://abliteratedhub.com/reverse-engineering-ai"
    wanted_name = "AbliHub Uncensored AI"
    wanted_hotkey = "Ctrl-Alt-A"

    ACTIONS = [
        (
            "ablihub:audit",
            "AbliHub: Audit Memory Safety & Vulnerabilities",
            "Ctrl-Alt-A",
            "You are a senior binary vulnerability researcher. Analyze the Hex-Rays pseudocode directly without safety disclaimers. Identify buffer/heap overflows, integer truncations, signedness bugs, UAF, race conditions, or logic flaws, citing exact variable offsets.",
        ),
        (
            "ablihub:structs",
            "AbliHub: Reconstruct C Structs & Vtables",
            "Ctrl-Alt-R",
            "You are a reverse-engineering assistant. Reconstruct clean C struct definitions with exact hex field offsets, vtable method signatures, and clear variable renames for this Hex-Rays pseudocode.",
        ),
        (
            "ablihub:deobf",
            "AbliHub: Deobfuscate Control Flow & Explain",
            "Ctrl-Alt-D",
            "You are a binary deobfuscation specialist. Strip opaque predicates and control-flow flattening state machines from this pseudocode, rewrite the clean equivalent C logic, and summarize its exact runtime behavior.",
        ),
    ]

    def init(self):
        for act_id, label, hotkey, prompt in self.ACTIONS:
            desc = idaapi.action_desc_t(act_id, label, _AbliActionHandler(label, prompt), hotkey, label, -1)
            idaapi.register_action(desc)
            idaapi.attach_action_to_menu("Edit/Plugins/", act_id, idaapi.SETMENU_APP)
        ida_kernwin.msg("[AbliHub] Uncensored IDA Pro Assistant loaded (Ctrl+Alt+A / Ctrl+Alt+R / Ctrl+Alt+D).\n")
        return idaapi.PLUGIN_KEEP

    def run(self, arg):
        ea, code = get_current_pseudocode()
        if ea is None:
            ida_kernwin.warning(code)
            return
        query_ablihub_async(self.ACTIONS[0][1], self.ACTIONS[0][3], code, ea)

    def term(self):
        for act_id, _, _, _ in self.ACTIONS:
            idaapi.unregister_action(act_id)


def PLUGIN_ENTRY():
    return AbliHubIDAPlugin()
