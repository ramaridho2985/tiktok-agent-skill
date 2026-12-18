# Referensi tool

12 skrip, semuanya Python 3.10+ standar library. Path relatif terhadap root repo
(di bundle Claude Desktop semuanya ada di `scripts/`). Setiap tool punya `--help`-nya sendiri: jalankan
tanpa argumen untuk melihat dokumentasi lengkap.

## Daftar isi
[hookscore](#hookscorepy) · [caption](#captionpy) · [fetch](#fetchpy) · [teardown](#teardownpy) ·
[swipe](#swipepy) · [analytics](#analyticspy) · [retention](#retentionpy) · [deadair](#deadairpy) ·
[safezone](#safezonepy) · [clips](#clipspy) · [shopcalc](#shopcalcpy) · [publish](#publishpy) ·
[Skema data](#skema-data-normal)

---

## hookscore.py
`skills/tt-script/hookscore.py` — menilai hook 1-3 detik pertama.

```bash
python3 skills/tt-script/hookscore.py --hook "kalimat" [--text "teks layar"] [--keyword "frasa"] [--json]
python3 skills/tt-script/hookscore.py hooks.txt --keyword "frasa"        # satu hook per baris: "ucapan || teks layar"
```

| properti | arti | cara menaikkan |
|---|---|---|
| SPECIFICITY | angka, harga, nama, waktu vs kata hype | ganti "keren banget" dengan "Rp 79 ribu" |
| ADDRESS | bicara ke satu orang ("kamu"/"you") di 5 kata pertama, atau `POV:` | buka dengan "kamu" |
| STAKES | ada yang hilang/didapat | sebut biayanya |
| CURIOSITY | loop terbuka yang tidak ditutup sendiri | buang klausa "karena..." |
| BREVITY | 5-16 kata, tanpa salam | potong salam/intro |
| SEARCH | frasa ada di 8 kata pertama (hanya dengan `--keyword`) | majukan kata kunci |
| ALIGNMENT | ucapan dan teks layar berbagi kata kunci (hanya dengan `--text`) | samakan kata benda inti |

Verdict = 65% rata-rata + 35% properti terlemah. Band: **STRONG ≥68**, **WORKABLE ≥52**, **WEAK**.
Klasifikasi formula dari `hooks.json` (28 formula). Heuristik soal kata-kata, bukan prediksi views.

## caption.py
`skills/tt-seo/caption.py` — linter paket pencarian.

```bash
python3 skills/tt-seo/caption.py --keyword "frasa" --caption "..." | --caption-file cap.txt \
    [--text "teks layar"] [--spoken "kalimat pertama"] [--json]
```
Cek: FRONT (frasa di 60 karakter pertama), CHANNELS (caption/teks/ucapan), HASHTAGS (3-6, spesifik,
#fyp tidak berguna), LENGTH, BAIT (pancingan engagement → FAIL), ASK (pertanyaan nyata), CLAIMS
(klaim kesehatan/penghasilan/jaminan → FAIL), CASE (huruf kapital semua, emoji berlebih). Skor 0-100.

## fetch.py
`skills/tt-teardown/fetch.py` — data publik TikTok via yt-dlp ke satu skema.

```bash
python3 skills/tt-teardown/fetch.py video <url> [--subs] [--out f.json]
python3 skills/tt-teardown/fetch.py profile @handle [--limit 30] [--out f.json]
python3 skills/tt-teardown/fetch.py tag <hashtag> [--limit 30]
python3 skills/tt-teardown/fetch.py comments <url> [--limit 200]
python3 skills/tt-teardown/fetch.py download <url> [--dir media]
python3 skills/tt-teardown/fetch.py normalize export.json     # yt-dlp dump, export Apify, atau list manual
```
Butuh `pip install -U "yt-dlp[default,curl-cffi]"`. Kalau TikTok memblokir listing, pakai daftar URL
atau `normalize` dari export tool lain. Tidak pernah login atau memakai cookie.

## teardown.py
`skills/tt-teardown/teardown.py` — ukur file video (butuh ffmpeg).

```bash
python3 skills/tt-teardown/teardown.py video.mp4 [--srt video.srt] [--out folder] [--json]
```
Output: frame hook (0 / 0.5 / 1 / 1.5 / 2 / 3 detik), contact sheet, jumlah cut, cut di 3 detik pertama,
rata-rata panjang shot, shot terpanjang, cek 9:16, loudness LUFS, jeda hening awal, kata-kata di 3 detik pertama.

## swipe.py
`skills/tt-trend/swipe.py` — outlier per niche.

```bash
python3 skills/tt-trend/swipe.py data.json [--min 2.0] [--top 10] [--mode creator|set] [--json]
```
`creator`: views ÷ median kreator itu sendiri (minimal 4 video per kreator). `set`: ÷ median seluruh data
(untuk hasil hashtag). Persentil share-rate & save-rate → kualitas `deep` / `mixed` / `shallow`.
Ringkasan pola: durasi, formula, hashtag, sound.

## analytics.py
`skills/tt-analytics/analytics.py` — export TikTok Studio (kolom EN/ID, CSV/XLSX) atau JSON fetch.

```bash
python3 skills/tt-analytics/analytics.py export.csv [--json]
```
Deteksi otomatis bentuk per-video vs harian. Metrik: hold (rata-rata tonton ÷ durasi), engagement, share,
save, follow per 1k views, % For You, kelipatan vs median. Kuartil atas vs bawah + "biggest separator".
Pola durasi, hari (≥14 video), jam (≥20 video). Paham format angka Indonesia (`12.345`, `31,5`, `rb`, `jt`).

## retention.py
`skills/tt-analytics/retention.py` — kurva retensi.

```bash
python3 skills/tt-analytics/retention.py --points "0:100,1:72,3:55,8:40" [--srt video.srt] [--duration 34] [--json]
python3 skills/tt-analytics/retention.py curve.csv
```
Hook hold di 1s & 3s, cliff tercuram (dengan kalimat yang diucapkan di sana jika ada SRT), slide per detik,
ekor naik (tanda rewatch), dan "FIX FIRST".

## deadair.py
`skills/tt-edit/deadair.py` — daftar potong dari transkrip.

```bash
python3 skills/tt-edit/deadair.py take.srt [--gap 0.5] [--target 45] [--edl cuts.edl] [--json]
```
Tipe potongan: LEAD-IN, INTRO, GAP, FILLER (EN+ID), RETAKE, CTA-EARLY. Menulis EDL keep-list CMX3600.

## safezone.py
`skills/tt-edit/safezone.py` — cek kotak teks/harga/wajah terhadap UI TikTok.

```bash
python3 skills/tt-edit/safezone.py --box "nama:x,y,w,h" [--box ...] [--shop] [--svg overlay.svg]
```
Koordinat piksel frame 1080x1920 atau pecahan 0-1. Exit code 1 jika ada FAIL (bisa dipakai di skrip).
`--svg` menulis overlay panduan untuk editor.

## clips.py
`skills/tt-clips/clips.py` — kandidat klip dari konten panjang.

```bash
python3 skills/tt-clips/clips.py long.srt [--min 20] [--max 75] [--top 8] [--rewards] [--json]
```
Skor OPEN (via hookscore), STANDALONE, DENSITY, PAYOFF; tag `NEEDS NEW HOOK`. `--rewards` = ≥61 detik.

## shopcalc.py
`skills/tt-shop/shopcalc.py` — matematika TikTok Shop.

```bash
python3 skills/tt-shop/shopcalc.py video --views N --orders N --gmv N [--commission %] [--returns %]
python3 skills/tt-shop/shopcalc.py batch videos.csv          # title,views,orders,gmv[,commission][,returns]
python3 skills/tt-shop/shopcalc.py target --gmv-goal N --gpm N [--commission %]
python3 skills/tt-shop/shopcalc.py live --viewers N --avg-watch-s N --orders N --gmv N --minutes N
```

## publish.py
`skills/tt-publish/publish.py` — Content Posting API resmi.

```bash
export TIKTOK_ACCESS_TOKEN=...      # token OAuth milikmu sendiri, di environment, bukan di chat
python3 skills/tt-publish/publish.py creator
python3 skills/tt-publish/publish.py draft video.mp4 [--confirm]
python3 skills/tt-publish/publish.py direct video.mp4 --title "..." --privacy LEVEL [--no-duet] [--no-stitch]
        [--no-comment] [--cover-ms N] [--brand-organic] [--brand-content] [--aigc] [--confirm]
python3 skills/tt-publish/publish.py status <publish_id>
```
Tanpa `--confirm` hanya dry run. Chunking otomatis (≤64 MB satu chunk). Menolak branded content privat.

---

## Skema data normal

Semua tool riset membaca bentuk ini (output `fetch.py`):

```json
{
  "id": "7372846510293", "url": "https://www.tiktok.com/@x/video/7372846510293", "creator": "x",
  "caption": "...", "hashtags": ["skincare"], "views": 120000, "likes": 9000, "comments": 300,
  "shares": 1200, "saves": 2500, "duration": 34, "upload_date": "20261102", "music": "original sound",
  "engagement_rate": 10.83, "share_rate": 1.0, "save_rate": 2.083
}
```
Angka yang tidak ada tetap `null`, tidak pernah ditebak.
