<div align="center">

# TikTok Edit Kit — Lite

**Beat-synced kinetic-text videos for TikTok, Reels and Shorts, made by Claude Code.**

[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](#install)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
![macOS · Linux · Windows (beta)](https://img.shields.io/badge/runs%20on-macOS%20·%20Linux%20·%20Windows%20(beta)-555)
![No telemetry](https://img.shields.io/badge/telemetry-none-2ea44f)

<img src="docs/kinetic.webp" width="270" alt="Kinetic text demo">

Give it a song and a few lines of words: big captions land on the beat, slams flash and shake,<br>
phrases whip out, and the video ends with the sound and loops without a seam.

</div>

## Made with the kit

Real edits, each made by Claude with this kit from a short request. Click a title for the full video.

<table>
<tr>
<td align="center" valign="top" width="33%">
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/techno-anatomy.mp4"><img src="docs/examples/ex-techno.webp" width="210" alt="Techno Anatomy"></a><br>
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/techno-anatomy.mp4"><b>Techno Anatomy</b></a> ▶ 🔊<br>
<sub>An original techno track (kick, bass, percs) in a bunker rave where every layer drives something: the kick pumps the speakers and the crowd, the bass lights the LED wall, the percs fire the lasers. 24 s · 9:16</sub>
</td>
<td align="center" valign="top" width="34%">
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/drop-anatomy-silent.mp4"><img src="docs/examples/ex-drop.webp" width="210" alt="Drop Anatomy"></a><br>
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/drop-anatomy-silent.mp4"><b>Drop Anatomy</b></a> ▶<br>
<sub>The same idea on a song the user sent: a factory hall where presses, gears and lights run on the song's kick, bass and percs, a dancing crowd, and the drop. 23 s · 9:16</sub>
</td>
<td align="center" valign="top" width="33%">
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/phonk-anatomy.mp4"><img src="docs/examples/ex-phonk.webp" width="210" alt="Phonk Anatomy"></a><br>
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/phonk-anatomy.mp4"><b>Phonk Anatomy</b></a> ▶ 🔊<br>
<sub>An original phonk beat (cowbell, 808, drums) in a night-drift scene where each layer gets its own motion. 24 s · 9:16</sub>
</td>
</tr>
</table>

<table>
<tr>
<td align="center" valign="top" width="50%">
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/film-edit-silent.mp4"><img src="docs/examples/ex-film.webp" width="300" alt="Film edit"></a><br>
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/film-edit-silent.mp4"><b>Film edit</b></a> ▶<br>
<sub>"Like this Super-8 travel edit, with my clips." 11 free stock clips cut on the reference's frames, with per-shot grade, white holds and a film gate. 13 s · 4:3</sub>
</td>
<td align="center" valign="top" width="50%">
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/dark-film-rebuild-silent.mp4"><img src="docs/examples/ex-dark.webp" width="300" alt="Same edit, other clips"></a><br>
<a href="https://github.com/yefimchuk-mabel-insight/tiktok-edit-kit/releases/download/examples/dark-film-rebuild-silent.mp4"><b>Same edit, other clips</b></a> ▶<br>
<sub>A fresh Claude session with only the kit rebuilt the film edit from 12 unrelated dark clips in ~36 min, with nobody helping. 13 s · 4:3</sub>
</td>
</tr>
</table>

<sub>🔊 = the track is ours, so the video has sound. The others are silent here because their sound is someone else's song; on TikTok you add the sound in the app.</sub>

## Install

In Claude Code, two commands:

```
/plugin marketplace add yefimchuk-mabel-insight/tiktok-edit-kit
/plugin install tiktok-edit-kit-lite@tiktok-edit-kit
```

Then just ask, in any language: *"make a kinetic text TikTok of these lines to my song"*.

On the first run Claude checks your machine and offers to install what's missing: Node 22+, ffmpeg, and Python 3 with numpy.
There is no Docker and no account, and **nothing is uploaded** — everything renders on your computer.

## What you get

| | |
|---|---|
| **On the beat** | `beatgrid.py` turns the song into the video length and the beat frames, and places your words on the hits (`--words "WE WERE \| so_we KEPT RUNNING!"`). |
| **The look** | Condensed caps fitted to the width, soft serif "breath" words, slams with a flash and a shake, an inverted frame, a phrase whip. |
| **The finish** | `finish.py` adds motion blur, bloom and grain without blending the cut frames. |
| **Checked before you post** | `verify.py` checks that the length equals the sound, that the flashes are bright and that the loop seam is clean. `sync.py` measures a real upload, sound vs. picture in ms. |
| **Your setup, proven** | `doctor.mjs` checks the machine; `selftest.py` proves every tool works and compiles on your Python. |

The rules inside come from real complaints: "not on the beat", "the end is silent", "the loop jumps".

## Pro: any edit → yours

![How it works](docs/how-it-works.webp)

Found an edit you love and there's no CapCut template for it? Give Claude **the video (or its link) and your clips or photos.**
Pro measures the edit frame by frame and rebuilds it on your footage. Before you see it, it checks the result against the
original, **shot by shot**:

![Reference vs your clips](docs/ref-to-result.webp)

| Film / travel | Dark film | Depth text | Cut-out layers |
|:---:|:---:|:---:|:---:|
| ![Footage](docs/footage.webp) | ![Dark footage](docs/footage-dark.webp) | ![Depth text](docs/depthtext.webp) | ![Layered](docs/layered.webp) |

- every cut, including 2-frame montages and dark intros; flashes, light leaks, inverts and the film gate;
- the grade of each shot (tone match), the motion inside each shot (motion match), and banding;
- a review page in your language, with **reference | yours** side by side;
- 9 building blocks (anime in beta);
- about 30 minutes to a first draft. The kit tells you up front which of your clips are too calm or missing.

**[TikTok Edit Kit Pro on Agensi →](https://www.agensi.io)**

<sub>Demo media: free stock clips/photos and template renders (credits: `docs/CREDITS.md`).</sub>

| | Lite (free) | Pro |
|---|---|---|
| Kinetic text on the beat | ✓ | ✓ |
| "Make it like this video" (a file or a link) | | ✓ |
| Shot-by-shot tone and motion match, side-by-side check | | ✓ |
| Building blocks for clips and photos | 1 | 9 |
| Edits without an example: style from your words | | ✓ |

## FAQ

**Does it post for me?** No. It makes the video file. You post it yourself.

**Why is my render silent?** On purpose: add the sound inside TikTok, so it plays from the start and the loop restarts with it.

**Does it need a GPU?** No. A native run on macOS is the fastest. Windows is in beta: it should work, but it is not tested on a real machine yet; please open an issue if something breaks.

**Something broke.** Open an [issue](../../issues/new/choose) with the output of `node scripts/doctor.mjs` and the last lines of
the failing command.

## Licence

MIT. HyperFrames is a separate project with its own licence.
