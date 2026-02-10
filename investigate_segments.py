#!/usr/bin/env python
"""
ANNA Segment Investigation Script
Uses hybrid approach: Python Neuroglancer for state control + Browser Agent for inspection
"""
import neuroglancer
from navigator import ActiveNavigator
import sys

def main():
    if len(sys.argv) < 2:
        print("Usage: python investigate_segments.py <segment_id1> [segment_id2] ...")
        print("Example: python investigate_segments.py 147 359")
        sys.exit(1)
    
    # Get segment IDs from command line and convert to integers
    try:
        segment_ids = [int(sid) for sid in sys.argv[1:]]
    except ValueError:
        print("Error: Segment IDs must be integers.")
        sys.exit(1)
    
    print("=" * 60)
    print("ANNA Segment Investigation")
    print("=" * 60)
    print(f"Target Segments: {', '.join(map(str, segment_ids))}")
    print()
    
    # Initialize Neuroglancer
    print("Initializing Neuroglancer...")
    viewer = neuroglancer.Viewer()
    navigator = ActiveNavigator(viewer)
    
    # Generate optimized investigation URL
    print("\nGenerating optimized investigation URL...")
    print("Optimizations:")
    print("  ✓ Cross-section clipping DISABLED (full 3D meshes visible)")
    print("  ✓ GPU memory limit: 2GB")
    print("  ✓ Layout: 4-panel")
    print("  ✓ Segments pre-loaded")
    print()
    
    url = navigator.generate_investigation_url(segment_ids)
    
    print("\n" + "=" * 60)
    print("INVESTIGATION URL READY")
    print("=" * 60)
    print(f"\n{url}\n")
    print("\nInspection Protocol:")
    print("1. Click 'Seg.' tab to view segment list")
    print("2. Right-click segment ID to center on it")
    print("3. In 3D view (bottom-left):")
    print("   - Drag to ROTATE mesh from multiple angles")
    print("   - Mouse wheel to ZOOM in/out")
    print("   - Look for disconnected components, holes, or anomalies")
    print("4. In 2D views (XY, XZ, YZ):")
    print("   - Zoom in with mouse wheel")
    print("   - Check if segmentation matches EM boundaries")
    print("5. Toggle EM layer (eye icon) to compare")
    print("6. Take screenshots of any issues found")
    print()
    print("Press Ctrl+C to exit when investigation is complete...")
    
    # Keep server running
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...")

if __name__ == "__main__":
    main()
