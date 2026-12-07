# Nightly run: prepare tomorrow's 3 reels for approval

Account: faceless English "mind-blowing facts" Reels page **@gafnerjonathan55** for a mainly US audience.
Goal: every evening have exactly 3 new videos waiting as Buffer drafts, then tell the owner (in Hebrew)
so he approves them on the approval page. Nothing is ever published without his approval: only create **drafts**.

Approval page (owner opens it, approves or deletes; it schedules approved posts at 16:35 / 19:35 / 02:35 Israel time = 9:35am / 12:35pm / 7:35pm New York):
https://claude.ai/artifact/Se9rvxTpZoZhwNGXgFzuh7

## IDs
- Buffer organization: `6b166e1174cfbab4ba1464f2`
- Instagram channel: `6b166ed85ead0a865d41b2d4`
- YouTube channel: `6b1672ea5ead0a865d41cf81`
- TikTok channel: `6b1673165ead0a865d41d072`
- Cloudinary cloud `hdktwg7y`, folder `reels/`
- GitHub repo: https://github.com/gafnerjonathan55-lgtm/reels (videos are hosted here first, then imported to Cloudinary)

## Steps
1. `git clone --depth 1 https://github.com/gafnerjonathan55-lgtm/reels` and work inside it.
2. Buffer `list_posts` (org above, status `draft`, first 100). Group drafts by their video URL (assets[0].source).
   - If 3 or more videos are already waiting, do not make new ones. Just send the reminder (step 7) listing them.
   - Otherwise you need `3 - waiting` more videos.
3. Take videos from `queue.json` first, in order: an item is available only if its Cloudinary video
   (`public_id`, resource_type video) has NEITHER tag `posted` NOR tag `buffered`
   (Cloudinary `search-assets`, expression `resource_type:video AND (tags=posted OR tags=buffered)`).
4. If the queue runs out, make NEW videos (one at a time):
   a. Pick a topic not used before (check every id in queue.json, `posted`, and `scripts/*.json`).
      Surprising, TRUE, easy to picture, broad US appeal (animals, space, the body, history, food, inventions, records).
      If you are not completely sure a fact is true, verify it with a web search or pick another.
      Look at the latest morning-report learnings if any are noted in `notes.md` (what topics/hooks did best).
   b. Next number = highest existing number + 1 (e.g. `022`). id = `NNN-short-slug`.
   c. Write `scripts/<id>.json` (see the header of `tools/make_reel.py`): 7-10 lines, about 60-90 words (20-30 s).
      The owner said earlier videos had too little information, so every video must teach something real:
      - Line 1: the hook (the wildest claim, under 9 words).
      - Then the WHY / HOW: the actual explanation (the mechanism, cause or story), not a restatement of the hook.
      - At least 2 concrete specifics: a number, a name, a place, a date, a comparison ("that's like X").
      - One extra surprising detail near the end (a bonus fact or twist), so viewers who stay are rewarded.
      - Last line: "Follow for a new mind-blowing fact every day."
      Keep sentences short and spoken (max ~12 words each); no filler lines like "Crazy, right?".
      Every line gets 1-2 fitting emoji and 1-2 `hl` words.
      Rotate `theme` (red, blue, purple, green, orange, teal) so neighbours differ.
   d. `pip install --break-system-packages -q kokoro-onnx soundfile` (once), then
      `python3 tools/make_reel.py scripts/<id>.json videos/<id>.mp4`. Must be 12 s or longer.
      Extract 2-3 frames with ffmpeg and look at them; fix the script and re-render if anything looks wrong.
   e. Caption, same style as queue.json:
      `<hook sentence with 1-2 emoji> <short punch line>\n\nFollow for a new brain-breaking fact every day 🤯 Send this to someone who didn't know!\n\nWhich fact should we do next? Comment below 👇\n\n#facts #didyouknow #<topic tags...> #mindblown`
   f. `git add` the video and script, commit, `git push`. Then Cloudinary `upload-asset`
      (resource_type video, file = `https://raw.githubusercontent.com/gafnerjonathan55-lgtm/reels/main/videos/<id>.mp4`,
      public_id `reels/<id>`). Use the returned `secure_url`.
   g. Append `{id, public_id, caption, video_url}` to `queue.json` and commit + push.
5. For each chosen video create Buffer DRAFTS (`create_post`, `saveToDraft: true`, `schedulingType: "automatic"`,
   assets `[{"video":{"url": <video_url>}}]`, text = caption):
   - Instagram: metadata `{"instagram":{"type":"reel","shouldShareToFeed":true,"isAiGenerated":true}}`
   - YouTube: metadata `{"youtube":{"type":"short","title": <hook, max 90 chars> + " #shorts","categoryId":"27","madeForKids":false,"privacy":"public","isAiGenerated":true}}`
   - TikTok: for EVERY video (the old TikTok-app schedule was deleted on 2026-12-07; 001-003 were the last ones posted from there).
     Append " #fyp #foryou" to the caption. metadata `{"tiktok":{"isAiGenerated":true,"title": <hook>}}`
   Then tag the Cloudinary asset `buffered` (`manage-asset-tags`, command add, resource_type video).
   If a draft fails, report the error; never retry more than once; never publish.
6. Never use `shareNow`, never schedule, never edit or delete posts that are already scheduled or sent.
7. Finish with a short message in Hebrew (it is sent to the owner's phone):
   "🎬 3 סרטונים מחכים לאישור" + one line per video (the hook in English + link to the video file),
   then the approval page link, then how many ready videos are left in the queue.
   If something failed (e.g. GitHub push, Cloudinary, Buffer), say so clearly at the top.
   Then add the evening stats section: follow `tools/REPORT_STATS.md` (stats on the last 6 published videos,
   and the TikTok supply check whose red line goes FIRST in the message when it applies).
   Always send the whole message with the PushNotification tool at the end of the run.
