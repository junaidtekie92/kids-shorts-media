# Long compilation videos (uploaded directly in YouTube Studio, not via Metricool)

comp01_counting_3_to_10 = e032, e020, e007, e001, e005, e010, e018, e023 (counts 3→10), 1280x720, ~3.5 min.
Published 2026-12-09: https://youtu.be/ynTwEHQyFSc (playlist "Counting for Kids | Learn Numbers with Hey Kido").

How it was built:
1. Render page.html at 1280x720 three times with ?m=frame, ?m=intro, ?m=outro (copy hey_kido_logo.png and the Baloo font next to it).
2. Each clip: overlay the vertical Short (scaled to 720 high) in the centre of frame.png.
3. Intro 3 s + clips + outro 4 s, all encoded with:
   -c:v libx264 -preset slow -crf 30 -r 30 -pix_fmt yuv420p -tune animation -c:a aac -b:a 40k -ac 1 -ar 44100
4. Join with the concat demuxer (-c copy). Keep the file under 3.8 MB so it can be uploaded through the browser.
