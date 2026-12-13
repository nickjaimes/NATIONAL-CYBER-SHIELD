"""Launch the NCS cyber-range API (uvicorn, port 8081).

DECLARED CREATION (Dec 13, 2026): the V4 tree lists this script but the
package paste gave no content for it. This is the faithful launcher from the
package's run instructions: `uvicorn ncs.cyberrange.api:app --port 8081`.
Run from the project root with PYTHONPATH=src — the twin's default topology
path is relative to the project root.
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("ncs.cyberrange.api:app", host="127.0.0.1", port=8081)
