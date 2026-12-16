"""Compose an original Balada Romantica x Bolero Romantico track and export MIDI + MP3 + Blueprint."""

import argparse
import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal

sys.stdout.reconfigure(encoding="utf-8")

NOTE_TO_PC = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
    "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}
PC_TO_NOTE = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

# Chord interval templates (semitones from chord root)
CHORD_TYPES = {
    "maj9": [0, 4, 7, 11, 14],
    "maj7": [0, 4, 7, 11],
    "m7": [0, 3, 7, 10],
    "m9": [0, 3, 7, 10, 14],
    "7": [0, 4, 7, 10],
    "9": [0, 4, 7, 10, 14],
    "7b9": [0, 4, 7, 10, 13],
    "7b9_13": [0, 4, 9, 10, 13],
    "9sus4": [0, 5, 7, 10, 14],
    "dim7": [0, 3, 6, 9],
    "m7b5": [0, 3, 6, 10],
}


def midi_to_hz(midi_note: int) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))


def pc_name(pc: int) -> str:
    return PC_TO_NOTE[pc % 12]


def build_chord(root_pc: int, ctype: str, bass_pc: int | None = None, label_suffix: str = "") -> dict:
    """Create a chord spec dictionary with MIDI pitch classes."""
    intervals = CHORD_TYPES[ctype]
    name = f"{pc_name(root_pc)}{label_suffix or ctype}"
    if bass_pc is not None and (bass_pc % 12) != (root_pc % 12):
        name += f"/{pc_name(bass_pc)}"
    return {
        "root_pc": root_pc % 12,
        "bass_pc": (bass_pc if bass_pc is not None else root_pc) % 12,
        "intervals": intervals,
        "ctype": ctype,
        "name": name,
    }


