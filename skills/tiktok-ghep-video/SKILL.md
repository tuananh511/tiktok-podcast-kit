---
name: tiktok-ghep-video
description: Bước 2 làm video TikTok - ghép các clip Pexels và nhạc nền người dùng đã tải thành một video MP4 dọc 1080x1920 dưới 1 phút theo file kit_*.html của skill tiktok-kich-ban. Dùng khi người dùng đính kèm clip mp4, nhạc hoặc file kit và nói "ghép video", "dựng video", "render", "nối clip", "continue" hay muốn đổi clip, đổi nhạc, chỉnh âm lượng của video vừa ghép.
---

# Assemble the TikTok video (step 2 of 2)

One script does all the work. Users are often on the free plan, so don't open the kit, don't inspect the clips, don't write ffmpeg commands yourself and don't extract frames to check: the script picks the files, times the cuts, renders and verifies.

## Run

```bash
python3 <this skill's folder>/scripts/make_video.py
```

It searches the uploads folder and the current folder for the newest `kit_*.html`, clips, music and voice. Add `--in <folder>` if the attachments are elsewhere. Act on the last line it prints:

| Last line starts with | Do |
|---|---|
| `DONE` | Give the user the MP4 with a reply of 2-3 short lines. Mention any `NOTE` that affects them. |
| `PARTIAL` | Run the same command again. Finished scenes are cached, so it carries on. |
| `ORDER` | The clips aren't numbered. View the one contact sheet it names, match letters to the scene list it printed, and rerun with `--order "1=C,2=A,..."`. A letter may be used twice. |
| `STOP` | Tell the user in one sentence what is missing or wrong. |

## Options (only when asked)

- "Không trộn giọng" / they will add the voice themselves: `--no-voice-mix`. An attached voice then only sets the timing. With no voice file but a known length, `--total 52`.
- Music louder or softer: `--music-lufs -22` (default -26, quiet enough to sit under a voice). Start later in the track: `--music-start 12`.
- Change one clip: have them attach it as e.g. `3.mp4`, rerun; only that scene and the next one render again.
- `--fit blur` keeps the whole width of landscape clips over a blurred background (default crops to fill). `--look none` turns off the soft, slightly warm grade. `--fade 0` gives hard cuts.

Repeat earlier options on every rerun, since the script doesn't remember them.

## "Continue" after a limit

Run the same command straight away. Cached scenes in `ghep_work/` are reused. If it prints `STOP` because the files are gone, the workspace was reset: ask the user to attach the kit, clips and music again. The kit restores everything else, so don't ask about the script or the topic.
