# IDA Pro & Ghidra Uncensored AI Assistant (`abli-1`)

Zero-dependency **IDAPython (IDA Pro 7.7–9.x / Hex-Rays)** and **Ghidra** decompiler plugins powered by **[AbliHub (`abli-1`)](https://abliteratedhub.com/reverse-engineering-ai)** — a 131K-context flagship reasoning LLM with RLHF safety-refusal vectors surgically removed at the weight level (norm-preserving layer-selective abliteration).

Mainstream cloud LLMs trigger false-positive refusals (*"I cannot assist with reverse engineering or analyzing vulnerabilities"*) as soon as they encounter x86_64/ARM64 pointer arithmetic, PE/ELF headers, packer stubs, or CVE audit routines. This plugin gives binary analysts clean, direct C struct reconstructions, deobfuscation, and memory-safety audits under **Zero Data Retention**.

---

## Features & Hotkeys (IDA Pro / Hex-Rays)

| Hotkey | Action | What It Does |
| :--- | :--- | :--- |
| **`Ctrl+Alt+A`** | **Audit Memory Safety & Vulnerabilities** | Traces buffer/heap overflows, integer truncations, signedness bugs, UAF, and race conditions with exact offsets |
| **`Ctrl+Alt+R`** | **Reconstruct C Structs & Vtables** | Converts raw `*(DWORD *)(a1 + 0x28)` pointer casts into clean C struct definitions and vtable signatures |
| **`Ctrl+Alt+D`** | **Deobfuscate Control Flow** | Strips opaque predicates & control-flow-flattening state machines into readable C logic |

---

## 30-Second Installation

1. **Generate an Anonymous API Key (Free Trial Included, Zero Email):**
   - Visit **[https://abliteratedhub.com](https://abliteratedhub.com)** and click **Get Token** to receive an `ah-live-...` Bearer key.
2. **IDA Pro:**
   - Copy [`ablihub_ida.py`](ablihub_ida.py) into your IDA plugins folder:
     - **Windows:** `%APPDATA%\Hex-Rays\IDA Pro\plugins\`
     - **Linux / macOS:** `~/.idapro/plugins/`
   - Open any function in Hex-Rays (`F5`) and press `Ctrl+Alt+A` (paste your `ah-live-...` key once when prompted, or export `ABLIHUB_API_KEY`).
3. **Ghidra:**
   - Add [`ghidra_ablihub_triage.py`](ghidra_ablihub_triage.py) to your `ghidra_scripts` directory and run from **Tools → AbliHub → Audit & Reconstruct Current Function**.

---

## Also Compatible With Gepetto, BinAssist, MCP & Agentic IDEs

Using **Gepetto**, **BinAssist**, **Cursor**, **Cline / Roo Code**, or **Claude Code MCP**? Point any OpenAI-compatible client directly at AbliHub:

```ini
Base URL : https://abliteratedhub.com/v1
Model ID : abli-1
API Key  : ah-live-YOUR_TOKEN
```

- **Official MCP Bridge:** `npx -y ablihub-mcp` ([Uncensored MCP Server Guide](https://abliteratedhub.com/uncensored-mcp-server))
- **Standalone Desktop Agentic IDE (Win / macOS / Linux):** [Download AbliHub IDE](https://abliteratedhub.com/client)
- **Full Reverse-Engineering & AppSec Documentation:** [abliteratedhub.com/reverse-engineering-ai](https://abliteratedhub.com/reverse-engineering-ai)

## License
[MIT](LICENSE)
