# Replacement run: the owner rejected a video -> make a new one

The owner reviews the 3 nightly drafts on the approval page. "🗑️ מחק" deletes the video's drafts from Buffer.
He asked that a rejected video is replaced by a new one and sent to him again for approval.

1. `git clone --depth 1 https://github.com/gafnerjonathan55-lgtm/reels` and work inside it (IDs are in tools/NIGHTLY.md).
2. Find rejected videos:
   - Cloudinary `search-assets`: `resource_type:video AND tags=buffered AND NOT tags=posted AND NOT tags=rejected`
     (fields public_id,tags). These are videos that were sent to Buffer.
   - Buffer `list_posts` (org `6b166e1174cfbab4ba1464f2`, status `["draft","scheduled","sending","sent","error"]`, first 100,
     page through if needed). Collect the Cloudinary public_ids in their asset URLs (`.../upload/v<version>/<public_id>.mp4`).
   - A buffered video whose public_id is in NO Buffer post was rejected (deleted on the approval page).
3. If none were rejected, stop quietly: final message just "אין סרטונים שנדחו" (one line).
4. For each rejected video:
   a. Tag it `rejected` in Cloudinary (manage-asset-tags add, resource_type video).
   b. Add one line under the heading of notes.md: `<date> נדחה ע"י הבעלים: <hook>` so future topics/hooks avoid that style.
   c. Make ONE replacement: take the next available queue item, or make a new video, exactly as in NIGHTLY.md steps 3-5
      (different topic from the rejected one; drafts only; tag `buffered`). Commit + push notes.md / queue.json changes.
5. Finish with a short Hebrew message sent with the PushNotification tool:
   "🔄 החלפתי N סרטונים שדחית" + one line per new video (hook + link to the video file) + the approval page link
   https://claude.ai/artifact/Se9rvxTpZoZhwNGXgFzuh7
Never schedule, publish, edit or delete posts. Drafts only.
