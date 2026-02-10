import neuroglancer
import numpy as np
from scipy.spatial.transform import Rotation as R
import time
import webbrowser
import argparse
import os
from saliency import VLMScanner
from eye import Eye
from auditor import Auditor

# Data Paths - Public HeLa-2 dataset (S3, globally accessible)
RAW_EM_PATH = 'zarr://s3://janelia-cosem-datasets/jrc_hela-2/jrc_hela-2.zarr/recon-1/em/fibsem-uint8/'
SEGMENTATION_PATH = 'n5://s3://janelia-cosem-datasets/jrc_hela-2/jrc_hela-2.n5/labels/mito_seg'
MESH_PATH = 'precomputed://s3://janelia-cosem-datasets/jrc_hela-2/neuroglancer/mesh/mito_seg'

# Original C. elegans paths (internal Janelia network only)
# RAW_EM_PATH = 'zarr://https://cellmap-vm1.int.janelia.org/nrs/data/jrc_c-elegans-bw-1/jrc_c-elegans-bw-1.zarr/recon-1/em/fibsem-int16'
# SEGMENTATION_PATH = 'zarr://https://cellmap-vm1.int.janelia.org/nrs/data/jrc_c-elegans-bw-1/jrc_c-elegans-bw-1.zarr/recon-1/labels/inference/segmentations/mito'
# MESH_PATH = 'precomputed://https://cellmap-vm1.int.janelia.org/nrs/data/jrc_c-elegans-bw-1/neuroglancer/mesh/inference/segmentations/mito/'
# SKELETON_PATH = 'precomputed://https://cellmap-vm1.int.janelia.org/nrs/data/jrc_c-elegans-bw-1/neuroglancer/skeleton/mito/'

# Bind to all interfaces to ensure accessibility
neuroglancer.set_server_bind_address('0.0.0.0')

class Pilot:
    """
    Handles Neuroglancer camera state and navigation logic.
    """
    def __init__(self, viewer):
        self.viewer = viewer

    def euler_to_quaternion(self, roll, pitch, yaw, degrees=True):
        """
        Convert Euler angles to [x, y, z, w] quaternion.
        Neuroglancer uses [x, y, z, w].
        """
        r = R.from_euler('xyz', [roll, pitch, yaw], degrees=degrees)
        # scipy returns [x, y, z, w]
        return r.as_quat()

    def set_position(self, position):
        """
        Set the position of the viewer.
        position: list or array-like [x, y, z]
        """
        with self.viewer.txn() as s:
            s.position = position

    def set_rotation(self, quaternion):
        """
        Set the rotation of the viewer.
        quaternion: list or array-like [x, y, z, w]
        """
        with self.viewer.txn() as s:
            s.projection_orientation = quaternion

    def orbit(self, center, radius, steps=36, duration=10):
        """
        Perform a 360 orbit around a center point.
        """
        print(f"Starting orbit around {center} with radius {radius}...")
        
        # Simple orbit in the XY plane for demonstration
        for i in range(steps + 1):
            angle = 2 * np.pi * (i / steps)
            
            # Calculate new camera position
            # This is a bit simplified; typically we move the camera 
            # and look AT the center.
            # For Neuroglancer, we set the position and orientation.
            
            # To look at 'center' from distance 'radius' at angle 'angle':
            cam_x = center[0] + radius * np.cos(angle)
            cam_y = center[1] + radius * np.sin(angle)
            cam_z = center[2] 
            
            # TODO: Calculate orientation to face the center
            # For now, we'll just update position to demonstrate animation
            
            self.set_position([cam_x, cam_y, cam_z])
            time.sleep(duration / steps)
        
        print("Orbit complete.")

