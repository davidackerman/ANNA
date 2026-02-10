# ANNA Browser Subagent: Investigation SOP

This document serves as the master instruction set for the browser agent performing segmentation audits. Any agent task must follow these rules to ensure technical precision and consistency.

## 1. Initial State & Setup
- **Disable 3D Sections**: Always locate the "Sections" checkbox in the bottom-right of the 3D view and **uncheck it**. 3D view must be unclipped.
- **Toggle Context**: Enable relevant neighboring meshes (or "All Meshes") before beginning.
- **Wait for Render**: Wait at least 15-20 seconds after toggling meshes to ensure the GPU has caught up before starting any movement.

## 2. Advanced ID Identification
- **Hover to ID**: When investigating a potential merge or interface, hover the cursor over the questionable mesh.
- **Read the Label**: Look at the top-left layer tabs/legend to identify the ID under the cursor.
- **Report the Contacts**: Always document the IDs of all segments involved in a potential merge or closely touching a fragment.

## 3. Deep-Dive Exploration & False Merges
- **False Merge Detection**: Actively look for "bridges" or "islands" within a segment that appear to be different biological objects. A segment is a "false merge" if it contains two or more mitochondria that are physically contiguous in the mesh but clearly distinct in the EM.
- **Surface Patrol**: Do not rely on static views. Rotate and **move the focus point along the entire surface** of the target mesh.
- **Vigilant 2D Browsing**: For long or complex meshes, systematically scroll through the EM slices (Z-scroll) and zoom in/out at potential bottlenecks to verify the membrane boundary.

## 4. Proximity Verification (The "Touch" Rule)
- **Verified Neighbors Only**: When reporting neighboring IDs, ensure they are in **actual close proximity** or touching. Do not list every ID in the field of view.
- **Mesh Probing**: Move the camera close to the suspected contact site and hover to confirm which specific ID is interacting with the target.

## 5. Media & Reporting
- **Narrative Screenshots**: Screenshots must capture the "Hover ID" tooltip or layer highlights during contact.
- **Detailed Explanation**: Provide a step-by-step narrative of the "walkthrough" across the mesh (e.g., "From coordinates A to B, the mesh is solid; at C, a thin neck appears...").
