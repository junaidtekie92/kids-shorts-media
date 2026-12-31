# Hey Kido Cartoons – one new voiced episode per night (work only 5 pm – 5 am Taipei)

> **2026-12-31: Buffer can no longer publish to YouTube. Rendering steps here still apply, but scheduling, titles, uploading and playlists now follow RUNBOOK_DAILY.md (Zapier, one upload a day, keyword-first titles). Where this file says Buffer, use RUNBOOK_DAILY.md.**


Four original series live in `tool/cartoon/series.json` (characters, voices, colours, premise, episode list):
**Pebble & Friends** (feelings & friendship), **Rocket Ruby** (space), **Little Rex** (dinosaurs), **Bibi the Bus** (vehicles), **AI for Kids with Nova** (what AI is, how it learns, staying safe — ages 4–8).
Each run makes ONE episode, Nova every other day, the other four series in turn on the days between (see the daily-limit rule) (next episode number of that series
not yet in `ledger.json → cartoons`). When a series has finished its list, write 5 more episode ideas for it in `series.json`.

## Setup (each run)
`pip install --break-system-packages kokoro-onnx soundfile` (the script downloads the free Kokoro voice model itself).

## Daily-limit rule (IMPORTANT)
Buffer's free plan allows ONLY ONE YouTube post per day. Before scheduling, list the Buffer posts for the coming weeks and
pick the first day from tomorrow that has NO YouTube post and is NOT a Sunday (Sundays are kept for the weekly long video).
Every video goes out at 17:30 Asia/Taipei.
**Series choice:** AI for Kids with Nova comes first. If the video on the day before the chosen day is NOT a Nova episode,
make the next Nova episode; otherwise make the next episode of the other series in turn (Pebble → Ruby → Rex → Bibi).
**Failed posts:** first look for Buffer posts with status `error`; move each one (edit_post, customScheduled) to the next
free day instead of making a new episode that night.

## Steps
0. **First**, if `ledger.json → cartoons` has an entry with `status: "rendered_not_scheduled"` (its mp4 is already in
   `videos/cartoons/`), schedule that one (step 5) instead of making a new episode, then set its status to `scheduled`.
   The next new episode in the rotation then follows the last series in the ledger.
1. Clone `junaidtekie92/kids-shorts-media` (push access) to `/home/claude/kids-shorts-media`.
2. **Write the script** `tool/cartoon/episodes/<series>_eNN.json` (format: see the top of `tool/cartoon/make_episode.py`
   and `episodes/pebble_e01.json` as the model). Rules:
   - 2–3.5 minutes: 4–6 scenes, 25–40 lines. A Narrator line opens and closes the episode.
   - Ages 2–5: short sentences (max ~14 words a line), warm and simple, one clear lesson or true fact
     from the episode `idea`; invite the child to join in ("Can you count with me?").
   - Characters keep their personalities from `series.json`. Only cast names that exist in that series; other
     things appear as props using icons that exist in `tool/icons/`.
   - Use `action` (hop / wiggle / spin) on about a third of character lines; `x` positions 0.12–0.88, never overlapping.
   - Set `next` to the next episode's title.
   - Nova (AI) episodes: every fact must be true and simple; never claim AI is alive, has feelings like people, or is always right;
     always include a short safety/grown-up reminder where it fits. Title format: see RUNBOOK_DAILY.md §2 (`<Question>? AI for Kids – Nova Robot Ep N (Ages 4–8)`).
   - 100% original: no existing TV characters, names, songs, catchphrases or plots.
3. `python3 tool/cartoon/make_episode.py ID --stills` → look at the PNGs in /tmp (no text cut off, characters not overlapping).
4. `python3 tool/cartoon/make_episode.py ID` → `videos/cartoons/ID.mp4`. Push it.
   Raw link: `https://raw.githubusercontent.com/junaidtekie92/kids-shorts-media/main/videos/cartoons/ID.mp4`
5. **Schedule** (Buffer, same as RUNBOOK_LONG step 6) at **17:30 Asia/Taipei** on the next free day (daily-limit rule above):
   regularVideo, madeForKids true, public, categoryId "1" (Film & Animation).
   Title: `<Episode title> | <Series name> Episode N | Cartoon for Kids` (≤ 90 chars).
   Description: 2 sentences about the story and its lesson; `Watch all episodes in the <Series name> playlist.`;
   `#cartoonforkids #kidsstories #toddlers`; `Voices: Kokoro TTS. Illustrations: Twemoji (CC-BY 4.0).`
   Uploads go through **Buffer only** (Junaid's choice). Playlists ("<Series name> | Hey Kido Cartoons") are added later
   in YouTube Studio during an evening chat; record `playlist_added: false`.
6. Record in `ledger.json → cartoons`: `{id, series, episode, title, publish_at, how, playlist_added}`; commit, push.
7. If anything fails, stop and say what failed; never post the same episode twice.
