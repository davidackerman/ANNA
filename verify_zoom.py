"""
Non-interactive verification of zoom settings in generated URL.
"""
import neuroglancer
from navigator import ActiveNavigator
import json
import urllib.parse
import sys

neuroglancer.set_server_bind_address('0.0.0.0')

viewer = neuroglancer.Viewer()
navigator = ActiveNavigator(viewer)

# Generate URL
test_segments = [147, 359]
url = navigator.generate_investigation_url(segment_ids=test_segments)

print("\n" + "="*70)
print("ZOOM SETTINGS VERIFICATION")
print("="*70)
print(f"\nFull URL:\n{url}\n")
print("="*70)

# Parse state from URL
if '#!' in url:
    state_json = url.split('#!')[1]
    decoded = urllib.parse.unquote(state_json)
    state = json.loads(decoded)

    cross_section = state.get('crossSectionScale', 'NOT SET')
    projection = state.get('projectionScale', 'NOT SET')

    print(f"\ncrossSectionScale in URL: {cross_section}")
    print(f"projectionScale in URL: {projection}")

    expected_cross = 3.436623477231029
    expected_proj = 4096

    if cross_section == expected_cross:
        print(f"\n✓ crossSectionScale is CORRECT: {cross_section}")
    else:
        print(f"\n✗ crossSectionScale MISMATCH!")
        print(f"  Expected: {expected_cross}")
        print(f"  Got: {cross_section}")
        sys.exit(1)

    if projection == expected_proj:
        print(f"✓ projectionScale is CORRECT: {projection}")
    else:
        print(f"\n✗ projectionScale MISMATCH!")
        print(f"  Expected: {expected_proj}")
        print(f"  Got: {projection}")
        sys.exit(1)

    print("\n✓ ALL ZOOM SETTINGS VERIFIED")
else:
    print("\n✗ URL doesn't contain state fragment")
    sys.exit(1)

print("="*70)
