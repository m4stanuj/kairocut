# Anime Impact Edit Template

High-retention beat/drop impact preset combining:
1. **Hit-Stop / Punch-In Zoom (`apply_anime_impact`)**: Single-frame invert flash (`40ms`) + `1.18x` punch-in zoom (`120ms`).
2. **Procedural SFX (`generate_sfx` + `mix_sfx`)**: Generate impact/whoosh WAVs via Earshot (`earshot make "cinematic sub impact"`) and align at `impact_time_sec`.
3. **3D Prop Overlay (`render_3d_prop`)**: Watertight `.png`/`.glb` technical props via Sculta WASM.

## CLI Example
```bash
python mcp/video_director_server.py --cli generate-sfx "ui click" sfx_click.wav
python mcp/video_director_server.py --cli render-3d "prop = box(1,1,1)" prop.png --view iso
python mcp/video_director_server.py --cli anime-impact input.mp4 output.mp4 --t 1.25 --freeze 0.12 --zoom 1.18
```
