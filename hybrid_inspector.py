"""
Hybrid Segment Inspector
Combines Python Neuroglancer (programmatic state control) with browser agent (visual inspection).

Workflow:
1. Python Neuroglancer generates optimized investigation URLs with:
   - Disabled cross-section clipping (full 3D mesh visibility)
   - High GPU memory (2GB for fast loading)
   - Pre-loaded target segments
   - 4-panel layout for comprehensive views
2. Browser agent visits URL for visual inspection and screenshot capture
3. VLM analyzes screenshots for anomalies
4. Auditor logs findings

This gives us the best of both worlds: programmatic precision + visual verification.
"""

import neuroglancer
import argparse
import time
from navigator import ActiveNavigator
from pathlib import Path

neuroglancer.set_server_bind_address('0.0.0.0')

def inspect_segments(segment_ids, output_dir="inspections"):
    """
    Inspect a list of segments using the hybrid approach.

    Args:
        segment_ids: List of segment IDs to inspect (as strings)
        output_dir: Directory to save screenshots and logs
    """
    print("="*60)
    print("HYBRID SEGMENT INSPECTOR")
    print("="*60)

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # Initialize Neuroglancer viewer
    print("\n[1/4] Initializing Neuroglancer viewer...")
    viewer = neuroglancer.Viewer()
    navigator = ActiveNavigator(viewer)

    print(f"✓ Viewer running at: {viewer}")

    # Generate optimized investigation URL
    print(f"\n[2/4] Generating investigation-optimized URL for segments: {segment_ids}")
    investigation_url = navigator.generate_investigation_url(
        segment_ids=segment_ids,
        center_on_first=True
    )

    print(f"✓ Investigation URL ready")
    print(f"  URL: {investigation_url[:100]}...")
    print(f"  Optimizations applied:")
    print(f"    • Cross-section clipping: DISABLED (full 3D meshes visible)")
    print(f"    • GPU memory limit: 2GB (fast loading)")
    print(f"    • Layout: 4-panel (comprehensive view)")
    print(f"    • Pre-loaded segments: {len(segment_ids)}")

    # Visual inspection with browser agent
    print(f"\n[3/4] Launching browser agent for visual inspection...")

    for i, seg_id in enumerate(segment_ids):
        print(f"\n--- Inspecting Segment {seg_id} ({i+1}/{len(segment_ids)}) ---")

        # Capture screenshot
        screenshot_path = output_path / f"segment_{seg_id}.png"
        print(f"  Capturing screenshot to: {screenshot_path}")
        navigator.eye.capture_screenshot(investigation_url, str(screenshot_path))
        print(f"  ✓ Screenshot captured")

        # VLM analysis
        print(f"  Analyzing with VLM...")
        scan_result = navigator.vlm.scan(str(screenshot_path))

        print(f"  VLM Verdict: {'🚩 FLAGGED' if scan_result['is_flagged'] else '✓ PASS'}")
        print(f"  Reasoning: {scan_result['reasoning']}")

        # Log decision
        decision = "FLAG" if scan_result['is_flagged'] else "PASS"
        navigator.auditor.log_decision(
            segment_id=seg_id,
            location=[0, 0, 0],  # Location determined by segment centroid
            decision=decision,
            reasoning=scan_result['reasoning']
        )

        if scan_result['is_flagged']:
            print(f"  >> ALERT: Segment {seg_id} flagged for review!")

        time.sleep(1)  # Brief pause between segments

    print(f"\n[4/4] Inspection complete!")
    print(f"  Screenshots saved to: {output_path}")
    print(f"  Audit log updated: audit_log.json")
    print("="*60)

    # Keep viewer alive for manual inspection if needed
    print("\nViewer still running for manual inspection.")
    print(f"URL: {investigation_url}")
    print("\nPress Enter to exit...")
    input()

def inspect_from_file(filepath, output_dir="inspections"):
    """
    Read segment IDs from a file and inspect them.

    File format: One segment ID per line
    """
    print(f"Reading segment IDs from: {filepath}")
    with open(filepath, 'r') as f:
        segment_ids = [line.strip() for line in f if line.strip()]

    print(f"Found {len(segment_ids)} segments to inspect")
    inspect_segments(segment_ids, output_dir)

def main():
    parser = argparse.ArgumentParser(
        description="Hybrid Segment Inspector - Programmatic + Visual Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Inspect specific segments
  python hybrid_inspector.py --segments 12345 67890 11223

  # Inspect segments from file
  python hybrid_inspector.py --file segments_to_check.txt

  # Custom output directory
  python hybrid_inspector.py --segments 12345 --output inspections/batch_1
        """
    )

    parser.add_argument(
        '--segments',
        nargs='+',
        help='Segment IDs to inspect (space-separated)'
    )
    parser.add_argument(
        '--file',
        help='File containing segment IDs (one per line)'
    )
    parser.add_argument(
        '--output',
        default='inspections',
        help='Output directory for screenshots and logs (default: inspections)'
    )

    args = parser.parse_args()

    if args.file:
        inspect_from_file(args.file, args.output)
    elif args.segments:
        inspect_segments(args.segments, args.output)
    else:
        parser.error("Must provide either --segments or --file")

if __name__ == "__main__":
    main()
