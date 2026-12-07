# Stats + TikTok check for the morning and evening reports

Used by the morning report (07:41) and the nightly run (19:31). Everything here is READ-ONLY:
never post, schedule, edit or delete anything while collecting stats. Write the report in Hebrew.

## A. Stats on the last 6 published videos
1. Buffer (org `6b166e1174cfbab4ba1464f2`): `list_posts` with status `["sent"]`, `includeMetrics: true`,
   sort `dueAt` desc. Take the 6 most recent distinct videos (group by video URL; one video = up to 3 platforms).
2. Extra source while it works: Windsor.ai (`get_fields` before `get_data`, no force_refresh).
   Instagram account `17841475184653269`: followers_count and per-media media_caption, media_views,
   media_reach, media_like_count, media_shares, media_saved (last_7dT).
   TikTok (connector `tiktok_organic`): total_followers_count and per-video views / likes / shares.
   If Windsor says the trial/plan ended, skip it and say so in one line.
3. For each of the 6 videos, one short line: hook (a few English words) + views, likes, shares per platform
   (IG / YT / TT, whatever is available) + verdict:
   - Like-to-view: 8%+ "מצוין 🔥", 4-8% "טוב ✅", 2-4% "בינוני", under 2% "חלש".
   - Share rate 1%+ = "ויראלי פוטנציאלי 🚀".
   - "הצליח ✅" if 200+ views AND (like ratio 4%+ OR share rate 0.5%+); "לא הצליח ❌" if 200+ views and neither;
     under 200 views after 24h = "לא קיבל דחיפה מהאלגוריתם"; under 24h old = "מוקדם לשפוט".
4. Then one line with followers per platform.

## B. TikTok supply check (every report)
Videos 001-021 were scheduled directly in the TikTok app; the last one there goes out on **2026-12-14**.
TikTok coverage ends on the later of 2026-12-14 and the date of the latest TikTok post that is scheduled in
Buffer (TikTok channel `6b1673165ead0a865d41d072`, `list_posts` status `["scheduled"]`).
If coverage ends tomorrow or earlier (Israel date), put this as the FIRST line of the report:
`🔴🔴 צריך לחדש סרטוני טיקטוק! הסרטונים בטיקטוק נגמרים ב-<date>`
and add one line on what to do: approve the TikTok drafts on the approval page
(https://claude.ai/artifact/Se9rvxTpZoZhwNGXgFzuh7), or schedule more videos in the TikTok app.

## C. Delivery
Always finish by sending the report with the PushNotification tool (in <routine_summary> tags),
even when everything is fine; the owner wants a ping at the end of every run.
Keep it phone-readable: short lines, emojis ok, no tables.
