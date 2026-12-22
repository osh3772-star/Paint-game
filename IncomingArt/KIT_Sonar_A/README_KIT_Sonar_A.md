# KIT_Sonar_A (TRELLIS remake + part/team fix, 2026-12-20)

- Source: TRELLIS.2 image-to-3D GLB (/mnt/data/jellydrift-trellis/models/KIT_Sonar_A.glb) on voice-vm-1.
- Fix pass 2026-12-20: moving part and Team material separated. Faces labeled on the raw GLB (spatial rules from Blender v2 structure + green-color detection), labels carried through decimation as material indices, then split into Body + part objects. Overlay renders verified on VM (/mnt/data/jellydrift-trellis/fixed12/KIT_Sonar_A/overlay_*.png).
- Mesh: Body 13813 + Dish 2183 tris, Dish pivot (0,-0.20,0.10) Blender (TRELLIS dish is top disc, pivot moved from v2 front).
- Materials: Body (PBR textures in export/textures/), Team (white, no texture; Dock whitens team tile for game team-color multiply). Team 908 faces (dish rim dots, spatial rule).
- Sockets: Signal (0,-0.348,0.05) Blender.
- Export: FBX (axis_forward -Z, axis_up Y, triangles) in export/, source blend in source/, previews in preview/.
- Previous fused TRELLIS deliverable backed up on PC in JellyDrift/IncomingArt_backup_20261220_trellis1/KIT_Sonar_A/; Blender v2 original in JellyDrift/IncomingArt_backup_20261220/KIT_Sonar_A/.
- Unity import: Tools/Dock.py + Tools/DockTextures.py --install (Dock pipeline).
