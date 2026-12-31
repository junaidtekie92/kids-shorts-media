# Hey Kido – ONE upload a day (replaces the Buffer steps in the other runbooks)

Since 2026-12-30 Buffer's free plan refuses automatic YouTube publishing. All long videos now go up through the
**Zapier YouTube tools** (`youtube_upload_video`, `youtube_add_video_to_playlist`, `youtube_make_api_get_request`,
`youtube_make_api_mutating_request`). Uploads are **public at once** (no scheduling), so the daily task runs at
17:23 Asia/Taipei and the video is live around 17:30. Shorts stay on Metricool (RUNBOOK.md). Strategy:
the doc "Hey Kido — YouTube Growth & Monetization Operating System".

Channel: Hey-Kido, `UCw80BfzvY0W3U8H-SX8PEdA`. Work only 17:00–05:00 Taipei.

## 0. Guard: never two long uploads a day, never the same video twice
`youtube_find_video` with `channel_id`, `order: date`, `published_after` = today 00:00 +08:00. If a video longer than
3 minutes (or any cartoon/compilation/marathon title) is already up today, stop: nothing to do.
Every video in `ledger.json` with `status: "published"` or a `youtube_id` is never uploaded again.

## 1. What goes up today (weekly rotation, Taipei weekday)
| Day | Video |
| --- | --- |
| Mon, Wed, Fri | **new Nova episode** (AI for Kids). Render it first (RUNBOOK_CARTOON.md steps 2–4). |
| Tue, Sun | **learning compilation** from stock: first `ledger.json → long_videos` with `status: "stock"`; if none, a comps.json entry whose mp4 is in `videos/` but not in the ledger; if none, build the next one (RUNBOOK_LONG.md steps 1–5). |
| Thu | **story episode**: first `cartoons` entry with `status: "stock"`; otherwise render the next episode of Pebble → Ruby → Rex → Bibi in turn. |
| Sat | **marathon**: first `marathons` entry with `status: "stock"`; otherwise build one with `python3 tool/marathon.py <id> <6 episode ids>` from 6 published episodes of one series not yet in a marathon (Nova first, then the series with most episodes). |
If today's item can't be made, use any other stock item instead of skipping the day.

## 2. Title, description, tags (keyword first)
- **Nova:** `<Question or topic>? AI for Kids – Nova Robot Ep N (Ages 4–8)` (≤ 70 chars). E.g. "How Does AI Listen? AI for Kids – Nova Robot Ep 7 (Ages 4–8)".
- **Story:** `<Lesson or topic> – Kids Cartoon – <Series name> Ep N`, e.g. "Learning to Share – Kids Cartoon – Pebble & Friends Ep 2".
- **Marathon:** `AI for Kids – Nova Robot Episodes 1–6 (12 min) | Learn AI for Kids` / `<Series> – Kids Cartoon Marathon (N min)`.
- **Compilation:** its `yt.title` from comps.json (already keyword-first).
- **Description:** first 2 lines = the main phrase in a natural sentence + what the child learns, true to the script
  (read the episode JSON; never describe what isn't in it). Then `Chapters:` (every video > 3 min; marathons use the
  chapters from tool/marathon.py, compilations the stored `description`). Then
  `Watch all episodes in order: <playlist name> playlist on the Hey Kido channel.`, the next episode's title, the line
  `Hey Kido makes calm, true learning videos for toddlers and kids aged 2 to 8: AI for Kids, counting, ABC, animals and bedtime stories.`,
  3 hashtags (`#aiforkids #robotsforkids #kidslearning` for Nova), credits `Voices: Kokoro TTS. Illustrations: Twemoji (CC-BY 4.0).`
- **Tags:** 6–9, from the phrases in the strategy doc's keyword table that truly fit.
- **Localizations:** Hindi (`hi`) and Urdu (`ur`) title + 2-sentence description, simple and accurate, for every Nova
  video and every marathon.

## 3. Upload
`youtube_upload_video`: `video` = raw GitHub URL of the pushed mp4, `privacy_status: "public"`, `made_for_kids: true`,
`category_id: "27"`, `default_language: "en"`, `default_audio_language: "en"`, tags, localizations.
If it fails, stop and report; do not retry in the same run.

## 4. Playlist
Add the new video with `youtube_add_video_to_playlist` to its playlist (ids in `ledger.json → playlists`). If the
playlist doesn't exist yet, create it with `youtube_make_api_mutating_request` POST
`https://www.googleapis.com/youtube/v3/playlists?part=snippet,status` (public, keyword-first title such as
"Pebble & Friends – Kids Cartoon Stories | Hey Kido", "Animals for Kids | Hey Kido") and save its id in the ledger.
**Backlog:** also add up to 3 older published videos that have `playlist_added: false` (oldest first).

## 5. Record and push
Set the ledger entry's `status: "published"`, `youtube_id`, `publish_at`, `how: "zapier"`, `playlist_added`; commit and push
(`git -c push.negotiate=true push origin main`).

## 6. Sunday extra: weekly report
On Sundays, also read the last 7 days from Metricool (views, watch time, subscribers, best video) and post a 5-line
report at the end of the run: totals, best video, and one suggested change for next week.

## Rules that never change
Original characters and stories only; every fact true and simple; made-for-kids always on; no clickbait; never buy views
or subscribers; one long upload a day.
