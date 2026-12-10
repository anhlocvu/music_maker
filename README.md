# music_maker

Plugin Antigravity chuyên sáng tác **nhạc hòa tấu không lời (instrumental)** và **nhạc beat** sử dụng SoundFont (`.sf2`) và Python toolkit.

## Cấu trúc Plugin (`music_maker_plugin/` — v1.12.0)

```text
music_maker_plugin/
├── plugin.json                        # Manifest Antigravity plugin (v1.12.0)
├── THIRD_PARTY.md                     # Ghi nhận giấy phép & bản quyền bên thứ ba
├── assets/logo.svg                    # Logo plugin
├── rules/
│   └── AGENTS.md                      # Quy tắc kích hoạt đồng bộ, học MIDI, pedal, xuất multi_track
├── skills/
│   ├── soundfont-music/               # Skill chính (SoundFont 2.04 engine, MPE export, engine.harmony NRT/Negative/Coltrane/BarryHarris/US, engine.voicing Drop/Quartal/SoWhat, review register_clumps, multi_track)
│   ├── melody-harmonization/          # Dựng hòa âm từ giai điệu có sẵn & thiết kế vòng hợp âm (Melodic Skeletons, Beat Strength, ~2s Harmonic Rhythm, Harmonic-Bass Divorce, Fragile/Emergent Tonics, AccoMontage2 3-level scoring, hệ thống Ted Greene & OMT2 Jazz/Pop voice leading)
│   ├── guitar-bass-expression/        # Biểu cảm guitar/bass (12 BendTypes, nfx/bfx, fretboard playability, tunings/capo, per-string MIDI/MPE)
│   ├── producer-mindset-workflow/     # Executive producer, Making Music, PWYM, Song Planner protocol, 12-word seed, moods
│   ├── genre-style-encyclopedia/      # Blueprint 23+ thể loại, 7-Axis Style Maps & 10 craft playbooks
│   ├── edm-drop-and-section-craft/    # Kỹ thuật dựng Intro, đoạn Instrumental không lời (xoay texture mỗi 4-8 bar), Dance Chorus, Build-up EDM (Solberg/Smith, snare roll, riser, VA filter sweep, pre-drop silence), Drop đa dòng (House, Future Bass, Dubstep, Trap) & SuperSaw/Sub-bass/Sidechain DSP
│   ├── music-theory-harmony/          # Hòa âm cơ bản đến cực kỳ nâng cao: Neo-Riemannian PLR/SLIDE/Hexatonic, Negative Harmony (CRT Z3xZ4), Lendvai Axis, Film CMCR, LCC, Upper Structures, Gospel polychords, Barry Harris 6th-Dim, Coltrane cycles & climax craft
│   ├── counterpoint-fugue-and-post-tonal/ # Đối âm Species 1-5 & đối âm khả đảo (8ve/10th/12th), Canon, Fugue, PC-Set (29/224), Total Voice Leading (IFUNC), 12-Tone Serialism, Spectral melody & nhịp Schillinger r(a:b)
│   ├── instrumental-soloing-improvisation/ # Solo nâng cao & ứng tác (guide tones, Harmonic Bricks, enclosures, 4-note cells, bebop, nhịp điệu Parker & Golden Mean 0.618)
│   ├── groove-rhythm-drums/           # Trống nâng cao (4-limb MIDI realism, Doubling Up, Afro-Cuban, SF2 Bank 128 velRange/choke, 10-kit GM/GS map, 729 mẫu trống & Groove MIDI stats)
│   ├── bass-arranging-and-line-craft/ # Đi Bass nâng cao: walking Cycle Patterns, linear chromatic & enclosures, Cuban tumbao & clave, Brazilian samba surdo weight, Jamerson Motown, funk A-B-A-C Q&A & tách dải sub-100 Hz với kick
│   ├── orchestration-arrangement/     # Phối khí cổ điển (Piston 7 Textures, Rimsky-Korsakov, Berlioz/Strauss/Forsyth/Widor), ACTOR perceptual timbre grouping, Davies studio scoring, Big Band (4-Way Close, 5 approach, Drop-2/2+4, Cascades, Spread Pads) & 5 lớp chức năng
│   ├── strings-arranging-and-articulation/ # Phối dàn dây nâng cao: giữ ngân nối hợp âm liền mạch không ngắt cuối khuôn (common-tone ties, staggered bowing, gate>=1.0), voicing & khoảng cách chuẩn, kỹ thuật kéo vĩ, harmonics & chuỗi chạy xoạt string nhiều quãng tám
│   ├── chinese-guofeng-and-traditional-orchestration/ # Nhạc cổ trang / Quốc phong (Guofeng) & dàn nhạc dân tộc Trung Hoa (Wusheng, Pianyin, Qingyue/Yayue/Yanyue, biến điệu Xuangong, nhạc cụ Erhu/Guzheng/Pipa/Guqin/Dizi/Xiao/Sheng/Suona/Luogu, heterophony Jiahua & khoảng trống Xu-Shi)
│   ├── piano-comping-and-voicing/     # Phối & comping Piano nâng cao: Rootless Cat A/B & 5-note spreads, lazy 3-7, Fourths/"So What", Clusters & USTs, Wynton Kelly & Red Garland syncopation, C3-C6 anti-collision, Pop/Rock (Gundlach/Drotos/Stevens) & Afro-Cuban montuno/clave 2 tay
│   ├── pop-ballad-arranging/          # Phối khí Pop Ballad nâng cao (đường cong 0.618, tách lớp T1/T2/T3, bass đi bậc thang/approach, piano C3-C6 & CC64 pedal, tách nhịp Piano-Guitar, studio strings 5-3-2-2/half-open/CC11/descant, trống 4-limb & tutti/kicks/setups)
│   └── mixing-timbre-mastering/       # Timbre oppositions, Sound-Box 3D, spectral slope baselines & NumPy/GTR-CTRL QA
├── agents/                            # 6 specialist agents: executive-producer, composer-theorist, orchestral-bigband-arranger, groove-arranger, soundfont-mix-engineer, audio-listening-critic
├── midi_map.md                        # Mục lục tổng (Master Project Index: tên track, readme, số khuôn) để AI đọc hết trước khi phối
├── midi_maps/                         # Tổng phổ Bar-by-Bar từng project (gom tất cả track đánh trong cùng khuôn + Jump Table cho read_file)
└── midi/                              # Kho MIDI tham khảo & project multi-track MIDI của tác giả
```

