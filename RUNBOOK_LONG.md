# Hey Kido – weekly full-length video (one per week, released on Sunday) (runs between 5 pm and 5 am Taipei only)

> **2026-12-31: Buffer can no longer publish to YouTube. Rendering steps here still apply, but scheduling, titles, uploading and playlists now follow RUNBOOK_DAILY.md (Zapier, one upload a day, keyword-first titles). Where this file says Buffer, use RUNBOOK_DAILY.md.**


One run = one new full-length landscape compilation (about 5–10 minutes), scheduled on YouTube
through **Buffer** for the next evening. Shorts keep going through Metricool (see RUNBOOK.md); do not touch them here.

## Steps

1. **Get the repo.** Attach `junaidtekie92/kids-shorts-media` with push access, clone to `/home/claude/kids-shorts-media`.
2. **Pick the compilation.** The first entry of `comps.json` whose `id` is not in `ledger.json → long_videos`.
   - If none is left, plan a new one and append it to `comps.json` in the same format: pick a theme
     — rotate the formats so the channel stays interesting: guessing games (`guess`: "Guess the Fruit", "Guess the Vehicle"),
     short stories with a kind lesson (`cards` with one sentence per card: friendship, sharing, helping, saying sorry,
     bedtime), counting, animal sounds, colours, opposites (big/small, fast/slow, day/night), "Toddler Learning Mix".
     Stories must be original (never retell a copyrighted book or use its title or characters), first add 8–12 NEW episodes for it to `episodes.json` (same format as
     the others, only icons in `tool/icons/`, simple true facts, titles not used before), render each with
     `python3 tool/gen.py ID` (check `--stills` first), then list 18–30 clips (new ones plus related older ones) in `clips`.
     Write `intro_title`, `intro_sub`, `side_title` (use `\n` for a line break), `side_sub`, `outro_sub`, `playlist`, and `yt`
     (title, description, tags) following the SEO rules below.
3. **Render missing clips.** For every id in `clips` without `videos/ID.mp4`, check `python3 tool/gen.py ID --stills`
   and render it with `python3 tool/gen.py ID` (episode types: `count`, `cards` (also used for short stories),
   `guess` = "Who am I?" silhouette, then the reveal).
4. **Build.** `python3 tool/compilation/make_comp.py ID` → `videos/ID.mp4`; it prints the duration and the chapter list.
   Look at two frames (`ffmpeg -ss 2` and `-ss 60`) to check text is not cut off.
5. **Push** the mp4 (and any new episodes) to `main`. Public link:
   `https://raw.githubusercontent.com/junaidtekie92/kids-shorts-media/main/videos/ID.mp4`
6. **Schedule with Buffer.** `get_account` (organization "My organization"), `list_channels` → the YouTube channel
   (Hey Kido). If there is no YouTube channel in Buffer, stop after step 4 and say so.
   `upload_asset` with the raw link (name `ID.mp4`); poll `list_assets` until `ready`.
   `create_post`: channelId = the YouTube channel, `schedulingType: "automatic"`, `mode: "customScheduled"`,
   `dueAt` = the next SUNDAY at 17:30 Asia/Taipei (`+08:00`) that has no YouTube post yet (Buffer free plan: only ONE YouTube post per day; weekdays are for cartoons), `assets: [{video:{id}}]`,
   `text` = full description (below), `metadata.youtube = {type: "regularVideo", title, categoryId: "27",
   madeForKids: true, privacy: "public"}`. Buffer's free plan holds max 10 scheduled posts: if full, stop and say so.
7. **Share for parents (free promotion).** If Buffer has a Pinterest and/or Facebook channel for Hey Kido, also queue one post
   on each (`addToQueue`) using the same video asset, written for PARENTS, e.g.
   "A calm 6-minute counting video for toddlers: count moons, ducks and balloons from 3 to 10 🧸 Watch the full video on YouTube: Hey Kido."
   Pinterest: use the board for that topic (`get_channel` → boards) and set `metadata.pinterest.url` to the YouTube channel
   https://www.youtube.com/@HeyKidoLearning. Never aim posts at children, never post in groups you don't own.
   Buffer free plan: 10 queued posts per channel — skip a channel if its queue is full.
8. **Keyword check (if the vidIQ tools are connected).** Before writing the title, look up 2–3 candidate phrases with vidIQ
   keyword research and start the title with the one parents search most that truly matches the video.
9. **Record** in `ledger.json → long_videos`: `{id, title, publish_at, buffer_post_id, playlist, playlist_added: false}`; commit, push.

## SEO / free promotion rules

- **Title** (≤ 90 chars): what parents search first ("Counting for Kids 1 to 10", "Animal Sounds for Kids",
  "Learn Colours for Toddlers"), then details, separated by `|`. No clickbait, nothing the video doesn't show.
- **Description**: the `yt.description` sentences; blank line; `Chapters:` + the chapter list printed by make_comp.py
  (first line must be `0:00 Intro`); blank line; `Watch more: Hey Kido playlists on our channel.`;
  blank line; 3 hashtags (e.g. `#learnnumbers #toddlerlearning #preschool`); blank line; `Illustrations: Twemoji (CC-BY 4.0).`
- Chapters let each part show up in Google/YouTube search on its own — always include them.
- Release at the same time every day (19:30 Taipei) so YouTube learns the rhythm.
- Never buy views, subscribers or "promotion" services; never re-use other people's videos, music or characters.
- Always `madeForKids: true`.

## Playlists

Buffer cannot add videos to playlists. Leave `playlist_added: false`; they are added in YouTube Studio
(browser) when Junaid is in a chat in the evening.

## Growth levers (legitimate only)

- **Long evergreen videos**: once the channel is phone-verified, every 4th compilation should be a 30–60 minute
  "Toddler Learning Mix" (counting + animals + colours + stories) — kids watch these on TVs and each one adds many watch hours.
- **Series & playlists**: name videos as series ("Guess the Animal #2", "Counting Fun #3") and add each to its playlist,
  so YouTube plays the next one automatically.
- **Translated titles/descriptions** (Spanish, Hindi, Arabic, Portuguese, Indonesian) on every long video.
- **Same release time every day.**
- **Never**: bought views/subscribers, sub-for-sub, misleading titles or tags, re-uploads of other people's videos,
  keyword stuffing, spam in groups or comments. These get channels demonetized or removed.

## Free promotion checklist (things done in YouTube Studio when Junaid is in an evening chat)

- Add each new long video to its `playlist`.
- Custom thumbnail: calm, bright, one big clear picture + 2–4 words (no shocked faces, no clickbait).
  Needs the channel to be phone-verified (Settings → Channel → Feature eligibility).
- Translate the title and description of each long video into Spanish, Hindi, Arabic, Portuguese and Indonesian
  (Studio → Subtitles → Add language → Title & description). Keep the translations simple and accurate.
- Hide old non-kids content (personal playlists/videos) so the channel looks like one clear kids channel.
- Share each new long video on the Hey Kido Pinterest/Facebook page through Buffer, written for PARENTS
  ("A calm 6-minute counting video for toddlers"), never aimed at children.
