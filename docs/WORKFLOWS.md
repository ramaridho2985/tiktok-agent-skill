# Alur kerja siap pakai

Contoh prompt yang bisa langsung kamu ketik ke Claude, dan apa yang terjadi di baliknya.

## 1. Dari nol sampai video pertama (creator baru)

```
Aku mau mulai TikTok soal masak hemat untuk anak kos. Punya waktu 5 jam seminggu, faceless.
Bikinin rencana minggu pertama dan naskah video pertama.
```
`tt-plan` → positioning, pilar, series, kalender → `tt-script` → 5 hook (diskor), naskah per beat →
`tt-seo` → caption, hashtag, teks layar.

## 2. "Kenapa views aku kecil?"

```
Ini export TikTok Studio aku (lampiran). Views mentok 300-an, kenapa?
```
`tt-analytics` → `analytics.py` → kuartil atas vs bawah, tuas terbesar → minta screenshot retensi
2 video → `retention.py` → detik penonton pergi + kalimatnya → 3 perubahan untuk 5 video berikutnya.
Tanpa data: `tt-audit` → tabel merah/kuning/hijau → SATU perbaikan.

## 3. Riset kompetitor

```
Kompetitorku @akunA @akunB @akunC. Apa yang lagi jalan dan bisa aku bikin minggu ini?
```
`tt-trend` → `fetch.py profile` per akun → `swipe.py` → 5 outlier + kualitas share/save → 3 ide dalam
gayamu → hook dikirim ke `tt-script`.

## 4. Bedah satu video viral

```
https://www.tiktok.com/@x/video/123 — kenapa ini bisa 2 juta views? Aku mau remake untuk niche aku.
```
`tt-teardown` → `fetch.py download` → `teardown.py` (frame hook, tempo, loudness) → tabel 8 lapis →
3 yang dicuri, 1 yang jangan → brief remake.

## 5. Affiliate TikTok Shop

```
Aku affiliate, produknya blender portable Rp 129 ribu, komisi 12%. Bikinin video yang laku.
```
`tt-shop` → gali sudut dari ulasan → 3 hook (produk di 3 detik) + 1 badan video → cek klaim →
`tt-seo` → setelah tayang, `shopcalc.py batch` urutkan video by GPM.

## 6. LIVE jualan

```
Jumat jam 8 malam aku live 2 jam, 6 produk fashion. Bikinin rundown dan skrip host + moderator.
```
`tt-live` → rundown per menit, loop pitch 3 menit per produk, 5 kalimat pembuka, FAQ moderator,
video teaser → setelah live: `shopcalc.py live`.

## 7. Repurpose podcast

```
Ini SRT podcast 58 menit aku. Ambil 8 klip TikTok terbaik.
```
`tt-clips` → `clips.py` → kandidat + tag NEEDS NEW HOOK → hook baru diskor → perintah ffmpeg + reframing →
`tt-seo` per klip.

## 8. Sebelum posting

```
Cek video ini sebelum aku upload: final.mp4, caption di cap.txt, teks hook di 90,260,900,220.
```
`tt-preflight` → hookscore + caption + safezone + teardown + cek label AI/disclosure/musik/klaim → **GO** atau **FIX**.

## 9. Upload via API (opsional)

```
Upload final.mp4 ke TikTok aku sebagai draft.
```
`tt-publish` → dry run ditampilkan → kamu jawab ya → `publish.py draft --confirm` → cek status.
