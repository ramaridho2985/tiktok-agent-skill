<div align="center">

<img src="assets/banner.svg" alt="tiktok-agent-skill — 16 skill Claude dan 12 tool Python untuk menjalankan akun TikTok" width="100%">

<h3>16 skill Claude untuk menjalankan akun TikTok dari riset sampai upload,<br>dengan 12 tool Python yang benar-benar jalan.</h3>

<p>
  <a href="https://github.com/ramaridho2985/tiktok-agent-skill/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/ramaridho2985/tiktok-agent-skill/ci.yml?branch=main&style=for-the-badge&label=CI&logo=githubactions&logoColor=white" alt="CI"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/deps-stdlib%20only-3fb950?style=for-the-badge" alt="stdlib only">
  <img src="https://img.shields.io/badge/Claude-Code%20%2B%20Desktop-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="Claude Code + Desktop">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/ramaridho2985/tiktok-agent-skill?style=for-the-badge&color=111111" alt="MIT"></a>
</p>
<p>
  <img src="https://img.shields.io/badge/skills-16-fe2c55?style=flat-square" alt="16 skills">
  <img src="https://img.shields.io/badge/tools-12-25f4ee?style=flat-square" alt="12 tools">
  <img src="https://img.shields.io/badge/hook%20formula-28-white?style=flat-square" alt="28 hook formula">
  <img src="https://img.shields.io/badge/tes-15%20%C2%B7%203%20OS-8250df?style=flat-square" alt="15 tes, 3 OS">
  <img src="https://img.shields.io/badge/bahasa-ID%20%2B%20EN-ff9f1c?style=flat-square" alt="ID + EN">
  <a href="https://github.com/ramaridho2985/tiktok-agent-skill/stargazers"><img src="https://img.shields.io/github/stars/ramaridho2985/tiktok-agent-skill?style=flat-square&color=yellow" alt="stars"></a>
</p>

<b>
<a href="#-mulai-dalam-60-detik">Mulai</a> ·
<a href="#-install">Install</a> ·
<a href="#-16-skill">16 skill</a> ·
<a href="#-12-tool-yang-benar-benar-jalan">Tool</a> ·
<a href="#-contoh-nyata">Contoh</a> ·
<a href="docs/WORKFLOWS.md">Alur kerja</a> ·
<a href="docs/TOOLS.md">Referensi tool</a> ·
<a href="#%EF%B8%8F-batasan-yang-jujur">Batasan</a>
</b>

<sub>Dwibahasa Indonesia + English · Paham TikTok Shop by Tokopedia · Claude Code <b>dan</b> Claude Desktop</sub>

</div>

---

## ⚡ Mulai dalam 60 detik

```bash
# 1. pasang plugin di Claude Code
/plugin marketplace add ramaridho2985/tiktok-agent-skill
/plugin install tiktok-agent@tiktok-agent-skill

# 2. isi profil suara (sekali saja)
#    ~/.claude/tiktok/voice.md  dan  ~/.claude/tiktok/niche.md

# 3. minta apa saja
> bikinin 3 hook buat video review serum kulit berminyak
> ini export TikTok Studio aku, kenapa views turun?
> cek video ini sebelum aku upload
```

