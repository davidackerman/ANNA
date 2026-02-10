#!/usr/bin/env python
"""
ANNA Error Investigation Script
Launches Neuroglancer with optimized settings to investigate specific segments.
"""
import neuroglancer
import webbrowser
import time

# Optimize Neuroglancer settings
neuroglancer.set_server_bind_address('0.0.0.0')

# Increase GPU memory limit for better performance
neuroglancer.set_static_content_source(url='https://neuroglancer-demo.appspot.com')

print("=== ANNA Segmentation Error Investigation ===")
print("Target Segments: 147, 359")
print("\nLaunching Neuroglancer with optimized settings...")

viewer = neuroglancer.Viewer()

# Configure state with segments 147 and 359 pre-loaded
with viewer.txn() as s:
    # Dimensions
    s.dimensions = neuroglancer.CoordinateSpace(
        names=['x', 'y', 'z'],
        units='nm',
        scales=[1, 1, 1]
    )
    
    # EM layer
    s.layers['em'] = neuroglancer.ImageLayer(
        source='zarr://s3://janelia-cosem-datasets/jrc_hela-2/jrc_hela-2.zarr/recon-1/em/fibsem-uint8/',
        shader="""
#uicontrol invlerp normalized(range=[111, 170], window=[0, 255])
void main() {
  emitGrayscale(normalized());
}
""",
    )
    
    # Segmentation layer with target segments
    s.layers['mito'] = neuroglancer.SegmentationLayer(
        source=[
            'n5://s3://janelia-cosem-datasets/jrc_hela-2/jrc_hela-2.n5/labels/mito_seg',
            'precomputed://s3://janelia-cosem-datasets/jrc_hela-2/neuroglancer/mesh/mito_seg'
        ],
        segments=[147, 359]    # Optimized viewing scales
    )
    
    s.cross_section_scale = 3.436623477231029
    s.projection_scale = 4096
    
    # Set initial position
    s.position = [26275, 5306, 13756]
    
    # Set layout to 4-panel for better inspection
    s.layout = '4panel'
    
    # Increase GPU memory limit (in bytes) - 2GB
    s.gpu_memory_limit = 2 * 1024 * 1024 * 1024
    
    # Set selected layer to mito for immediate interaction
    s.selected_layer.layer = 'mito'
    s.selected_layer.visible = True

url = viewer.get_viewer_url()
print(f"\nNeuroglancer URL: {url}")
print("\n=== Investigation Instructions ===")
print("1. Click on 'Seg.' tab in the side panel")
print("2. Right-click segment ID 147 to center on it")
print("3. Rotate 3D view, zoom in/out to inspect")
print("4. Look for merge/split errors or boundary issues")
print("5. Repeat for segment 359")
print("\nPress Ctrl+C to exit when done")

# Keep server running
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nShutting down...")
