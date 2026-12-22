# SEA_Beacon_A (TRELLIS remake + part/team fix, 2026-12-20)

- Source: TRELLIS.2 image-to-3D GLB (/mnt/data/jellydrift-trellis/models/SEA_Beacon_A.glb) on voice-vm-1.
- Fix pass 2026-12-20: moving part and Team material separated. Faces labeled on the raw GLB (spatial rules from Blender v2 structure + green-color detection), labels carried through decimation as material indices, then split into Body + part objects. Overlay renders verified on VM (/mnt/data/jellydrift-trellis/fixed12/SEA_Beacon_A/overlay_*.png).
- Mesh: Body 58910 + Rotor 6090 tris, Rotor pivot (0,0,10.65) Blender.
- Materials: Body (PBR textures in export/textures/), Team (white, no texture; Dock whitens team tile for game team-color multiply). Team 2489 faces (tower ring band z 5.35..5.85, spatial rule).
- Sockets: Signal (0,0,10.65) Blender.
- Export: FBX + LOD1 FBX (axis_forward -Z, axis_up Y, triangles) in export/, source blend in source/, previews in preview/.
- Previous fused TRELLIS deliverable backed up on PC in JellyDrift/IncomingArt_backup_20261220_trellis1/SEA_Beacon_A/; Blender v2 original in JellyDrift/IncomingArt_backup_20261220/SEA_Beacon_A/.
- Unity import: Tools/Dock.py + Tools/DockTextures.py --install (Dock pipeline).
