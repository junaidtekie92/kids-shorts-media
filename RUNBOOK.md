# Hey Kido – monthly publishing run

Metricool's free plan publishes at most **20 posts per calendar month**. Posts over the limit fail with
"You have reached your Metricool account limit". So once a month we schedule exactly the posts the
next month can take, spread out, and we only make new videos when the stock of unpublished ones runs low.

## ledger.json

`done` lists every video that was ever scheduled, with `status`:
- `published` – went live on YouTube
- `expected` – scheduled inside the monthly limit, not yet live
- `failed_limit` – its Metricool post failed (over the limit), so the video is still unpublished and can be scheduled again
- `queued` – scheduled again by a monthly run (it has a new `publish_at` and `metricool_id`)

## Steps for one monthly run (runs around the 26th, plans the NEXT calendar month)

1. **Get the repo.** Attach `junaidtekie92/kids-shorts-media` with push access and clone it to
   `/home/claude/kids-shorts-media`.
2. **Update statuses.** For every `expected` or `queued` entry whose `publish_at` is in the past, look it up
   with Metricool `getScheduledPosts` (brand `8397036`, Asia/Taipei; ask for 2 days at a time, longer ranges are too big)
   and set `status` to `published` or `failed_limit` from the YouTube provider status.
3. **Count the next month.** Fetch Metricool posts for the next calendar month (in chunks) and count YouTube posts
   that are not drafts. Free slots = `monthly_limit` (20) minus that count. If 0, stop.
4. **Choose release days.** Spread the free slots evenly over the month (about one every 1–2 days), at
   `publish_time_taipei` (19:00 Asia/Taipei). Never two on the same day.
5. **Pick videos.** Take `failed_limit` entries first (oldest first; their video is already at
   `videos/ID.mp4`), then episodes from `episodes.json` that are not in the ledger at all
   (render them with `python3 tool/gen.py ID` after checking `--stills`, and push the mp4).
   Only if fewer than 20 unpublished videos would be left afterwards, add 10 new episodes to `episodes.json`
   (only icons in `tool/icons/`, simple true facts, varied themes and subjects, no repeated titles).
6. **Write search-friendly text (SEO)** for each one, from what the video really shows:
   - **Title** (under 70 characters): the phrase a parent would type goes first, then the detail, then one emoji.
     Examples: `Counting 1 to 8 for Kids | Learn Numbers with Cookies 🍪`,
     `ABC Phonics A to E for Toddlers | A is for Apple 🍎`, `Animal Sounds for Kids | Cow, Dog, Cat, Duck 🐮`,
     `Learn Colours for Toddlers | Red, Yellow, Green 🌈`.
   - **Description**: 2–3 plain sentences saying what the child learns, using the same key phrases naturally
     (e.g. "learn numbers", "counting for toddlers", "preschool learning"); then
     `New learning Shorts from Hey Kido every few days.`; then 3 relevant hashtags, e.g. `#shorts #learnnumbers #toddlerlearning`;
     then `Illustrations: Twemoji (CC-BY 4.0).`
   - **Tags**: 8–12, broad and specific (e.g. "counting for kids", "learn numbers", "numbers 1 to 10",
     "toddler learning videos", "preschool learning", "kids education", "cookies").
   - Never misleading or stuffed: every word must match the video (YouTube removes misleading metadata).
7. **Schedule each** with Metricool `createScheduledPost`: `blogId` `8397036`, media
   `https://raw.githubusercontent.com/junaidtekie92/kids-shorts-media/main/videos/ID.mp4`, provider `youtube`,
   `text` = description, `youtubeData = {title, type: "short", privacy: "public", tags, category: "EDUCATION",
   madeForKids: true, isAiGeneratedContent: false}`. Check first that the same video is not already scheduled that month.
8. **Record** each as `status: "queued"` with the new `publish_at` and `metricool_id`, commit and push.

## Rules

- Never schedule more than 20 YouTube posts in one calendar month.
- Only our own original animations. Never re-use anyone else's video, music or characters.
- Always `madeForKids: true`.
- If any step fails, stop and say what failed; do not post twice.
