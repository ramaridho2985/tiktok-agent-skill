# Kontribusi

Terima kasih! Aturan singkat:

1. **Tool tetap stdlib-only.** Dependensi eksternal hanya untuk hal yang memang butuh (yt-dlp, ffmpeg) dan harus gagal dengan pesan instalasi yang jelas.
2. **Jangan mengarang angka.** Setiap klaim platform di `skills/tiktok-agent-skill/references/platform-facts.md` wajib berlabel `[TikTok]`, `[vendor]`, `[creator]`, atau `[myth]`, dan sebutkan sumber/bulan.
3. **Hanya data publik.** Tidak ada fitur login, cookie, atau otomatisasi like/follow/komentar.
4. **Hook formula baru** masuk `skills/tt-script/hooks.json` dengan `shape`, `example`, `example_id`, `fails_when`, dan `match` (regex EN + ID). Tes `test_formulas_valid_regex` harus lolos.
5. **Skill baru** butuh frontmatter `name` = nama folder dan `description` yang menyebut kapan dipakai (termasuk frasa bahasa Indonesia).
6. Jalankan `python -m unittest discover -s tests -v` dan `python build/build_desktop.py` sebelum PR.
