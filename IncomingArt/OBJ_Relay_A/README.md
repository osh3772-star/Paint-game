# OBJ_Relay_A (TRELLIS remake, 2026-12-20)

- Source: TRELLIS.2 image-to-3D GLB (/mnt/data/jellydrift-trellis/models/OBJ_Relay_A.glb), postprocessed in Blender 4.2.16 headless on voice-vm-1.
- Postprocess: scale to spec dims, origin per spec, decimate collapse, PBR textures extracted (BaseColor/Roughness/Metallic, 1024px), socket empties added, FBX export (axis_forward -Z, axis_up Y, triangles).
- Measured dims (W x D x H m): 1.316x1.316x2.408
- Triangles LOD0: 33000
- Mesh: single Body. Rotor fused into Body
- Sockets: Signal (0,0,2.2) Blender
- Materials: Body (PBR textures in export/textures/).
- Previous Blender v2 deliverable backed up on PC in JellyDrift/IncomingArt_backup_20261220/OBJ_Relay_A/.
- Unity import: Tools/Dock.py + Tools/DockTextures.py --install (Dock pipeline). Moving-part animation (Rotor/Lid/Dish/Turn/Radar) not available until parts are separated; sockets preserved.