class ActiveNavigator:
    """
    Orchestrates the Active Vision system, integrating Navigation (Pilot), 
    Saliency (VLMScanner), Vision (Eye), and Decision Making (Auditor).
    """
    def __init__(self, viewer):
        self.viewer = viewer
        self.pilot = Pilot(viewer)
        self.vlm = VLMScanner()
        self.eye = Eye()
        self.auditor = Auditor()
        
    def setup_layers(self):
        """
        Configure the Neuroglancer layers with the specific dataset paths.
        """
        print("Setting up data layers...")
        with self.viewer.txn() as s:
            s.layers['em'] = neuroglancer.ImageLayer(
                source=RAW_EM_PATH,
                shader="""
#uicontrol invlerp normalized(range=[111, 170], window=[0, 255])
void main() {
  emitGrayscale(normalized());
}
""",
            )
            # Use list of sources to combine segmentation and mesh
            s.layers['mito'] = neuroglancer.SegmentationLayer(
                source=[SEGMENTATION_PATH, MESH_PATH]
            )
    
    def generate_investigation_url(self, segment_ids, center_on_first=True):
        """
        Generate an optimized Neuroglancer URL for investigating specific segments.

        Optimizations:
        - Sets proper zoom levels for 2D and 3D views
        - Increases GPU memory limit to 2GB for faster loading
        - Pre-loads specified segments
        - Sets 4-panel layout for comprehensive inspection
        - Centers on first segment if requested

        Args:
            segment_ids: List of segment IDs to investigate (as integers or strings)
            center_on_first: If True, centers view on first segment's centroid

        Returns:
            Optimized Neuroglancer URL string
        """
        # Convert segment IDs to integers if they're strings
        segment_ids = [int(sid) if isinstance(sid, str) else sid for sid in segment_ids]
        print(f"Generating investigation URL for segments: {segment_ids}")
        
        with self.viewer.txn() as s:
            # Configure layers
            s.layers['em'] = neuroglancer.ImageLayer(
                source=RAW_EM_PATH,
                shader="""
#uicontrol invlerp normalized(range=[111, 170], window=[0, 255])
void main() {
  emitGrayscale(normalized());
}
""",
            )
            
            s.layers['mito'] = neuroglancer.SegmentationLayer(
                source=[SEGMENTATION_PATH, MESH_PATH],
                segments=[int(sid) for sid in segment_ids]  # Ensure integers
            )
            
            # Optimize 3D rendering
            s.layout = '4panel'
            s.gpu_memory_limit = 2 * 1024 * 1024 * 1024  # 2GB

            # Set proper zoom levels
            # Note: Neuroglancer converts these internally, so we use small values
            # crossSectionScale controls zoom in 2D planes (higher = more zoomed out)
            # projectionScale controls zoom in 3D view (higher = more zoomed out)
            # Optimized rendering scales
            s.cross_section_scale = 3.436623477231029  # Optimal 2D plane zoom
            s.projection_scale = 4096  # Optimal 3D view zoom
            
            # Set selected layer for immediate interaction
            s.selected_layer.layer = 'mito'
            s.selected_layer.visible = True
            
            # Optional: Center on first segment
            # (User can right-click segment ID to re-center)
            if center_on_first and segment_ids:
                # Use default center for now; actual centering happens via right-click in UI
                s.position = [26275, 5306, 13756]
        
        url = self.viewer.get_viewer_url()
        print(f"Investigation URL generated: {url[:100]}...")
        return url

            
    def start_patrol_mission(self, locations=None):
        """
        Execute an autonomous patrol mission.
        """
        print("ActiveNavigator: IMPERATIVE - Starting Autonomous Patrol.")
        
        # 1. Setup view
        self.setup_layers()
        
        if locations is None:
            # Generate a few locations around our center of interest (HeLa-2 dataset)
            # Base position from reference Neuroglancer state
            base = np.array([26275, 5306, 13756])
            locations = [
                base,
                base + [500, 0, 0],
                base + [0, 500, 0],
                base + [0, 0, 500]
            ]

        url = self.viewer.get_viewer_url()
        print(f"Patrol URL: {url}")

        for i, loc in enumerate(locations):
            print(f"\n--- Waypoint {i+1}/{len(locations)}: {loc} ---")
            
            # A. Navigate
            print("Navigator: Moving to target...")
            self.pilot.set_position(loc)
            
            # B. Visual Capture
            # Wait for "load" (simulated by sleep in capture_screenshot for now)
            screenshot_path = f"patrol_snap_{i}.png"
            self.eye.capture_screenshot(url, screenshot_path)
            
            # C. VLM Analysis
            scan_result = self.vlm.scan(screenshot_path)
            print(f"VLM Verdict: {scan_result['reasoning']}")
            
            # D. Decision/Log
            decision = "FLAG" if scan_result['is_flagged'] else "PASS"
            self.auditor.log_decision(
                segment_id="unknown_area", 
                location=loc.tolist(), 
                decision=decision, 
                reasoning=scan_result['reasoning']
            )
            
            if scan_result['is_flagged']:
                print(">> ALERT: Anomaly Detected! Logging for review.")
            else:
                print(">> Area Clear.")
                
            time.sleep(1) # Brief pause before next jump
            
        print("\nPatrol Mission Complete. Audit log updated.")

def main():
    parser = argparse.ArgumentParser(description="ANNA Navigator Demo")
    parser.add_argument('--ipv6', action='store_true', help='Use IPv6')
    parser.add_argument('--action', type=str, default='patrol', choices=['demo', 'orbit', 'patrol'], help='Action to perform')
    args = parser.parse_args()

    print("Launching Neuroglancer...")
    viewer = neuroglancer.Viewer()
    
    # Initialize ActiveNavigator
    navigator = ActiveNavigator(viewer)
    
    print(f"Neuroglancer running at: {viewer}")
    
    # Setup Layers
    navigator.setup_layers()
    
    print("Ready. Press Enter to run selected action...")
    input()
    
    if args.action == 'orbit':
        center = [26275, 5306, 13756]  # HeLa-2 dataset center
        navigator.pilot.set_position(center)
        navigator.pilot.orbit(center, radius=1000)
    elif args.action == 'demo':
        navigator.start_patrol_mission() # Map demo to patrol for now as it's the main feature
    elif args.action == 'patrol':
        navigator.start_patrol_mission()
    
    print("Finished. Press Enter to exit.")
    input()

if __name__ == "__main__":
    main()
