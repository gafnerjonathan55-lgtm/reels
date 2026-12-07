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
   (IG / YT / TT, whatever is available) + verdict. Benchmarks (realistic for a new faceless facts page, set 2026-12-07):
   - Like-to-view: 6%+ "מצוין 🔥", 3-6% "טוב ✅", 1.5-3% "בינוני", under 1.5% "חלש".
   - Share-to-view (the strongest growth signal): 1%+ "ויראלי 🚀", 0.4-1% "טוב", 0.15-0.4% "בינוני", under 0.15% "חלש".
   - Verdict, judged 24h+ after posting: "הצליח ✅" if 300+ views AND (like ratio 3%+ OR share rate 0.4%+);
     "לא הצליח ❌" if 300+ views and neither; under 300 views = "לא קיבל דחיפה מהאלגוריתם" (the first 1-2 seconds / hook
     did not hold people); under 24h old = "מוקדם לשפוט".
   - Most useful comparison: each video vs the MEDIAN of the account's last 10 videos on the same platform
     ("פי 2 מהחציון" / "חצי מהחציון"). Mention it for the best and worst video.
4. Then one line with followers per platform.

## B. Supply check (every report)
All three platforms are now fed only from Buffer (the old TikTok-app schedule was deleted on 2026-12-07).
Look at Buffer `list_posts` status `["scheduled"]` for the org. If, for any platform, nothing is scheduled after
tomorrow 12:00 Israel time AND no drafts are waiting, put this FIRST in the report:
`🔴🔴 אין סרטונים מתוזמנים מעבר למחר ב-<platform>!` and one line: approve on
https://claude.ai/artifact/Se9rvxTpZoZhwNGXgFzuh7 (or say the nightly run failed, if no drafts were made).

## C. Delivery
Always finish by sending the report with the PushNotification tool (in <routine_summary> tags),
even when everything is fine; the owner wants a ping at the end of every run.
Keep it phone-readable: short lines, emojis ok, no tables.
