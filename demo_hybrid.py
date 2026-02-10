"""
Quick demo of the hybrid approach for segment investigation.

This demonstrates the power of combining:
1. Python Neuroglancer (programmatic state control)
2. Browser agent (visual inspection)
"""

import neuroglancer
from navigator import ActiveNavigator

neuroglancer.set_server_bind_address('0.0.0.0')

def demo():
    print("="*70)
    print("HYBRID APPROACH DEMO")
    print("="*70)
    print()
    print("This demo shows how Python Neuroglancer generates optimized URLs")
    print("that the browser agent can use for visual inspection.")
    print()

    # Initialize viewer
    print("[1] Initializing Neuroglancer viewer...")
    viewer = neuroglancer.Viewer()
    navigator = ActiveNavigator(viewer)
    print(f"✓ Viewer ready: {viewer}")
    print()

    # Example: Investigate segments 1, 2, 3
    test_segments = ['1', '2', '3']

    print(f"[2] Generating investigation URL for segments: {test_segments}")
    print()
    print("    Applying optimizations:")
    print("    • Disabling cross-section clipping (shows full 3D meshes)")
    print("    • Setting GPU memory to 2GB (fast loading)")
    print("    • Pre-loading target segments")
    print("    • Using 4-panel layout")
    print()

    url = navigator.generate_investigation_url(
        segment_ids=test_segments,
        center_on_first=True
    )

    print("="*70)
    print("INVESTIGATION URL READY!")
    print("="*70)
    print()
    print(f"URL: {url}")
    print()
    print("Next steps:")
    print("1. Open this URL in your browser to verify the settings")
    print("2. The segments should be pre-loaded and visible")
    print("3. The 3D view should show UNCLIPPED meshes (no cross-section cutting)")
    print("4. Right-click any segment ID in the list to center on it")
    print()
    print("For automated inspection, run:")
    print(f"  python hybrid_inspector.py --segments {' '.join(test_segments)}")
    print()
    print("Or from file:")
    print("  python hybrid_inspector.py --file example_segments.txt")
    print()
    print("="*70)
    print()
    print("Press Enter to exit (viewer will close)...")
    input()

if __name__ == "__main__":
    demo()
