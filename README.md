# KairoCut

**Cut on the cue. Check the frame.** KairoCut gives coding agents local video tools over MCP and a Python CLI. Detect quiet gaps and audio hits, trim dead air, burn timed captions, and check a contact sheet before export.

[![CI](https://github.com/m4stanuj/kairocut/actions/workflows/ci.yml/badge.svg)](https://github.com/m4stanuj/kairocut/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Watch the demos

These short MP4s come with the renderer and an original synthesized score. Click a frame or title to open its video. The [creator video index](REFERENCE-VIDEOS.md) links to 44 additional examples from Priyaansh, including all nine supplied clips.

| Lyric motion · 6 s | Beat cut · 6 s | Captioned portrait · 5 s |
| --- | --- | --- |
| [<img src="demo/showcase/lyric.png" width="240" alt="Original lyric typography beside a spinning record">](demo/showcase/lyric.mp4) | [<img src="demo/showcase/beat.png" width="135" alt="Beat-cut radial type and hit markers">](demo/showcase/beat.mp4) | [<img src="demo/showcase/portrait.png" width="135" alt="Illustrated portrait with an inset caption">](demo/showcase/portrait.mp4) |
| [Watch lyric motion](demo/showcase/lyric.mp4) · Text enters on authored cues alongside a rotating record. | [Watch the beat cut](demo/showcase/beat.mp4) · Graphic cuts land on 12 half-second score hits. | [Watch the portrait edit](demo/showcase/portrait.mp4) · One second of silence is cut from a synthetic 9:16 source before SRT burn-in. |

| Motion effects · 6 s | Illustrated story · 6 s | 3D turntable · 6 s |
| --- | --- | --- |
| [<img src="demo/showcase/effects.png" width="135" alt="Kinetic type in a motion effects study">](demo/showcase/effects.mp4) | [<img src="demo/showcase/paper.png" width="135" alt="Animated monsoon illustration with paper hills">](demo/showcase/paper.mp4) | [<img src="demo/showcase/orbit.png" width="240" alt="Perspective-projected rotating cube">](demo/showcase/orbit.mp4) |
| [Watch the effects](demo/showcase/effects.mp4) · Word punch, marker wipe, and count-up. | [Watch the story](demo/showcase/paper.mp4) · Layered hills, independent rain motion, and paper texture. | [Watch the turntable](demo/showcase/orbit.mp4) · An eight-vertex mesh rotates with depth sorting and perspective projection. |

The [portrait contact sheet](demo/showcase/portrait-before-captions.png) shows the cut before captions. The published clips are compact previews at 24 fps with H.264 video and AAC audio. The turntable is rendered entirely by the demo script.

## Why and how it works

Agents need timestamps and frames they can inspect. KairoCut exposes those directly so an agent can check the cut, diagnose framing, and review subtitle placement before handoff.

1. **Probe.** Read duration, dimensions, codecs, and frame rate with FFprobe.
2. **Find cues.** Use optional librosa for musical tempo and beats, the FFmpeg fallback for approximate energy onsets, or optional WhisperX for speech alignment.
3. **Edit.** Trim silence first and write or retime captions for the shortened timeline. For 9:16 footage, the subtitle option applies a bottom inset sized for a 420 px reference margin at 1080×1920.
4. **Review.** Build a contact sheet from the draft, inspect cue boundaries at full size, then encode with CPU H.264 and probe the exported file.

| Built-in tool | Requires |
| --- | --- |
| Probe, silence detection/cut, frames and contact sheets | FFmpeg and FFprobe |
| Subtitle burn-in | FFmpeg built with libass |
| Beat analysis | FFmpeg. Optional librosa adds the musical beat tracker. |
| URL input | Optional yt-dlp |
| Word transcription and alignment | Optional WhisperX and its language/model assets |
| MCP transport | Optional FastMCP |

The [skill catalog](skills) includes workflows for beat transitions, lyric cards, kinetic captions, portrait shorts, and illustrated stories. Those are agent recipes. The tools above and the runnable gallery are shipped in the repo.

## Run it locally

Use Python 3.12 and put FFmpeg and FFprobe on PATH. Use an FFmpeg build with libass for the subtitle demo. These commands work from the checkout root.

```sh
git clone https://github.com/m4stanuj/kairocut.git
cd kairocut
python -m pip install pillow
python scripts/showcase.py
python scripts/showcase.py --scene portrait --scene beat --output output/review
```

Use the CLI on your own media. It runs without FastMCP.

```sh
python mcp/video_director_server.py --cli probe input.mp4
python mcp/video_director_server.py --cli beats soundtrack.wav
python mcp/video_director_server.py --cli cut-silence input.mp4 cut.mp4
python mcp/video_director_server.py --cli contact-sheet cut.mp4 preview.png
python mcp/video_director_server.py --cli burn-subtitles cut.mp4 captions.srt final.mp4 --safe-zone-9x16
```

Use the safe-zone flag for a 9:16 input with short subtitle cues and check it against your target platform overlay. Write captions against the cut, since trimming changes the timeline.

### Connect an agent

Install FastMCP into the Python environment you want your client to launch. The [example JSON](mcp_config.example.json) shows the stdio server command. Use an absolute path to the script and the matching Python interpreter when configuring your client.

```sh
python -m pip install fastmcp
codex mcp add kairocut -- python /absolute/path/to/kairocut/mcp/video_director_server.py
```

For Claude Code, the local plugin manifest lives in [.claude-plugin/plugin.json](.claude-plugin/plugin.json). External motion editors and companion repositories are listed in [credits](CREDITS.md).

**Agent prompt to try**

> Probe my 9:16 clip. Find pauses longer than 0.4 seconds, generate a cut in a new file, and show a contact sheet. Retiming matters, so use the cut timeline when adding my SRT. Give me the final MP4 and its duration.

## Creator reference gallery

These nine supplied clips are featured below. The [full 44-video index](REFERENCE-VIDEOS.md) includes all six clipping comparisons, the motion gallery, the ISRO 3D explainer, and the homepage montage. The clips link to their original MP4s hosted by **Priyaansh / aansh.ai**. The credited artists, shows, and streamers are listed beside the relevant examples.

| Watch the original example | What to look for | Source credit |
| --- | --- | --- |
| [Arz Kiya Hai](https://cdn.sanity.io/files/fr9bn9rb/production/43e415e63097cc7ff474b1c0bcaa5951ad631ac0.mp4) | Atmospheric lyric composition | Priyaansh motion demo · Anuv Jain track |
| [Khat](https://cdn.sanity.io/files/fr9bn9rb/production/523f1f5a6d12796a6ee1c3ca6691659b4f7700bf.mp4) | Painterly scene and lyric placement | Priyaansh motion demo · Navjot Ahuja track |
| [Parvah Nahi](https://cdn.sanity.io/files/fr9bn9rb/production/34809a1e64041528384d3d95510accdc81170d3f.mp4) | Doodles over animated footage | Priyaansh motion demo |
| [India’s Got Latent comic reel](https://cdn.sanity.io/files/fr9bn9rb/production/b669f2edaf6c2d21eb00d797a23faf5249349730.mp4) | Comic-panel crops and reactions | Priyaansh motion demo · India’s Got Latent, MC Stan episode |
| [Afsos](https://cdn.sanity.io/files/fr9bn9rb/production/db6b8c1963566e584b4bdede532ebf32f1fc4447.mp4) | Silhouette treatment and restrained type | Priyaansh motion demo · Anuv Jain and AP Dhillon track |
| [Dooron Dooron](https://cdn.sanity.io/files/fr9bn9rb/production/da59999b555a64959bdc3f108835b11ddd578ed3.mp4) | Night lighting and lyric contrast | Priyaansh motion demo · Paresh Pahuja track |
| [IShowSpeed · edited](https://priyaanshai.vercel.app/clipping/speed-after.mp4) | Facecam split and timed caption hits | Priyaansh clipping demo · @IShowSpeed |
| [CarryisLive · raw](https://priyaanshai.vercel.app/clipping/carry-before.mp4) | Source gameplay and facecam arrangement | Priyaansh clipping demo · @CarryisLive |
| [Total Gaming · edited](https://priyaanshai.vercel.app/clipping/ajju-after.mp4) | Centered gameplay, title, and language-aware captions | Priyaansh clipping demo · @TotalGaming093 |

Explore more in Priyaansh's [motion gallery](https://priyaanshai.vercel.app/motion), [public skills](https://priyaanshai.vercel.app/skills), [effects](https://priyaanshai.vercel.app/effects), [3D examples](https://priyaanshai.vercel.app/3d), and [beat/edit recipes](https://priyaanshai.vercel.app/capcut-edits).

## Verify

```sh
python -m pip install fastmcp pillow pytest ruff
ruff check mcp scripts tests
python -m pytest -q
```

See [credits and media provenance](CREDITS.md) and the [MIT license](LICENSE). Maintained by [Mast Anuj](https://github.com/m4stanuj).
