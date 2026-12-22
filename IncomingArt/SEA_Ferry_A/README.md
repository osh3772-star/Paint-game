# SEA_Ferry_A (TRELLIS remake, 2026-12-20)

- Source: TRELLIS.2 image-to-3D GLB (/mnt/data/jellydrift-trellis/models/SEA_Ferry_A.glb), postprocessed in Blender 4.2.16 headless on voice-vm-1.
- Postprocess: scale to spec dims, origin per spec, decimate collapse, PBR textures extracted (BaseColor/Roughness/Metallic, 1024px), socket empties added, FBX export (axis_forward -Z, axis_up Y, triangles).
- Measured dims (W x D x H m): 5.406x10.019x4.228
- Triangles LOD0: 65000 / LOD1: 22750
- Mesh: single Body. Radar fused into Body; origin waterline, min z -0.626
- Sockets: Dock (0,4.0,2.05), Signal (0,-4.85,2.45) Blender
- Materials: Body (PBR textures in export/textures/).
- Previous Blender v2 deliverable backed up on PC in JellyDrift/IncomingArt_backup_20261220/SEA_Ferry_A/.
- Unity import: Tools/Dock.py + Tools/DockTextures.py --install (Dock pipeline). Moving-part animation (Rotor/Lid/Dish/Turn/Radar) not available until parts are separated; sockets preserved.