## Tính năng chính

1. **Điều phối đồng bộ**: `soundfont-music` là skill chính; khi kích hoạt plugin sẽ tự động nạp cùng tất cả 17 skill và 6 agent chuyên môn trong plugin.
2. **Song hành Ưu tiên Hàng đầu (`Docs ‖ midi_map.md + midi_maps/`)**: Script `tools/generate_midi_map.py` quét kho `music_maker_plugin/midi/` và xuất ra cấu trúc 2 tầng: `music_maker_plugin/midi_map.md` (Mục lục gọn gồm số khuôn, danh sách track và toàn bộ `readme.md`) và `music_maker_plugin/midi_maps/*.md` (tổng phổ **Bar-by-Bar** gom chung mọi nhạc cụ đánh trong từng khuôn kèm velocity, Pedal CC64, Pitch Bend và `Bar-to-Line Jump Table` an toàn cho `read_file`). AI bắt buộc đọc trọn vẹn mục lục và tra xuyên suốt các đoạn khuôn **song song** với tài liệu chuyên gia (chống đọc lướt vài dòng), kế thừa 100% phong cách một cách âm thầm.
3. **Giao tiếp Thuần Âm nhạc & Chủ động Chuyển đoạn / Báo trống**: AI giao tiếp hoàn toàn bằng ngôn ngữ nhà sản xuất âm nhạc (không nhắc đến mã nguồn/Python với người dùng cuối), đồng thời chủ động sáng tạo chuyển đoạn, báo trống (fills/pickups) và độ gối mượt mà nối kết cấu trúc bài nhạc.
4. **Toolkit Hòa âm & Phối khí Nâng cao (`v1.5.0+`)**: Tích hợp sẵn đa hợp âm (`D|C7`), biến đổi `plr_transform`, `negative_harmony_pcs`, `coltrane_cycle`, `barry_harris_scale`, `upper_structure_triad`, các thế xếp `drop2`/`drop3`/`drop24`/`quartal_stack`/`so_what_voicing`, và chẩn đoán `register_clumps` trong `review_song.py`.
5. **Pedal (Sustain CC 64) & Rải nhạc cụ**: Hỗ trợ `track.pedal()`, `track.pedal_steps()`, `track.strum()` và `track.arpeggio()` cho âm thanh piano/guitar/harp giàu độ vang và tự nhiên.
6. **Xuất Multi-track Audio (`multi_track/`) & Thẩm định Tai nghe Thực chiến**: `render.py` tự động xuất bản mix tổng, file `.mid` và thư mục `out/<song>/multi_track/` chứa từng track `.wav` căn chuẩn beat 0 — giữ nguyên hiệu ứng nhạc cụ (reverb, vibrato, release, bends) và đưa pan về giữa (`pan=0`) để tiện mix trong DAW; sau đó `audio-listening-critic` kết hợp `analyze_audio.py` với `slice_audio.py` nghe kiểm định trực tiếp nhiều cấp thời lượng (Macro, Meso 15–30s, Micro 3–10s) và stem trước khi bàn giao.

## Cài đặt / Sử dụng

- **Cài đặt toàn cục cho mọi dự án (khuyến nghị)**: Chạy file [install.bat](install.bat) (sử dụng Antigravity CLI `agy plugin install` để cài plugin toàn cục và cài đặt các thư viện Python trong [requirements.txt](requirements.txt)).
- **Cập nhật Bản đồ MIDI sau khi thêm project vào `midi/`**: Chạy `tools/generate_midi_map.bat` (hoặc `python tools/generate_midi_map.py`) để tái tạo `music_maker_plugin/midi_map.md` và `music_maker_plugin/midi_maps/`.
- **Dùng riêng theo workspace**: Workspace này đã khai báo plugin qua [.agents/plugins.json](.agents/plugins.json).
- **Thư viện Python cần thiết** (`requirements.txt`): `numpy`, `scipy`, `mido` (`pip install -r requirements.txt`).