def generate_progression(root_pc: int, mode: str, rng: random.Random) -> list[dict]:
    """Generate a 52-bar Balada-Bolero arrangement structure in Major or Minor."""
    r = root_pc % 12
    sections = []

    if mode.lower() == "major":
        # Intro (4 bars): Imaj9 -> #Idim7 -> ii9 -> V9sus4 / V7b9_13
        sections.append(("Intro", 4, [
            [(0.0, 4.0, build_chord(r, "maj9"))],
            [(0.0, 4.0, build_chord(r + 1, "dim7"))],
            [(0.0, 4.0, build_chord(r + 2, "m9"))],
            [(0.0, 2.0, build_chord(r + 7, "9sus4")), (2.0, 2.0, build_chord(r + 7, "7b9_13", label_suffix="7(b9,13)"))],
        ]))
        # Verse 1 (8 bars): Bolero-Filin with Aeolian modal interchange (ivm7 - bVII9 -> iii7)
        v1_var = rng.choice([True, False])
        sections.append(("Verse 1", 8, [
            [(0.0, 4.0, build_chord(r, "maj9"))],
            [(0.0, 4.0, build_chord(r + 9, "m7"))],
            [(0.0, 4.0, build_chord(r + 2, "m7"))],
            [(0.0, 4.0, build_chord(r + 7, "9" if v1_var else "7"))],
            [(0.0, 4.0, build_chord(r, "maj7"))],
            [(0.0, 2.0, build_chord(r + 5, "m7")), (2.0, 2.0, build_chord(r + 10, "9"))],
            [(0.0, 4.0, build_chord(r + 4, "m7"))],
            [(0.0, 4.0, build_chord(r + 11, "7b9", label_suffix="7(b9)"))],
        ]))
        # Verse 2 (8 bars): Descending bass line cliche (I -> Imaj7/7 -> vi7 -> I/5)
        sections.append(("Verse 2", 8, [
            [(0.0, 4.0, build_chord(r, "maj7"))],
            [(0.0, 4.0, build_chord(r, "maj7", bass_pc=r + 11))],
            [(0.0, 4.0, build_chord(r + 9, "m7"))],
            [(0.0, 4.0, build_chord(r, "maj7", bass_pc=r + 7))],
            [(0.0, 4.0, build_chord(r + 5, "maj7"))],
            [(0.0, 2.0, build_chord(r + 4, "m7")), (2.0, 2.0, build_chord(r + 9, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r + 2, "m9"))],
            [(0.0, 2.0, build_chord(r + 7, "9sus4")), (2.0, 2.0, build_chord(r + 7, "7"))],
        ]))
        # Pre-Chorus (4 bars)
        sections.append(("Pre-Chorus", 4, [
            [(0.0, 4.0, build_chord(r + 5, "maj7"))],
            [(0.0, 4.0, build_chord(r + 4, "m7"))],
            [(0.0, 4.0, build_chord(r + 2, "m7"))],
            [(0.0, 4.0, build_chord(r + 7, "9sus4"))],
        ]))
        # Chorus (8 bars): Nostalgic I - iii - vi - ii/V with secondary ii-V/IV
        chorus_bars = [
            [(0.0, 4.0, build_chord(r, "maj9"))],
            [(0.0, 4.0, build_chord(r + 4, "m7"))],
            [(0.0, 4.0, build_chord(r + 9, "m7"))],
            [(0.0, 2.0, build_chord(r + 7, "m7")), (2.0, 2.0, build_chord(r, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r + 5, "maj7"))],
            [(0.0, 4.0, build_chord(r + 2, "m7"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9_13", label_suffix="7(b9,13)"))],
            [(0.0, 4.0, build_chord(r, "maj9"))],
        ]
        sections.append(("Chorus", 8, chorus_bars))
        # Requinto Interlude (8 bars)
        sections.append(("Requinto Interlude", 8, [
            [(0.0, 4.0, build_chord(r, "maj9"))],
            [(0.0, 4.0, build_chord(r + 1, "dim7"))],
            [(0.0, 4.0, build_chord(r + 2, "m9"))],
            [(0.0, 2.0, build_chord(r + 5, "m7")), (2.0, 2.0, build_chord(r + 10, "9"))],
            [(0.0, 4.0, build_chord(r + 4, "m7"))],
            [(0.0, 4.0, build_chord(r + 9, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r + 2, "m9"))],
            [(0.0, 2.0, build_chord(r + 7, "9sus4")), (2.0, 2.0, build_chord(r + 7, "7b9_13", label_suffix="7(b9,13)"))],
        ]))
        sections.append(("Final Chorus", 8, chorus_bars))
        # Outro (4 bars)
        sections.append(("Outro", 4, [
            [(0.0, 2.0, build_chord(r + 5, "m7")), (2.0, 2.0, build_chord(r + 10, "9"))],
            [(0.0, 2.0, build_chord(r + 4, "m7")), (2.0, 2.0, build_chord(r + 9, "7b9", label_suffix="7(b9)"))],
            [(0.0, 2.0, build_chord(r + 2, "m9")), (2.0, 2.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r, "maj9"))],
        ]))
    else:
        # Minor Bolero-Balada (i - iv - V7 - i + bVImaj7 - bVII9)
        sections.append(("Intro", 4, [
            [(0.0, 4.0, build_chord(r, "m9"))],
            [(0.0, 4.0, build_chord(r + 5, "m7"))],
            [(0.0, 4.0, build_chord(r + 2, "m7b5"))],
            [(0.0, 2.0, build_chord(r + 7, "9sus4")), (2.0, 2.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
        ]))
        sections.append(("Verse 1", 8, [
            [(0.0, 4.0, build_chord(r, "m9"))],
            [(0.0, 4.0, build_chord(r + 5, "m7"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r, "m7"))],
            [(0.0, 4.0, build_chord(r + 8, "maj7"))],
            [(0.0, 4.0, build_chord(r + 10, "9"))],
            [(0.0, 4.0, build_chord(r + 2, "m7b5"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
        ]))
        sections.append(("Verse 2", 8, [
            [(0.0, 4.0, build_chord(r, "m7"))],
            [(0.0, 4.0, build_chord(r, "m7", bass_pc=r + 10))],
            [(0.0, 4.0, build_chord(r + 8, "maj7"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r + 5, "m9"))],
            [(0.0, 4.0, build_chord(r + 2, "m7b5"))],
            [(0.0, 4.0, build_chord(r + 7, "9sus4"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
        ]))
        sections.append(("Pre-Chorus", 4, [
            [(0.0, 4.0, build_chord(r + 5, "m7"))],
            [(0.0, 4.0, build_chord(r + 10, "9"))],
            [(0.0, 4.0, build_chord(r + 3, "maj7"))],
            [(0.0, 4.0, build_chord(r + 7, "9sus4"))],
        ]))
        chorus_minor = [
            [(0.0, 4.0, build_chord(r, "m9"))],
            [(0.0, 4.0, build_chord(r + 5, "m7"))],
            [(0.0, 4.0, build_chord(r + 10, "9"))],
            [(0.0, 4.0, build_chord(r + 3, "maj7"))],
            [(0.0, 4.0, build_chord(r + 8, "maj7"))],
            [(0.0, 4.0, build_chord(r + 2, "m7b5"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r, "m9"))],
        ]
        sections.append(("Chorus", 8, chorus_minor))
        sections.append(("Requinto Interlude", 8, [
            [(0.0, 4.0, build_chord(r, "m9"))],
            [(0.0, 4.0, build_chord(r + 5, "m7"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r, "m7"))],
            [(0.0, 4.0, build_chord(r + 8, "maj7"))],
            [(0.0, 4.0, build_chord(r + 2, "m7b5"))],
            [(0.0, 2.0, build_chord(r + 7, "9sus4")), (2.0, 2.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r, "m9"))],
        ]))
        sections.append(("Final Chorus", 8, chorus_minor))
        sections.append(("Outro", 4, [
            [(0.0, 4.0, build_chord(r + 5, "m7"))],
            [(0.0, 4.0, build_chord(r + 2, "m7b5"))],
            [(0.0, 4.0, build_chord(r + 7, "7b9", label_suffix="7(b9)"))],
            [(0.0, 4.0, build_chord(r, "m9"))],
        ]))

    return sections


def chord_pitches(chord: dict, low_midi: int = 48) -> list[int]:
    """Return sorted MIDI pitches for a chord starting near low_midi."""
    root = chord["root_pc"]
    base = low_midi + ((root - low_midi) % 12)
    return [base + iv for iv in chord["intervals"]]


def bass_pitch(chord: dict, low_midi: int = 36) -> int:
    """Return bass MIDI note in contrabass range (E1=28..G2=43)."""
    bpc = chord["bass_pc"]
    p = low_midi + ((bpc - low_midi) % 12)
    if p > 47:
        p -= 12
    return p


def compose_tracks(sections: list, root_pc: int, mode: str, intensity: str, rng: random.Random) -> dict:
    """Compose 6 tracks of note events: (start_beat, dur_beat, midi_pitch, velocity)."""
    tracks = {
        "nylon_guitar": [],
        "requinto": [],
        "piano": [],
        "bass": [],
        "strings": [],
        "percussion": [],
    }

    scale = [0, 2, 4, 5, 7, 9, 11] if mode.lower() == "major" else [0, 2, 3, 5, 7, 8, 10]
    scale_pcs = [(root_pc + s) % 12 for s in scale]

    def pick_melody_note(chord_pcs: list[int], prev_note: int, target_low: int = 64, target_high: int = 79) -> int:
        candidates = []
        for m in range(target_low, target_high + 1):
            if (m % 12) in chord_pcs:
                candidates.append(m)
        if not candidates:
            candidates = [prev_note]
        # Prefer small melodic leaps
        candidates.sort(key=lambda m: abs(m - prev_note) + rng.uniform(0, 2.5))
        return candidates[0]

    def add_n(tname: str, st: float, dur: float, pitch: int, vel: int):
        v = max(18, min(120, int(vel + rng.randint(-4, 4))))
        tracks[tname].append((max(0.0, st), max(0.1, dur), int(pitch), v))

    cur_beat = 0.0
    prev_req = 69 + (root_pc % 12)
    vel_boost = 6 if intensity == "dramatic" else 0

    for sec_name, _, bars in sections:
        for b_idx, bar_chords in enumerate(bars):
            is_last_bar = (b_idx == len(bars) - 1)
            for seg_start, seg_dur, ch in bar_chords:
                abs_st = cur_beat + seg_start
                g_notes = chord_pitches(ch, low_midi=48)
                p_notes = chord_pitches(ch, low_midi=60)
                b_root = bass_pitch(ch, low_midi=34)
                b_fifth = b_root + 7 if (b_root + 7) <= 50 else b_root - 5

                # 1. Nylon Guitar (Balada arpeggio in Verses, Bolero arpeggio in Chorus/Interlude)
                if sec_name in ("Verse 1", "Verse 2", "Intro", "Outro"):
                    # Balada arpeggio: p - i - m - a - m - i (eighth notes)
                    pattern = [g_notes[0], g_notes[1], g_notes[2], g_notes[min(3, len(g_notes)-1)], g_notes[2], g_notes[1]]
                    step = 0.5
                    t = 0.0
                    idx = 0
                    while t < seg_dur - 0.05:
                        add_n("nylon_guitar", abs_st + t, 0.85, pattern[idx % len(pattern)], 66 if idx % 6 == 0 else 56)
                        t += step
                        idx += 1
                else:
                    # Bolero Arpeggio: p - i - m - a - p - [ima] - p(5th) - [ima]
                    steps = [
                        (0.0, [g_notes[0]], 72),
                        (0.5, [g_notes[1]], 56),
                        (1.0, [g_notes[2]], 58),
                        (1.5, [g_notes[min(3, len(g_notes)-1)]], 60),
                        (2.0, [g_notes[0]], 68),
                        (2.5, g_notes[1:4], 62),
                        (3.0, [b_fifth + 12], 66),
                        (3.5, g_notes[1:4], 60),
                    ]
                    for off, nlist, v in steps:
                        if off < seg_dur - 0.05:
                            for n in nlist:
                                add_n("nylon_guitar", abs_st + off, 0.45, n, v + vel_boost)

                # 2. Piano (1-5-8 left hand in Verses, contratiempo in Bolero sections, fuller in Chorus)
                if sec_name in ("Intro", "Outro"):
                    for n in p_notes[:4]:
                        add_n("piano", abs_st, seg_dur * 0.92, n, 58)
                    add_n("piano", abs_st, seg_dur * 0.92, b_root + 12, 56)
                elif sec_name in ("Verse 1", "Verse 2"):
                    # 1-5-8 left hand eighth arpeggio + soft right hand pad
                    lh_pat = [b_root + 12, b_fifth + 12, b_root + 24, b_fifth + 12]
                    t = 0.0
                    idx = 0
                    while t < seg_dur - 0.05:
                        add_n("piano", abs_st + t, 0.55, lh_pat[idx % 4], 54)
                        t += 0.5
                        idx += 1
                    for n in p_notes[:3]:
                        add_n("piano", abs_st, seg_dur * 0.85, n, 52)
                else:
                    # Contratiempo off-beat comping on beats 1&, 2&, 3&, 4&
                    add_n("piano", abs_st, 1.8, b_root + 12, 66 + vel_boost)
                    if seg_dur >= 3.0:
                        add_n("piano", abs_st + 2.0, 0.9, b_fifth + 12, 62)
                        add_n("piano", abs_st + 3.0, 0.9, b_fifth + 12, 62)
                    off_t = 0.5
                    while off_t < seg_dur - 0.05:
                        for n in p_notes[:4]:
                            add_n("piano", abs_st + off_t, 0.35, n, 60 + vel_boost)
                        off_t += 1.0

                # 3. Bass (Half notes in Verse 1; Bolero dotted-quarter + dotted-quarter + eighth in Verse 2 & Chorus)
                if sec_name in ("Intro", "Verse 1", "Outro"):
                    add_n("bass", abs_st, min(1.9, seg_dur * 0.9), b_root, 76)
                    if seg_dur >= 3.5:
                        add_n("bass", abs_st + 2.0, 1.8, b_fifth, 70)
                else:
                    if seg_dur >= 3.5:
                        add_n("bass", abs_st, 1.4, b_root, 84 + vel_boost)
                        add_n("bass", abs_st + 1.5, 1.4, b_fifth, 78)
                        add_n("bass", abs_st + 3.0, 0.9, b_root + (12 if rng.random() < 0.4 else 0), 76)
                    else:
                        add_n("bass", abs_st, 1.4, b_root, 82)
                        add_n("bass", abs_st + 1.5, 0.45, b_fifth, 74)

                # 4. Strings Pad (Pre-Chorus, Chorus, Final Chorus, Outro)
                if sec_name in ("Pre-Chorus", "Chorus", "Final Chorus", "Outro"):
                    s_vel = 52 if sec_name == "Pre-Chorus" else (64 + vel_boost if "Chorus" in sec_name else 44)
                    for n in p_notes[:4]:
                        add_n("strings", abs_st, seg_dur * 0.96, n + 12 if n < 66 else n, s_vel)

            # 5. Requinto Lead (Main melody in Intro & Interlude, short fills in bar-end rests)
            ch0 = bar_chords[0][2]
            ch_pcs = [(ch0["root_pc"] + iv) % 12 for iv in ch0["intervals"]]
            if sec_name in ("Intro", "Requinto Interlude"):
                beat_pos = 0.0
                while beat_pos < 3.5:
                    dur_choice = rng.choice([0.5, 1.0, 1.5])
                    if beat_pos + dur_choice > 4.0:
                        dur_choice = 4.0 - beat_pos
                    prev_req = pick_melody_note(ch_pcs if beat_pos < 2.0 else scale_pcs, prev_req)
                    add_n("requinto", cur_beat + beat_pos, dur_choice * 0.92, prev_req, 78 + vel_boost)
                    # Los Panchos parallel 3rd harmony on sustained notes
                    if dur_choice >= 1.0:
                        third_below = prev_req - 4 if ((prev_req - 4) % 12) in scale_pcs else prev_req - 3
                        add_n("requinto", cur_beat + beat_pos, dur_choice * 0.9, third_below, 64)
                    beat_pos += dur_choice
            elif is_last_bar and sec_name in ("Verse 1", "Verse 2", "Chorus"):
                # Short ornamental fill in vocal rest (beats 2.5 - 4.0)
                for step_i, off in enumerate([2.5, 3.0, 3.5]):
                    prev_req = pick_melody_note(scale_pcs, prev_req, target_low=67, target_high=81)
                    add_n("requinto", cur_beat + off, 0.45, prev_req, 72 - step_i * 4)

            # 6. Percussion & Soft Drums (GM Drum Channel 9)
            # GM notes: 60=Hi Bongo, 61=Low Bongo, 70=Maracas, 37=Side Stick, 36=Kick, 42=Closed Hi-Hat
            if sec_name != "Intro":
                # Maracas: steady 8ths
                for i in range(8):
                    add_n("percussion", cur_beat + i * 0.5, 0.15, 70, 48 if i % 2 == 0 else 36)
            if sec_name not in ("Intro", "Verse 1", "Outro"):
                # Bongo Martillo de Bolero (with repique between 1 & 2)
                martillo = [
                    (0.0, 60, 66), (0.5, 61, 56), (0.75, 60, 52),  # repique
                    (1.0, 60, 64), (1.5, 60, 58),
                    (2.0, 60, 66), (2.5, 61, 60),
                    (3.0, 61, 70), (3.5, 60, 58),
                ]
                for off, p_note, v in martillo:
                    add_n("percussion", cur_beat + off, 0.2, p_note, v)
                if is_last_bar and sec_name == "Pre-Chorus":
                    # Redoble obligado on beat 4
                    for r_off in [3.0, 3.25, 3.5, 3.75]:
                        add_n("percussion", cur_beat + r_off, 0.15, 60, 72)
            if sec_name in ("Pre-Chorus", "Chorus", "Final Chorus"):
                # Soft Ballad Drum Kit: Hi-Hat 8ths, Cross-stick on 2 & 4, Kick on 1, 2&, 3&
                for i in range(8):
                    add_n("percussion", cur_beat + i * 0.5, 0.15, 42, 42 if i % 2 == 0 else 32)
                add_n("percussion", cur_beat + 1.0, 0.2, 37, 64 + vel_boost)
                add_n("percussion", cur_beat + 3.0, 0.2, 37, 64 + vel_boost)
                if "Chorus" in sec_name:
                    for k_off in [0.0, 1.5, 2.5]:
                        add_n("percussion", cur_beat + k_off, 0.25, 36, 70 + vel_boost)

            cur_beat += 4.0

    return tracks


# ---------- Pure-Python Standard MIDI Type 1 Writer ----------

def _vlq(val: int) -> bytes:
    buf = [val & 0x7F]
    val >>= 7
    while val:
        buf.append((val & 0x7F) | 0x80)
        val >>= 7
    return bytes(reversed(buf))


def write_midi_type1(tracks: dict, bpm: float, out_path: str):
    tpqn = 480
    mpqn = int(round(60_000_000 / bpm))

    # Track 0: Tempo & Time Signature
    t0 = bytearray()
    t0 += _vlq(0) + b"\xFF\x51\x03" + mpqn.to_bytes(3, "big")
    t0 += _vlq(0) + b"\xFF\x58\x04\x04\x02\x18\x08"
    t0 += _vlq(0) + b"\xFF\x2F\x00"

    track_specs = [
        ("nylon_guitar", "Nylon Guitar", 0, 24),
        ("requinto", "Requinto Lead", 1, 24),
        ("piano", "Grand Piano", 2, 0),
        ("bass", "Upright Bass", 3, 32),
        ("strings", "Lush Strings", 4, 48),
        ("percussion", "Bolero Percussion & Drums", 9, 0),
    ]

    all_chunks = [b"MTrk" + struct.pack(">I", len(t0)) + bytes(t0)]
    for key, label, ch, prog in track_specs:
        raw_events = []
        for st, dur, pitch, vel in tracks[key]:
            on_tick = int(round(st * tpqn))
            off_tick = max(on_tick + 10, int(round((st + dur) * tpqn)))
            raw_events.append((on_tick, 1, bytes([0x90 | ch, pitch & 0x7F, vel & 0x7F])))
            raw_events.append((off_tick, 0, bytes([0x80 | ch, pitch & 0x7F, 0])))
        raw_events.sort(key=lambda x: (x[0], x[1]))

        tdata = bytearray()
        name_bytes = label.encode("ascii", errors="ignore")
        tdata += _vlq(0) + b"\xFF\x03" + _vlq(len(name_bytes)) + name_bytes
        if ch != 9:
            tdata += _vlq(0) + bytes([0xC0 | ch, prog & 0x7F])

        last_tick = 0
        for tick, _, msg in raw_events:
            delta = max(0, tick - last_tick)
            tdata += _vlq(delta) + msg
            last_tick = tick
        tdata += _vlq(0) + b"\xFF\x2F\x00"
        all_chunks.append(b"MTrk" + struct.pack(">I", len(tdata)) + bytes(tdata))

    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(all_chunks), tpqn)
    with open(out_path, "wb") as f:
        f.write(header)
        for chunk in all_chunks:
            f.write(chunk)


# ---------- Fast Vectorized Acoustic-Style DSP Synthesizer ----------

def synth_pluck(freq: float, dur_s: float, sr: int, bright: float = 0.992) -> np.ndarray:
    """Fast Karplus-Strong nylon string synthesis via C-level scipy.signal.lfilter."""
    n_samples = max(64, int(dur_s * sr))
    delay = max(4, int(round(sr / max(30.0, freq))))
    exc = np.zeros(n_samples, dtype=np.float32)
    rng = np.random.default_rng(int(freq * 100))
    burst = rng.uniform(-1.0, 1.0, min(delay, n_samples)).astype(np.float32)
    # Warm nylon pluck lowpass on initial burst
    b_lp, a_lp = signal.butter(1, 0.35)
    exc[:len(burst)] = signal.lfilter(b_lp, a_lp, burst)

    a = np.zeros(delay + 2, dtype=np.float32)
    a[0] = 1.0
    a[delay] = -0.5 * bright
    a[delay + 1] = -0.5 * bright
    out = signal.lfilter([1.0], a, exc)
    fade = min(int(0.04 * sr), n_samples)
    out[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return out


def synth_piano(freq: float, dur_s: float, sr: int) -> np.ndarray:
    n_samples = max(64, int(dur_s * sr))
    t = np.arange(n_samples, dtype=np.float32) / sr
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / 1.4)
    sig = (
        0.55 * np.sin(2 * np.pi * freq * t)
        + 0.25 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t / 0.9)
        + 0.12 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t / 0.5)
        + 0.06 * np.sin(2 * np.pi * 4 * freq * t) * np.exp(-t / 0.3)
    )
    fade = min(int(0.03 * sr), n_samples)
    sig[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return (sig * env).astype(np.float32)


def synth_bass(freq: float, dur_s: float, sr: int) -> np.ndarray:
    n_samples = max(64, int(dur_s * sr))
    t = np.arange(n_samples, dtype=np.float32) / sr
    env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / 0.65)
    sig = 0.72 * np.sin(2 * np.pi * freq * t) + 0.24 * np.sin(2 * np.pi * 2 * freq * t)
    fade = min(int(0.025 * sr), n_samples)
    sig[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return (sig * env).astype(np.float32)


def synth_strings(freq: float, dur_s: float, sr: int) -> np.ndarray:
    n_samples = max(64, int(dur_s * sr))
    t = np.arange(n_samples, dtype=np.float32) / sr
    att = min(0.35, dur_s * 0.3)
    rel = min(0.30, dur_s * 0.3)
    env = np.minimum(t / max(0.01, att), 1.0)
    fade = max(1, int(rel * sr))
    env[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    sig = (
        0.38 * np.sin(2 * np.pi * freq * 0.997 * t)
        + 0.38 * np.sin(2 * np.pi * freq * 1.003 * t)
        + 0.16 * np.sin(2 * np.pi * 2 * freq * t)
    )
    return (sig * env).astype(np.float32)


def synth_perc(gm_note: int, sr: int) -> np.ndarray:
    rng = np.random.default_rng(gm_note)
    if gm_note in (60, 61):  # High / Low Bongo
        dur_s = 0.22
        t = np.arange(int(dur_s * sr), dtype=np.float32) / sr
        f0 = 330.0 if gm_note == 60 else 225.0
        freq = f0 * (1.0 + 0.35 * np.exp(-t / 0.025))
        phase = 2 * np.pi * np.cumsum(freq) / sr
        return (np.sin(phase) * np.exp(-t / 0.07)).astype(np.float32)
    if gm_note == 70:  # Maracas
        dur_s = 0.055
        n = int(dur_s * sr)
        t = np.arange(n, dtype=np.float32) / sr
        noise = rng.uniform(-1.0, 1.0, n).astype(np.float32)
        b, a = signal.butter(2, [4000 / (sr / 2), 9500 / (sr / 2)], btype="band")
        return (signal.lfilter(b, a, noise) * np.exp(-t / 0.018) * 0.55).astype(np.float32)
    if gm_note == 37:  # Cross-stick
        dur_s = 0.08
        t = np.arange(int(dur_s * sr), dtype=np.float32) / sr
        return ((np.sin(2 * np.pi * 1050 * t) + 0.4 * np.sin(2 * np.pi * 1850 * t)) * np.exp(-t / 0.014)).astype(np.float32)
    if gm_note == 36:  # Soft Kick
        dur_s = 0.18
        t = np.arange(int(dur_s * sr), dtype=np.float32) / sr
        freq = 50.0 + 75.0 * np.exp(-t / 0.028)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        return (np.sin(phase) * np.exp(-t / 0.065)).astype(np.float32)
    # Closed Hi-Hat (42)
    dur_s = 0.045
    n = int(dur_s * sr)
    t = np.arange(n, dtype=np.float32) / sr
    noise = rng.uniform(-1.0, 1.0, n).astype(np.float32)
    b, a = signal.butter(2, 6500 / (sr / 2), btype="high")
    return (signal.lfilter(b, a, noise) * np.exp(-t / 0.012) * 0.4).astype(np.float32)


def add_stereo(buf: np.ndarray, sig: np.ndarray, start_idx: int, gain: float, pan: float):
    """Mix mono signal into stereo buffer. pan in [-1.0 (L), +1.0 (R)]."""
    end_idx = min(len(buf), start_idx + len(sig))
    if end_idx <= start_idx:
        return
    seg = sig[:end_idx - start_idx] * gain
    lg = math.cos((pan + 1.0) * math.pi / 4.0)
    rg = math.sin((pan + 1.0) * math.pi / 4.0)
    buf[start_idx:end_idx, 0] += seg * lg
    buf[start_idx:end_idx, 1] += seg * rg


def render_audio_dsp(tracks: dict, bpm: float, total_beats: float, out_mp3: str):
    sr = 44100
    sec_per_beat = 60.0 / bpm
    total_samples = int((total_beats * sec_per_beat + 3.0) * sr)
    mix = np.zeros((total_samples, 2), dtype=np.float32)

    perc_cache = {n: synth_perc(n, sr) for n in (60, 61, 70, 37, 36, 42)}

    track_cfg = {
        "nylon_guitar": (0.24, -0.35),
        "requinto": (0.28, 0.25),
        "piano": (0.22, -0.10),
        "bass": (0.34, 0.0),
        "strings": (0.13, 0.0),
        "percussion": (0.22, 0.30),
    }

    for tname, (base_gain, pan) in track_cfg.items():
        for st, dur, pitch, vel in tracks[tname]:
            idx = int(st * sec_per_beat * sr)
            vel_scale = (vel / 100.0) * base_gain
            if tname in ("nylon_guitar", "requinto"):
                sig = synth_pluck(midi_to_hz(pitch), dur * sec_per_beat + 0.35, sr, bright=0.994 if tname == "requinto" else 0.990)
            elif tname == "piano":
                sig = synth_piano(midi_to_hz(pitch), dur * sec_per_beat + 0.25, sr)
            elif tname == "bass":
                sig = synth_bass(midi_to_hz(pitch), dur * sec_per_beat + 0.1, sr)
            elif tname == "strings":
                sig = synth_strings(midi_to_hz(pitch), dur * sec_per_beat + 0.25, sr)
            else:
                sig = perc_cache.get(pitch, perc_cache[70])
            add_stereo(mix, sig, idx, vel_scale, pan)

    # Gentle stereo room reverb via comb delays
    d1, d2 = int(0.037 * sr), int(0.053 * sr)
    a1, a2 = np.zeros(d1 + 1, dtype=np.float32), np.zeros(d2 + 1, dtype=np.float32)
    a1[0], a1[d1] = 1.0, -0.28
    a2[0], a2[d2] = 1.0, -0.24
    wet_l = signal.lfilter([0.22], a1, mix[:, 0])
    wet_r = signal.lfilter([0.22], a2, mix[:, 1])
    mix[:, 0] = mix[:, 0] * 0.88 + wet_r * 0.30
    mix[:, 1] = mix[:, 1] * 0.88 + wet_l * 0.30

    # Soft limiting & peak normalization
    mix = np.tanh(mix * 1.15)
    peak = float(np.max(np.abs(mix))) + 1e-6
    mix = (mix / peak) * 0.90

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_wav = tmp.name
    try:
        sf.write(tmp_wav, mix, sr, subtype="PCM_16")
        cmd = ["ffmpeg", "-y", "-i", tmp_wav, "-codec:a", "libmp3lame", "-b:a", "320k", out_mp3]
        subprocess.run(cmd, capture_output=True, check=True)
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)


def write_blueprint(out_md: str, name: str, key: str, mode: str, bpm: float, intensity: str,
                    sections: list, profile: dict | None, mid_path: str, mp3_path: str):
    lines = [
        f"# Bản phối mới: {name}",
        "",
        f"- **Giọng / Điệu tính:** `{key} {mode}`",
        f"- **Nhịp độ:** `{bpm} BPM` (`4/4`)",
        f"- **Sắc thái phối khí:** `{intensity}`",
        f"- **Tệp MIDI:** `{os.path.basename(mid_path)}`",
        f"- **Tệp MP3:** `{os.path.basename(mp3_path)}`",
        "",
    ]
    if profile:
        lines += [
            "## Tham chiếu phân tích từ MP3 mẫu",
            f"- **Số file tham chiếu:** {profile.get('source_count', 1)}",
            f"- **Phong cách gợi ý:** {profile.get('consensus', {}).get('recommended_style', 'Balada × Bolero')}",
            "",
        ]
    lines += [
        "## Bản đồ Hợp âm theo Phân đoạn (52 ô nhịp)",
        "",
        "| Phân đoạn | Số ô nhịp | Tiến trình Hợp âm |",
        "| :--- | :---: | :--- |",
    ]
    for sec_name, n_bars, bars in sections:
        bar_strs = []
        for b in bars:
            bar_strs.append(" – ".join(ch["name"] for _, _, ch in b))
        lines.append(f"| **{sec_name}** | {n_bars} | `{' | '.join(bar_strs)}` |")

    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Compose original Balada-Bolero MIDI + MP3.")
    parser.add_argument("--profile", help="JSON profile from analyze_mp3.py")
    parser.add_argument("--key", default=None, help="Override key (e.g., D, A, C, Bb)")
    parser.add_argument("--mode", default=None, choices=["Major", "Minor"], help="Override mode")
    parser.add_argument("--bpm", type=float, default=None, help="Override tempo BPM")
    parser.add_argument("--intensity", default=None, choices=["intimate", "dramatic"])
    parser.add_argument("--seed", type=int, default=101, help="Random seed for original variations")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--name", default="balada_bolero_original", help="Base filename")
    parser.add_argument("--soundfont", default=None, help="Optional .sf2 path if fluidsynth is installed")
    args = parser.parse_args()

    profile = None
    key, mode, bpm, intensity = "D", "Major", 78.0, "dramatic"
    if args.profile and os.path.exists(args.profile):
        with open(args.profile, encoding="utf-8") as f:
            profile = json.load(f)
        c = profile.get("consensus", {})
        key = c.get("key", key)
        mode = c.get("mode", mode)
        bpm = float(c.get("bpm", bpm))
        intensity = c.get("arrangement_intensity", intensity)

    if args.key:
        key = args.key
    if args.mode:
        mode = args.mode
    if args.bpm:
        bpm = args.bpm
    if args.intensity:
        intensity = args.intensity

    root_pc = NOTE_TO_PC.get(key, 2)
    rng = random.Random(args.seed)
    sections = generate_progression(root_pc, mode, rng)
    total_bars = sum(n for _, n, _ in sections)
    tracks = compose_tracks(sections, root_pc, mode, intensity, rng)

    os.makedirs(args.out_dir, exist_ok=True)
    mid_path = os.path.join(args.out_dir, f"{args.name}.mid")
    mp3_path = os.path.join(args.out_dir, f"{args.name}.mp3")
    md_path = os.path.join(args.out_dir, f"{args.name}_blueprint.md")

    write_midi_type1(tracks, bpm, mid_path)

    if args.soundfont and os.path.exists(args.soundfont) and shutil.which("fluidsynth"):
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_wav = tmp.name
        try:
            subprocess.run(["fluidsynth", "-ni", args.soundfont, mid_path, "-F", tmp_wav, "-r", "44100"], check=True)
            subprocess.run(["ffmpeg", "-y", "-i", tmp_wav, "-codec:a", "libmp3lame", "-b:a", "320k", mp3_path], capture_output=True, check=True)
        finally:
            if os.path.exists(tmp_wav):
                os.remove(tmp_wav)
    else:
        render_audio_dsp(tracks, bpm, total_bars * 4.0, mp3_path)

    write_blueprint(md_path, args.name, key, mode, bpm, intensity, sections, profile, mid_path, mp3_path)
    print(f"Created MIDI: {mid_path}")
    print(f"Created MP3:  {mp3_path}")
    print(f"Created Doc:  {md_path}")


if __name__ == "__main__":
    main()
