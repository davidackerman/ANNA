"""
Quick test to verify crossSectionScale is being set correctly in the generated URL.
"""
import neuroglancer
from navigator import ActiveNavigator
import json
import urllib.parse

neuroglancer.set_server_bind_address('0.0.0.0')

def test_zoom_settings():
    print("Testing zoom settings in generated URL...")
    print("="*70)

    viewer = neuroglancer.Viewer()
    navigator = ActiveNavigator(viewer)

    # Generate URL with test segments
    test_segments = ['147', '359']
    url = navigator.generate_investigation_url(segment_ids=test_segments)

    print(f"\nGenerated URL (truncated): {url[:100]}...")
    print("\n" + "="*70)

    # Parse the URL to extract the state
    if '#!' in url:
        state_json = url.split('#!')[1]
        # Decode URL encoding
        decoded = urllib.parse.unquote(state_json)

        try:
            state = json.loads(decoded)

            print("\nParsed State Values:")
            print("-"*70)

            if 'crossSectionScale' in state:
                print(f"✓ crossSectionScale: {state['crossSectionScale']}")
            else:
                print("✗ crossSectionScale: NOT FOUND IN STATE")

            if 'projectionScale' in state:
                print(f"✓ projectionScale: {state['projectionScale']}")
            else:
                print("✗ projectionScale: NOT FOUND IN STATE")

            if 'gpuMemoryLimit' in state:
                print(f"✓ gpuMemoryLimit: {state['gpuMemoryLimit']}")
            else:
                print("✗ gpuMemoryLimit: NOT FOUND IN STATE")

            print("-"*70)

            # Verify expected values
            print("\nVerification:")
            expected_cross = 3.436623477231029
            expected_proj = 4096

            if state.get('crossSectionScale') == expected_cross:
                print(f"✓ crossSectionScale matches expected: {expected_cross}")
            else:
                print(f"✗ crossSectionScale MISMATCH!")
                print(f"  Expected: {expected_cross}")
                print(f"  Got: {state.get('crossSectionScale', 'NOT SET')}")

            if state.get('projectionScale') == expected_proj:
                print(f"✓ projectionScale matches expected: {expected_proj}")
            else:
                print(f"✗ projectionScale MISMATCH!")
                print(f"  Expected: {expected_proj}")
                print(f"  Got: {state.get('projectionScale', 'NOT SET')}")

        except json.JSONDecodeError as e:
            print(f"Failed to parse state JSON: {e}")
    else:
        print("URL doesn't contain state fragment (#!)")

    print("\n" + "="*70)
    print("\nFull URL for manual inspection:")
    print(url)
    print("\n" + "="*70)

if __name__ == "__main__":
    test_zoom_settings()
