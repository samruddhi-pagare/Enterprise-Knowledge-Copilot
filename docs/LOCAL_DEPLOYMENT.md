# Running the copilot locally

Checked on 2026-12-30 by Claude Code (which also built the project), on one Windows 11 laptop, with
synthetic documents only. **This is a demo, not an enterprise-secure system.**

## The short answer

| Part | Does it send anything off the machine? |
|---|---|
| The copilot (web app, command line, search, AI calls) | No outside connection seen in these tests |
| `ollama serve`, run by itself | No outside connection seen |
| **The Ollama desktop app** (tray icon) | **Yes. It connects to `ollama.com`** |

**So the usual setup, with the Ollama desktop app running, is not fully local.** To run without outside
connections, quit that app and start `ollama serve` yourself ([steps below](#repeat-the-test-with-wi-fi-off)).

The desktop app's log shows an update check every hour (`ollama.com/api/update`, with the operating
system, processor type and Ollama version in the address). During testing it also held an open
connection to `ollama.com`. The copilot does not give it documents or questions, but we have not
inspected what it sends inside the encrypted connection.

## Where the data goes

```mermaid
flowchart LR
    subgraph laptop["Your computer"]
        B["Browser"] <-->|localhost only| W["Copilot web app"]
        W <--> E["Embedding model (in the app)"]
        W <--> V[("Data folder: passages, history, logs")]
        W <-->|localhost only| O["ollama serve + language model"]
    end
    T["Ollama desktop app"] -.->|update checks and account calls| X(("ollama.com"))
    V -.->|only if the folder is synced| C(("OneDrive or Dropbox"))
```

Solid lines are the copilot. Dotted lines leave the machine and are not needed to use it.

**Your data folder matters.** By default it is `data/` inside the project. On the test laptop the project
is inside OneDrive, so indexed documents and question history would be uploaded. Set `EKC_DATA_DIR` to a
folder that is not synced. With `EKC_OFFLINE=1` the app now refuses to start with a synced folder.

## What needs the internet, once, at setup

| Step | Downloads from |
|---|---|
| Get the code | github.com |
| `pip install -r requirements.txt` | pypi.org |
| Install Ollama, then `ollama pull qwen2.5:1.5b` (about 1 GB) | ollama.com |
| Embedding model `BAAI/bge-small-en-v1.5`, fetched on the first run | huggingface.co |

## What was changed

| Found | Now |
|---|---|
| The embedding model was checked against huggingface.co on every start | The copy on disk is used without asking. `EKC_OFFLINE=1` also forbids downloading it |
| On every page but the first, the browser tab icon was loaded from Google's font server | Menu icons removed |
| A system proxy setting would have carried questions and passages to the proxy | The call to Ollama ignores proxies |
| `EKC_OLLAMA_URL` could point at any machine | Only `localhost` or a loopback address is accepted |
| Ollama "cloud" models send text to Ollama's servers | Refused by name (`-cloud`, `:cloud`) |
| "Deploy" button and help links to outside sites | Hidden |
| Telemetry | Off for Streamlit, Chroma and Hugging Face |

Streamlit can also look up your public IP address (`checkip.amazonaws.com`) when started without its
settings file. **Start the app from the project folder**, so `.streamlit/config.toml` is read.

## What was tested, and how

`scripts/offline_check.py` refuses and records every connection or name lookup to another machine from
the Python process, points proxy settings at a listener that records destinations, and samples the
connection table for itself and every Ollama program. Nothing on the computer was changed.

| Test | Result |
|---|---|
| Before the changes: ingest, answer, refuse, upload | 2 attempts to reach huggingface.co |
| After: the same four, against `ollama serve` | All passed; 0 attempts from the app or that server |
| After: the web app, sign-in, upload, documents, history | 0 attempts from the app; the browser loaded only from `localhost` |
| Both tests, with the Ollama desktop app also running | **It was connected to `ollama.com`** |
| Offline setting with no model on disk | Stops with a clear message; no download attempt |
| The recorder itself | Saw a connection to this computer's network address, and blocked a test lookup |

**Limits of this evidence**

- The block works inside Python. Native code could get round it; the proxy listener and the connection
  table are backstops, and sampling twice a second can miss a very short connection.
- DNS lookups made by native code would not be seen.
- `ollama serve` was watched for a few minutes, not for days.
- **The Wi-Fi-off test below has not been run yet.** It is the strongest check.
- Not covered: Windows itself, antivirus, and browser extensions or cloud spell-check, which can read
  what you type into any web page.

## Repeat the test with Wi-Fi off

Do the normal setup and run the app once while online. Then, in PowerShell from the project folder:

1. Right-click the Ollama icon near the clock and choose **Quit Ollama**.
2. Turn Wi-Fi off and unplug any network cable.
3. In a first window:

```powershell
$env:OLLAMA_NO_CLOUD = "1"; ollama serve
```

4. In a second window (with your Python environment active):

```powershell
python scripts/offline_check.py
```

Expect four `PASS` lines, `Blocked outbound attempts: 0` and no outside connections. To use the web app
the same way:

```powershell
$env:EKC_OFFLINE = "1"; $env:EKC_DATA_DIR = "$env:USERPROFILE\ekc-data"; streamlit run src/app.py
```

A new data folder has no passwords. Create them first with `python -m src.cli demo-passwords`, in a
window where `EKC_DATA_DIR` is set the same way.

## What a company would still need

- **Real sign-in:** single sign-on with multi-factor authentication. The current sign-in is demo-only.
- **Encryption:** of stored files and, once more than one machine is involved, of network traffic.
- **Server hardware:** this was run on one CPU-only laptop, one user at a time. A shared server has not
  been sized or tested.
- **Network control:** a firewall that blocks outbound traffic, so the promise does not rest on settings.
- Access lists taken from the source systems, central tamper-proof logs, backups, retention and erasure,
  malware scanning of uploads, a way to bring updates in deliberately, and an independent security review.