> [!TIP]
> Tidak pakai Claude Code? Unduh `tiktok-agent-skill.skill` dari [Releases](../../releases) dan unggah di
> **Claude Desktop → Settings → Capabilities → Skills**. Detailnya di bagian [Install](#-install).


---

## 💡 Kenapa ada repo ini

Kebanyakan "skill TikTok" berisi satu prompt panjang yang menyuruh Claude "bikin konten viral". Hasilnya
generik: pembuka "hai guys", hashtag #fyp, dan klaim algoritma yang tidak pernah dikonfirmasi TikTok.

Repo ini kebalikannya:

| Masalah umum | Yang dilakukan tiktok-agent-skill |
|---|---|
| Hook dinilai pakai perasaan | `hookscore.py` menilai 6-7 properti, mengenali 28 formula, dan menyebut properti terlemah + cara memperbaikinya |
| Hook hanya ditulis sebagai kalimat | Setiap hook ditulis di **3 kanal**: yang diucapkan, teks di layar (banyak orang nonton tanpa suara), dan frame pertama |
| Views dibandingkan mentah | `swipe.py` membandingkan views dengan **median kreatornya sendiri**, lalu mengecek share & save rate supaya kelihatan mana ide yang benar-benar menyebar dan mana yang cuma beruntung |
| "Algoritma bilang..." | `platform-facts.md` memberi label setiap klaim: **[TikTok]** resmi, **[vendor]** studi tool, **[creator]** laporan kreator, **[myth]** mitos |
| Analitik dibaca sepintas | `analytics.py` membaca export TikTok Studio (kolom bahasa Indonesia pun bisa) dan `retention.py` menunjukkan **detik** penonton pergi beserta **kalimat** yang sedang diucapkan |
| Konten jualan = konten biasa | `tt-shop` memaksa produk muncul di 3 detik, mengecek klaim terlarang, dan menilai video dengan **GPM** (GMV per 1.000 views), bukan views |
| Bot posting tanpa kontrol | `tt-publish` memakai **API resmi**, default **draft**, dan tidak jalan tanpa `--confirm` setelah kamu setuju |

Strukturnya terinspirasi dari [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) (MIT),
lalu dibangun ulang untuk logika TikTok.

---

## 🗺️ Arsitektur

```mermaid
flowchart LR
    R[tiktok-agent-skill<br/>router + aturan bersama] --> T1
    subgraph Riset
      T1[tt-trend] --> T2[tt-teardown]
    end
    subgraph Produksi
      P[tt-plan] --> S[tt-script]
      S --> SH[tt-shop]
      S --> C[tt-carousel]
      SH --> L[tt-live]
      S --> E[tt-edit]
      CL[tt-clips] --> E
    end
    subgraph Rilis
      SEO[tt-seo] --> PF[tt-preflight] --> PB[tt-publish]
    end
    subgraph Evaluasi
      A[tt-analytics] --> AU[tt-audit]
      CM[tt-comment]
    end
    T2 --> P
    E --> SEO
    PB --> A
    A --> P
    CM --> S
```

Satu **router** (`tiktok-agent-skill`) memilih spesialis yang tepat dan menegakkan 7 aturan bersama:
file profil suara, bahasa, larangan mengarang angka, wajib menjalankan tool, hanya data publik, kepatuhan,
dan "gerbang" sebelum posting.

---

## 📦 Install

### Claude Code (plugin, 16 skill terpisah)

**Cara 1: marketplace plugin**
```bash
/plugin marketplace add ramaridho2985/tiktok-agent-skill
/plugin install tiktok-agent@tiktok-agent-skill
```

**Cara 2: installer**
```bash
git clone https://github.com/ramaridho2985/tiktok-agent-skill.git
cd tiktok-agent-skill
./install.sh            # macOS / Linux / WSL
install.bat             # Windows (klik dua kali)
```
Installer menyalin semua skill ke `~/.claude/skills/` dan membuat template profil di `~/.claude/tiktok/`
(file yang sudah ada tidak ditimpa).

**Cara 3: per proyek** — salin folder di `skills/` ke `.claude/skills/` di repo proyekmu.

### Claude Desktop / claude.ai (satu skill, 15 mode)

Unduh `tiktok-agent-skill.skill` dari [Releases](../../releases) atau artifact CI terbaru, lalu unggah
di **Settings → Capabilities → Skills**. Atau buat sendiri:
```bash
python build/build_desktop.py        # → dist/tiktok-agent-skill.skill
```

### Tool opsional
```bash
pip install -U "yt-dlp[default,curl-cffi]"    # fetch.py: data publik TikTok (curl-cffi membantu lolos blokir)
# ffmpeg: https://ffmpeg.org                   # teardown.py + memotong klip
pip install openai-whisper                      # transkripsi video tanpa caption
pip install openpyxl                            # analytics.py membaca .xlsx
```
Semua tool lain hanya butuh Python 3.10+.

### Langkah wajib setelah install: profil suara
Isi `~/.claude/tiktok/voice.md` (cara kamu bicara, kata yang tidak pernah kamu pakai, klaim yang tidak akan
kamu buat) dan `~/.claude/tiktok/niche.md` (penonton, tujuan, pilar, kompetitor). Atau kirim 3 video
terbaikmu dan minta: *"tulis voice.md aku dari video-video ini"*.

---

## 🧩 16 skill

| skill | panggil saat | output | tool |
|---|---|---|---|
| **`tiktok-agent-skill`** | apa pun soal TikTok | memilih mode, aturan bersama | — |
| **`tt-script`** | "bikinin hook/naskah" | 2 hook terbaik (ucap/teks/frame) + skor, naskah per beat, durasi | `hookscore.py` |
| **`tt-seo`** | "caption + hashtag", "biar masuk pencarian" | 1 frasa target, caption, 3-6 hashtag, teks layar, teks cover | `caption.py` |
| **`tt-trend`** | "lagi trend apa", kompetitor | 5 outlier + kualitas, 3 ide yang bisa difilmkan minggu ini | `swipe.py` |
| **`tt-teardown`** | link video + "kenapa viral" | tabel 8 lapis, 3 yang dicuri, brief remake | `fetch.py`, `teardown.py` |
| **`tt-analytics`** | export Studio, "views turun" | tuas terbesar, cliff retensi, 3 perubahan | `analytics.py`, `retention.py` |
| **`tt-edit`** | "potong video", teks ketutup | daftar potong + EDL, rencana teks & b-roll, cek safe zone | `deadair.py`, `safezone.py` |
| **`tt-clips`** | "potong podcast jadi TikTok" | kandidat klip + hook baru + perintah ffmpeg | `clips.py` |
| **`tt-shop`** | affiliate, keranjang kuning | 3 hook + badan video, shot list, cek klaim, GPM | `shopcalc.py` |
| **`tt-live`** | "rundown live jualan" | rundown per menit, loop pitch 3 menit, skrip moderator | `shopcalc.py live` |
| **`tt-carousel`** | photo mode, faceless | tabel slide, caption, saran sound | — |
| **`tt-comment`** | "balas komen", haters | triase, balasan sesuai gaya, ide reply-with-video | `fetch.py comments` |
| **`tt-plan`** | "ide konten seminggu" | positioning, pilar, series, kalender, rencana tes | — |
| **`tt-audit`** | "akun gak naik", "shadowban?" | tabel merah/kuning/hijau → **SATU** perbaikan | semua |
| **`tt-preflight`** | "cek sebelum upload" | **GO / FIX** dari 12 pemeriksaan | semua linter |
| **`tt-publish`** | "upload lewat API" | dry run → persetujuan → draft/direct post | `publish.py` |

Di Claude Code, setiap skill bisa dipanggil langsung (`/tt-script`) atau terpanggil otomatis dari deskripsinya.
Di Claude Desktop, satu skill membaca mode yang relevan dari `references/modes/`.

---

## 🔧 12 tool yang benar-benar jalan

| tool | fungsi singkat | butuh |
|---|---|---|
| `hookscore.py` | skor hook + klasifikasi 28 formula EN/ID | — |
| `caption.py` | linter caption/hashtag/teks/ucapan sebagai satu paket SEO | — |
| `fetch.py` | data publik video/profil/hashtag/komentar → skema normal | yt-dlp |
| `teardown.py` | frame hook, contact sheet, cut, loudness, 9:16 | ffmpeg |
| `swipe.py` | outlier vs median kreator + persentil share/save | — |
| `analytics.py` | export TikTok Studio EN/ID → diagnosa per video | (openpyxl untuk xlsx) |
| `retention.py` | kurva retensi → hook hold, cliff, slide, ekor | — |
| `deadair.py` | transkrip → daftar potong + EDL | — |
| `safezone.py` | kotak teks/harga/wajah vs UI TikTok + overlay SVG | — |
| `clips.py` | konten panjang → kandidat klip berperingkat | — |
| `shopcalc.py` | GPM, CVR, AOV, komisi bersih retur, target, LIVE | — |
| `publish.py` | Content Posting API resmi (draft/direct/status) | token OAuth milikmu |

Dokumentasi lengkap setiap flag: **[docs/TOOLS.md](docs/TOOLS.md)**.

---

## 🧪 Contoh nyata

Output asli dari tool, bukan ilustrasi.

<p align="center"><img src="assets/demo-hookscore.svg" alt="Output hookscore.py: hook tajam vs pembuka salam" width="820"></p>

### Skor hook: salam pembuka vs hook yang tajam
```text
$ python3 skills/tt-script/hookscore.py tests/fixtures/hooks.txt --keyword "skincare kulit berminyak"

  Kamu buang Rp 300 ribu sebulan buat skincare yang gak kerja di kulit berminyak
    SPECIFICITY   62  ############
    ADDRESS       76  ###############
    STAKES        62  ############
    BREVITY      100  ####################
    VERDICT       55  WORKABLE
    formula      The Cost  (2 patterns)

  Hai guys, jadi hari ini aku mau bahas skincare yang bagus banget
    SPECIFICITY    9  #
    BREVITY       55  ###########
    VERDICT       23  WEAK
    formula      Unclassified  (no formula matched - usually a summary, not a hook)
    warning      opens with a greeting/intro - cut it, TikTok decides in ~1.5s
```

### Retensi: detik penonton pergi, dan apa yang sedang diucapkan
```text
$ python3 skills/tt-analytics/retention.py --points "0:100,1:64,3:49,6:44,8:33,20:24,34:25" --srt take.srt

  HOOK HOLD
    at 1s  64.0%   leak: the first frame/line is losing the swipe decision
    opening line: "Hai guys balik lagi di channel aku"
  CLIFFS
      6.0s -> 8.0s   -11.0%  (5.5%/s)
            said: "jadi hari ini aku mau review serum ini / sebelum itu jangan lupa follow dulu ya"
  END    25.0% at 34s   tail rises: people rewatch - the loop works
  FIX FIRST: HOOK (1s)
```

### Daftar potong dari transkrip
```text
$ python3 skills/tt-edit/deadair.py take.srt --target 25 --edl cuts.edl

  RUNTIME  0:30.00 -> 0:20.00  (-10.0s, 33%)
    #        IN       OUT  TYPE         WHY
    1   0:00.00   0:05.00  LEAD-IN+INTRO silence before first word; greeting/self-intro before content
    2   0:05.08   0:08.00  GAP+RETAKE   1.20s silence; restart -> keep the next take
    3   0:10.00   0:12.00  CTA-EARLY    'jangan lupa follow dulu ya' - move the ask after the payoff
```

### Linter caption
```text
$ python3 skills/tt-seo/caption.py --keyword "resep ayam geprek" \
    --caption "Ayam geprek 15 menit tanpa ribet 🔥 like kalau kamu suka! #fyp #viral #resep #ayamgeprek" \
    --text "AYAM GEPREK 15 MENIT" --spoken "Resep ayam geprek yang cuma 15 menit"

  WARN  FRONT     put 'resep ayam geprek' in the first line, written the way people type it in search
  FAIL  CHANNELS  keyword in 1/3 channels - missing from: caption, on-screen
  WARN  HASHTAGS  #fyp #viral: no documented effect; they only take space
  FAIL  BAIT      engagement bait ('like kalau') is listed by TikTok as ineligible-for-FYP behavior - cut it
  package score 50/100  (2 fail, 3 warn)
```

### Matematika TikTok Shop
```text
$ python3 skills/tt-shop/shopcalc.py video --views 48000 --orders 132 --gmv 9850000 --commission 12 --returns 8
  GPM Rp 205.208 per 1k views | CVR 0.275% | AOV Rp 74.621 | commission Rp 1.087.440
```

Lebih banyak skenario lengkap (dari nol, audit, kompetitor, affiliate, LIVE, podcast): **[docs/WORKFLOWS.md](docs/WORKFLOWS.md)**.

---

## 📁 Struktur repo

```text
tiktok-agent-skill/
├── .claude-plugin/           # manifest plugin + marketplace Claude Code
├── skills/
│   ├── tiktok-agent-skill/   # router + references/platform-facts.md
│   ├── tt-script/            # SKILL.md, hookscore.py, hooks.json (28 formula)
│   ├── tt-seo/               # caption.py
│   ├── tt-trend/             # swipe.py
│   ├── tt-teardown/          # fetch.py, teardown.py
│   ├── tt-analytics/         # analytics.py, retention.py
│   ├── tt-edit/              # deadair.py, safezone.py
│   ├── tt-clips/             # clips.py
│   ├── tt-shop/              # shopcalc.py
│   ├── tt-publish/           # publish.py
│   └── tt-live, tt-carousel, tt-comment, tt-plan, tt-audit, tt-preflight/
├── templates/                # voice.md, niche.md
├── build/build_desktop.py    # menyusun bundle Claude Desktop satu skill
├── tests/                    # 15 tes unittest + fixture
├── docs/                     # TOOLS.md, WORKFLOWS.md
├── install.sh / install.ps1 / install.bat
└── .github/workflows/ci.yml  # tes di Linux, Windows, macOS
```

---

## 📚 Fakta platform yang dipakai

Ringkasan dari `skills/tiktok-agent-skill/references/platform-facts.md` (dicek Desember 2026):

- **Ranking [TikTok]**: interaksi pengguna, informasi video (caption, sound, hashtag), dan pengaturan perangkat. Jumlah follower bukan faktor langsung. Bobot numerik tidak pernah dipublikasikan.
- **Search [TikTok + konsensus vendor]**: caption, hashtag, sound, teks di layar, dan ucapan ikut dibaca. Frasa target harus ada di keempatnya.
- **Creator Rewards [TikTok]**: 18+, 10 ribu follower, 100 ribu views 30 hari, video asli minimal 1 menit, wilayah tertentu.
- **Label AI [TikTok]**: konten AI realistis yang menampilkan orang/adegan wajib diberi label.
- **Content Posting API [TikTok]**: sebelum lolos audit, Direct Post dipaksa privat; ada batas harian per kreator.
- **Mitos**: "follower menentukan reach", "jam pertama menentukan segalanya", "hashtag sudah mati", "satu jam posting terbaik", "shadowban misterius".

---

## ⚠️ Batasan yang jujur

- **Tidak posting tanpa kamu.** `tt-publish` hanya upload setelah kamu melihat dan menyetujui pengaturan persisnya; default sebagai draft di inbox TikTok.
- **Skor hook adalah heuristik kata-kata**, bukan prediksi views. Frame pertama, wajah, gerakan, dan suara tidak terbaca oleh skrip, jadi skill menyuruh Claude melihat frame-nya sendiri.
- **Hanya data publik.** Tidak login, tidak memakai cookie/password, tidak ada bot like/follow/komentar.
- **TikTok sering memblokir listing yt-dlp.** Fallback sudah disediakan: tempel URL satu per satu, atau `fetch.py normalize` dari export tool lain.
- **Tidak mengarang angka.** Kalau datanya tidak ada, skill akan bertanya atau menulis tanpa angka.
- Fakta platform berubah. Cek ulang sebelum mengambil keputusan besar.

---

## 🤝 Kontribusi & lisensi

PR sangat diterima: formula hook baru, alias kolom export Studio untuk bahasa lain, fakta platform yang diperbarui.
Baca [CONTRIBUTING.md](CONTRIBUTING.md). Jalankan tes:

```bash
python -m unittest discover -s tests -v
```

Lisensi **MIT**. Pakai, ubah, dan sebarkan.

<details>
<summary><b>English summary</b></summary>

16 Claude skills for running a TikTok account end to end: a router plus 15 specialists (scored hooks on three
channels, search packaging, outlier research by creator-median multiple with share/save quality, frame-level
teardowns, TikTok Studio analytics and retention-cliff reading, edit decision lists and UI safe zones, clipping
long content, TikTok Shop scripts with GPM math, LIVE selling run sheets, Photo Mode carousels, comment triage,
weekly plans, account audits, a pre-post GO/FIX check, and official Content Posting API uploads that default to
drafts and never run without explicit approval). 12 stdlib-only Python tools, bilingual English/Indonesian,
labeled platform facts (official vs vendor vs creator vs myth). Works as a Claude Code plugin or a single
Claude Desktop skill. MIT.
</details>

---

<div align="center">

**Kalau repo ini membantu, beri ⭐ supaya lebih banyak kreator menemukannya.**

<a href="https://github.com/ramaridho2985/tiktok-agent-skill/issues/new/choose">Laporkan bug</a> ·
<a href="https://github.com/ramaridho2985/tiktok-agent-skill/issues/new/choose">Usulkan fitur</a> ·
<a href="CHANGELOG.md">Changelog</a> ·
<a href="#top">Kembali ke atas ↑</a>

<sub>Dibuat oleh <a href="https://github.com/ramaridho2985">@ramaridho2985</a> · MIT License</sub>

</div>
