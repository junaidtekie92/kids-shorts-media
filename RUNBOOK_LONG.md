# Hey Kido – nightly full-length video (runs between 5 pm and 5 am Taipei only)

One run = one new full-length landscape compilation (about 5–10 minutes), scheduled on YouTube
through **Buffer** for the next evening. Shorts keep going through Metricool (see RUNBOOK.md); do not touch them here.

## Steps

1. **Get the repo.** Attach `junaidtekie92/kids-shorts-media` with push access, clone to `/home/claude/kids-shorts-media`.
2. **Pick the compilation.** The first entry of `comps.json` whose `id` is not in `ledger.json → long_videos`.
   - If none is left, plan a new one and append it to `comps.json` in the same format: pick a theme
     (e.g. "Learn Numbers 1 to 10", "Animal Sounds", "Colours", "Shapes", "Bedtime/Space", "Fruits & Vegetables",
     "Things That Go", "Toddler Learning Mix"), first add 8–12 NEW episodes for it to `episodes.json` (same format as
     the others, only icons in `tool/icons/`, simple true facts, titles not used before), render each with
     `python3 tool/gen.py ID` (check `--stills` first), then list 18–30 clips (new ones plus related older ones) in `clips`.
     Write `intro_title`, `intro_sub`, `side_title` (use `\n` for a line break), `side_sub`, `outro_sub`, `playlist`, and `yt`
     (title, description, tags) following the SEO rules below.
3. **Build.** `python3 tool/compilation/make_comp.py ID` → `videos/ID.mp4`; it prints the duration and the chapter list.
   Look at two frames (`ffmpeg -ss 2` and `-ss 60`) to check text is not cut off.
4. **Push** the mp4 (and any new episodes) to `main`. Public link:
   `https://raw.githubusercontent.com/junaidtekie92/kids-shorts-media/main/videos/ID.mp4`
5. **Schedule with Buffer.** `get_account` (organization "My organization"), `list_channels` → the YouTube channel
   (Hey Kido). If there is no YouTube channel in Buffer, stop after step 4 and say so.
   `upload_asset` with the raw link (name `ID.mp4`); poll `list_assets` until `ready`.
   `create_post`: channelId = the YouTube channel, `schedulingType: "automatic"`, `mode: "customScheduled"`,
   `dueAt` = the next day 19:30 Asia/Taipei (`+08:00`) that has no other long video, `assets: [{video:{id}}]`,
   `text` = full description (below), `metadata.youtube = {type: "regularVideo", title, categoryId: "27",
   madeForKids: true, privacy: "public"}`. Buffer's free plan holds max 10 scheduled posts: if full, stop and say so.
6. **Record** in `ledger.json → long_videos`: `{id, title, publish_at, buffer_post_id, playlist, playlist_added: false}`; commit, push.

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
