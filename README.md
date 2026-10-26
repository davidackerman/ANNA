# ANNA: Agentic Neuroglancer Navigation Annotator

ANNA is an active vision agent for EM proofreading that uses **Visual Language Models (VLMs)** to visually inspect data and **Kinetic Proofreading** (3D orbits) to make decisions via Gemini 1.5 Pro.

![ANNA's views of segment 147 beside its investigation report](docs/images/investigation-147.jpg)

*Segment 147 in the public HeLa dataset jrc_hela-2: the agent's Neuroglancer views beside its verdict, quoted from investigations/147_359/report.md.*

## Setup

1.  **Initialize Environment**:
    ```bash
    pixi install
    ```
2.  **Install Browsers (for Visual Eye)**:
    ```bash
    pixi run python -m playwright install chromium
    ```
3.  **Authenticate (for VLM)**:
    Ensure you have Google Cloud credentials available (e.g., `gcloud auth application-default login`).
    *Note: If credentials are missing, the system runs in "Mock Mode".*

> [!NOTE]
> **Dataset**: Currently configured to use the publicly accessible **HeLa-2** dataset from S3 (`janelia-cosem-datasets`). The C. elegans dataset (internal Janelia network) paths are commented out in `navigator.py`.

## Modules

-   **`navigator.py`**: Manages Neuroglancer viewer state and executes the **Agentic Patrol** loop.
-   **`eye.py`**: Captures visual context (screenshots) using Playwright.
-   **`saliency.py`**: **VLM Scanner** that uses Vertex AI (Gemini) to analyze screenshots for anomalies.
-   **`auditor.py`**: Logs agent decisions ("FLAG" or "PASS") to `audit_log.json`.

## Usage

### Run Agentic Patrol
```bash
pixi run python navigator.py --action patrol
```
This will:
1. Launch Neuroglancer with HeLa-2 EM/Segmentation data (S3).
2. Autonomously navigate to multiple waypoints.
3. Capture visual snapshots (`patrol_snap_X.png`).
4. Analyze each view with the VLM Scanner (Mock Mode if no credentials).
5. Log decisions to `audit_log.json`.

### Run Simple Orbit
```bash
pixi run python navigator.py --action orbit
```
