---
name: tiktok-kich-ban
description: Bước 1 làm video TikTok 9:16 dưới 1 phút kiểu podcast nhẹ nhàng - biến một chủ đề hoặc bài viết thành kịch bản, prompt TTS ElevenLabs có tag cảm xúc, danh sách clip Pexels cần tải theo từng cảnh và gợi ý nhạc nền chill. Dùng khi người dùng muốn làm video TikTok, Reels, Shorts, viết kịch bản video ngắn, lời đọc podcast, prompt ElevenLabs hoặc đưa content và bảo "làm video". Chưa ghép video; bước ghép là skill tiktok-ghep-video.
---

# TikTok script kit (step 1 of 2)

Input: a topic, article or notes. Output: one HTML kit file holding the TTS prompt, the Pexels shot list, music links and the TikTok caption. The same file is the only thing step 2 needs, so it also carries the context across chats.

Users are often on the free plan, so spend few tokens: ask no questions (pick the strongest single angle yourself), do no web search, draft only inside the command below, and never repeat the script or shot list in chat, since the kit shows them.

## Do this: one command

```bash
python3 <this skill's folder>/scripts/build_kit.py <<'KIT'
title: Vì sao ta hay thức khuya
lang: vi
voice: nữ trầm ấm, thủ thỉ, tốc độ chậm vừa
music: lofi chill piano | calm ambient night
caption: Có những đêm mình thức, chỉ vì ban ngày chưa kịp sống cho mình. #podcast #chualanh #thucdem
---
[softly] Có bao giờ bạn mệt rã rời… mà vẫn không muốn ngủ?
> woman phone bed night | city lights night
[thoughtful] Không phải vì bạn lười đâu. [pause] Chỉ là cả ngày hôm đó… chưa có phút nào thật sự là của bạn.
> tired office worker | crowded subway
KIT
```

Each scene is one block: a spoken line, then `> main query | backup query`. Header keys are all required. The script prints the estimated length and any problem. If it prints `FIX`, edit only the bad lines in the `plan.txt` it names (sed or an edit tool), then run `build_kit.py --plan <that file>`. Don't resend the whole script.

Then give the user the HTML file and reply in at most 5 short lines, in their language: the title, the estimated length, and the next step (download the clips named 1.mp4, 2.mp4…, one music track, make the voice, then open a NEW chat with the kit and clips and ask to "ghép video"). A new chat keeps the context short, which uses less of their limit.

## Writing the voice-over

It should feel like one person talking quietly to one listener late at night, not an ad or a lecture.

- Language of the content; `lang` is `vi`, `en` or another code. Vietnamese: 130-155 syllables in total. English: 105-125 words. That lands at 42-55 s, under the 60 s cap.
- 7-9 scenes, each 4-8 s (about 12-24 Vietnamese syllables). Fewer clips means less for the user to download.
- Scene 1 is the hook: a question or small confession that the listener recognises in themselves, within 3 seconds. No greeting, no "hôm nay chúng ta sẽ".
- Middle: one idea only. Show it through something concrete (an object, an hour, a gesture), then turn it so the listener sees it differently.
- Last scene: a quiet line that stays with them, or a soft question they would answer in the comments. No "nhớ like và follow".
- Short spoken sentences. Write numbers, units and abbreviations as they are read aloud ("ba mươi phần trăm").
- Use only facts found in the user's content or that are widely settled. Never invent statistics, studies or quotes. For health, money or law, keep to reflection and suggest a professional rather than giving instructions.

## ElevenLabs tags (Eleven v4 or v3)

- English, in square brackets, placed before the words they shape. Zero to two per scene, changing only where the feeling changes; too many makes the voice unstable.
- Safe for this style: `[softly]` `[warmly]` `[thoughtful]` `[curious]` `[whispers]` `[sighs]` `[exhales]` `[soft chuckle]` `[slows down]` `[pause]` `[gentle, reassuring]`.
- Match the tag to the picture: rain or night goes with `[softly]`, a sunrise or a smile with `[warmly]`.
- Never use `<break>` or SSML; these models don't support it. Pause with `…`, `[pause]` or a new sentence. CAPITALS stress a word: once per script at most.

## Pexels queries

- English, 2-4 words, naming something a camera can film ("hands holding coffee"), never an abstraction ("loneliness").
- Keep one visual world (light, season, time of day) across scenes so clips from different authors sit together.
- If the topic is illness, crime, debt or anything unflattering, choose shots without recognisable faces: the Pexels licence doesn't allow showing identifiable people in a bad light.

## "Continue" after a limit

Look for `kit_*.html` in the outputs folder: if it exists, just hand it over. If only `plan.txt` exists, run `--plan`. Otherwise redo the command from the content earlier in the chat. Don't apologise or recap. For several videos, make one kit per reply so a cut never loses more than one.
