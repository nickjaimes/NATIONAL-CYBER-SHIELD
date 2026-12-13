"""Launch the NCS TAXII 2.1 server (uvicorn, port 8082).

DECLARED CREATION (Dec 13, 2026): the V4 tree lists this script but the
package paste gave no content for it. This is the faithful launcher from the
package's run instructions: `uvicorn ncs.taxii.server:app --port 8082`.
Run from the project root with PYTHONPATH=src.
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("ncs.taxii.server:app", host="127.0.0.1", port=8082)
