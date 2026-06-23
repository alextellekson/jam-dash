import dash
from dash import dcc, html, Input, Output, State, ctx, ALL
import base64
import itertools
import numpy as np
from music21 import roman, key, pitch, chord, interval, harmony
import os
import re

# --- DICTIONARIES ---

# --- NEW: CAGED SHAPE COLOR PALETTE ---
CAGED_COLORS = {
    'C-Shape': '#dc3545',  # Red
    'A-Shape': '#fd7e14',  # Orange
    'G-Shape': '#28a745',  # Green
    'E-Shape': '#007BFF',  # Blue
    'D-Shape': '#6f42c1'   # Purple
}

TUNINGS_FB = {
    'Standard Guitar': ['E', 'A', 'D', 'G', 'B', 'E'],
    'Drop D Guitar': ['D', 'A', 'D', 'G', 'B', 'E'],
    'Open G Guitar': ['D', 'G', 'D', 'G', 'B', 'D'],
    '5-String Banjo (Open G)': ['D', 'G', 'B', 'D'],
    '4-String Bass (Standard)': ['E', 'A', 'D', 'G'],
    '5-String Bass (Standard)': ['B', 'E', 'A', 'D', 'G'],
    'Mandolin (Standard)': ['G', 'D', 'A', 'E'],
    'Ukulele (Standard)': ['G', 'C', 'E', 'A'] # <--- NEW
}

TUNINGS_PITCHES = {
    'Standard Guitar': ['E2', 'A2', 'D3', 'G3', 'B3', 'E4'],
    'Drop D Guitar': ['D2', 'A2', 'D3', 'G3', 'B3', 'E4'],
    'Open G Guitar': ['D2', 'G2', 'D3', 'G3', 'B3', 'D4'],
    '5-String Banjo (Open G)': ['D3', 'G3', 'B3', 'D4'],
    '4-String Bass (Standard)': ['E1', 'A1', 'D2', 'G2'],
    '5-String Bass (Standard)': ['B0', 'E1', 'A1', 'D2', 'G2'],
    'Mandolin (Standard)': ['G3', 'D4', 'A4', 'E5'],
    'Ukulele (Standard)': ['G4', 'C4', 'E4', 'A4'] # <--- NEW
}

SCALE_OPTIONS = {
    'Major (Ionian)': 'Ionian', 'Minor (Aeolian)': 'Aeolian', 'Mixolydian': 'Mixolydian',
    'Dorian': 'Dorian', 'Lydian': 'Lydian', 'Phrygian': 'Phrygian', 'Locrian': 'Locrian',
    'Major Pentatonic': 'Majorpentatonic', 'Minor Pentatonic': 'Minorpentatonic',
    'Minor Blues': 'Minorblues', 'Major Blues': 'Majorblue'
}

SCALE_INTERVALS = {
    'Ionian': [0, 2, 4, 5, 7, 9, 11],
    'Aeolian': [0, 2, 3, 5, 7, 8, 10],
    'Mixolydian': [0, 2, 4, 5, 7, 9, 10],
    'Dorian': [0, 2, 3, 5, 7, 9, 10],
    'Lydian': [0, 2, 4, 6, 7, 9, 11],
    'Phrygian': [0, 1, 3, 5, 7, 8, 10],
    'Locrian': [0, 1, 3, 5, 6, 8, 10],
    'Majorpentatonic': [0, 2, 4, 7, 9],
    'Minorpentatonic': [0, 3, 5, 7, 10],
    'Minorblues': [0, 3, 5, 6, 7, 10],
    'Majorblue': [0, 2, 3, 4, 7, 9]
}

STANDARD_PITCHES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']

SEMITONE_INTERVALS = {
    0: 'R', 1: 'b2', 2: '2', 3: 'b3', 4: '3', 5: '4',
    6: 'b5', 7: '5', 8: 'b6', 9: '6', 10: 'b7', 11: '7'
}

PRESET_OPTIONS = [
    {'label': 'Custom Input', 'value': 'custom'},
    {'label': 'Pop Standard (Axis)', 'value': 'I, V, vi, IV'},
    {'label': '12-Bar Blues', 'value': 'I, IV, I, I, IV, IV, I, I, V7, IV7, I, V7'},
    {'label': 'Bluegrass Drive', 'value': 'I, IV, I, V'},
    {'label': 'Jazz Turnaround', 'value': 'ii, V7, I'},
    {'label': 'Doo-Wop / 50s', 'value': 'I, vi, IV, V'},
    {'label': 'R&B / Soul', 'value': 'I, vi, ii, V'},
    {'label': 'Pop Punk', 'value': 'vi, IV, I, V'},
    {'label': 'Classic Rock', 'value': 'I, bVII, IV, I'},
    {'label': 'Folk Canon', 'value': 'I, V, vi, iii, IV, I, IV, V'},
    {'label': 'Descending Minor', 'value': 'vi, V, IV, III7'},
    {'label': 'Classic Country / Folk', 'value': 'I, IV, V, I'},
    {'label': 'Modern Pop (Variant)', 'value': 'I, IV, vi, V'},
    {'label': 'Indie / Alt Rock', 'value': 'IV, I, V, vi'},
    {'label': 'Motown Walkup', 'value': 'I, ii, iii, IV'},
    {'label': 'Melancholy Creep', 'value': 'I, III, IV, iv'},
    {'label': 'Britpop Anthem', 'value': 'vi, I, V, IV'},
    {'label': 'Jazz Minor 2-5-1', 'value': 'vii°, III7, vi'},
    {'label': 'Jazz Rhythm Changes', 'value': 'I, vi, ii, V, iii, vi, ii, V'},
    {'label': 'Funk Vamp (Mixolydian)', 'value': 'I7, IV7'},
    {'label': 'Classic Ballad', 'value': 'I, I7, IV, iv'},
    {'label': 'Bluegrass: Train Beat', 'value': 'I, I, IV, V'},
    {'label': 'Bluegrass: Fiddle Tune Standard', 'value': 'I, IV, I, V, I'},
    {'label': 'Bluegrass: Ragtime Circle (Salty Dog)', 'value': 'I, VI7, II7, V7, I'},
    {'label': 'Bluegrass: Minor Mountain', 'value': 'i, bVII, i, V'},
    {'label': 'Jam Band: Dorian Groove', 'value': 'i, IV'},
    {'label': 'Jam Band: Mixolydian 2-Chord Vamp', 'value': 'I, bVII'},
    {'label': 'Jam Band: The "Franklin" Walk', 'value': 'I, bVII, IV, bVII'},
    {'label': 'Jam Band: Lydian/Rock Climb', 'value': 'I, bIII, IV, I'}
]

STANDARD_SHAPES = {
    ('5-String Banjo (Open G)', 'G Major'): [0, 0, 0, 0],
    ('5-String Banjo (Open G)', 'C Major'): [2, 0, 1, 2],
    ('5-String Banjo (Open G)', 'D Major'): [4, 2, 3, 4],
    ('5-String Banjo (Open G)', 'A Minor'): [2, 2, 1, 2],
    ('5-String Banjo (Open G)', 'E Minor'): [2, 0, 0, 2],
    ('5-String Banjo (Open G)', 'G 7'): [0, 0, 0, 3],
    ('Standard Guitar', 'C Major'): ['X', 3, 2, 0, 1, 0],
    ('Standard Guitar', 'A Major'): ['X', 0, 2, 2, 2, 0],
    ('Standard Guitar', 'G Major'): [3, 2, 0, 0, 0, 3],
    ('Standard Guitar', 'E Major'): [0, 2, 2, 1, 0, 0],
    ('Standard Guitar', 'D Major'): ['X', 'X', 0, 2, 3, 2],
    ('Standard Guitar', 'A Minor'): ['X', 0, 2, 2, 1, 0],
    ('Standard Guitar', 'E Minor'): [0, 2, 2, 0, 0, 0],
    ('Standard Guitar', 'G 7'): [3, 2, 0, 0, 0, 1],
    ('Mandolin (Standard)', 'G Major'): [0, 0, 2, 3],
    ('Mandolin (Standard)', 'C Major'): [0, 2, 3, 0],
    ('Mandolin (Standard)', 'D Major'): [2, 0, 0, 2],
    ('Mandolin (Standard)', 'A Minor'): [2, 2, 3, 5],
    ('4-String Bass (Standard)', 'G Major'): [3, 2, 0, 'X'],
    ('4-String Bass (Standard)', 'C Major'): ['X', 3, 2, 0],
}

MOVABLE_TEMPLATES = {
    'Standard Guitar': {
        'Major': {
            'C-Shape': {'root_string': 1, 'offsets': ['X', 0, -1, -3, -2, -3]},
            'A-Shape': {'root_string': 1, 'offsets': ['X', 0, 2, 2, 2, 0]},
            'G-Shape': {'root_string': 0, 'offsets': [0, -1, -3, -3, -3, 0]},
            'E-Shape': {'root_string': 0, 'offsets': [0, 2, 2, 1, 0, 0]},
            'D-Shape': {'root_string': 2, 'offsets': ['X', 'X', 0, 2, 3, 2]}
        },
        'Minor': {
            'Cm-Shape': {'root_string': 1, 'offsets': ['X', 0, -2, -3, -2, -3]},
            'Am-Shape': {'root_string': 1, 'offsets': ['X', 0, 2, 2, 1, 0]},
            'Gm-Shape': {'root_string': 0, 'offsets': [0, -2, -3, -3, 0, 0]},
            'Em-Shape': {'root_string': 0, 'offsets': [0, 2, 2, 0, 0, 0]},
            'Dm-Shape': {'root_string': 2, 'offsets': ['X', 'X', 0, 2, 3, 1]}
        }
    },
    '5-String Banjo (Open G)': {
        'Major': {
            'F-Shape': {'root_string': 0, 'offsets': [0, -1, -2, 0]},
            'D-Shape': {'root_string': 2, 'offsets': [1, -1, 0, 1]},
            'Barre': {'root_string': 1, 'offsets': [0, 0, 0, 0]}
        },
        'Minor': {
            'Fm-Shape': {'root_string': 0, 'offsets': [0, -2, -2, 0]},
            'Dm-Shape': {'root_string': 2, 'offsets': [0, -1, 0, 0]},
            'Barrem': {'root_string': 1, 'offsets': [0, 0, -1, 0]}
        }
    }
}

ARPEGGIO_TYPES = {
    'Major Triad': [0, 4, 7],
    'Minor Triad': [0, 3, 7],
    'Diminished Triad': [0, 3, 6],
    'Augmented Triad': [0, 4, 8],
    'Major 7th': [0, 4, 7, 11],
    'Minor 7th': [0, 3, 7, 10],
    'Dominant 7th': [0, 4, 7, 10],
    'Half-Diminished 7th (m7b5)': [0, 3, 6, 10],
    'Diminished 7th': [0, 3, 6, 9],
    'Augmented 7th': [0, 4, 8, 10],
    'Major 6th': [0, 4, 7, 9],
    'Minor 6th': [0, 3, 7, 9]
}

ARP_COLORS = [
    {'label': 'Blue', 'value': '#007BFF'},
    {'label': 'Red', 'value': '#dc3545'},
    {'label': 'Orange', 'value': '#fd7e14'},
    {'label': 'Purple', 'value': '#6f42c1'},
    {'label': 'Green', 'value': '#28a745'},
    {'label': 'Teal', 'value': '#20c997'}
]

# --- GLOBAL PALETTE ---
COLOR_ROOT = "#28a745"  # Green
COLOR_CHORD = "#007BFF"  # Blue
COLOR_SCALE = "#6c757d"  # Gray
COLOR_TENSION = "#dc3545"  # Red


# --- HELPER FUNCTIONS ---
def roman_to_literal(rn_str, master_key_str):
    try:
        target_key = key.Key(master_key_str)
        rn = roman.RomanNumeral(rn_str, target_key)

        literal = rn.root().name

        # Base Quality
        if rn.isMinorTriad():
            literal += 'm'
        elif rn.isDiminishedTriad():
            literal += 'dim'
        elif rn.isAugmentedTriad():
            literal += 'aug'

        # 7th Chord Handling
        if '7' in rn_str:
            if rn.isMajorSeventh():
                literal += 'maj7'
            elif rn.isMinorSeventh():
                if not literal.endswith('m'):
                    literal += 'm'
                literal += '7'
            elif rn.isHalfDiminishedSeventh():
                literal = literal.replace('dim', '') + 'm7b5'
            elif rn.isDiminishedSeventh():
                literal = literal.replace('dim', '') + 'dim7'
            else:
                literal += '7'  # Standard dominant 7th

        return literal
    except:
        # Safe fallback if music21 encounters a weird string
        return rn_str
def parse_progression_input(prog_string, master_key_str):
    raw_chords = [c.strip() for c in prog_string.split(',') if c.strip()]
    if not raw_chords:
        return ['I']

    translated_prog = []
    target_key = key.Key(master_key_str)

    for c_str in raw_chords:
        # Regex: If it starts with A-G, treat it as a literal chord
        if re.match(r'^[A-G]', c_str, re.IGNORECASE):
            try:
                # music21 parses the literal string (e.g., "Am", "G7")
                c_obj = harmony.ChordSymbol(c_str)
                # Translate it relative to the active Master Key
                rn = roman.romanNumeralFromChord(c_obj, target_key)
                translated_prog.append(rn.figure)
            except:
                # If the user types a weird typo, safely fall back to the I chord
                translated_prog.append('I')
        else:
            # It is already a Roman Numeral, just pass it through
            translated_prog.append(c_str)

    return translated_prog

def pure_tone_roughness(f1, f2, a1, a2):
    b1, b2, d, s1, s2 = 3.5, 5.75, 0.24, 0.0207, 18.96
    f_min, f_max = min(f1, f2), max(f1, f2)
    delta_f = f_max - f_min
    s = d / (s1 * f_min + s2)
    roughness = a1 * a2 * (np.exp(-b1 * s * delta_f) - np.exp(-b2 * s * delta_f))
    return max(0.0, roughness)


def note_pair_dissonance(freq1, freq2, num_harmonics=6, decay_rate=0.88):
    harmonics1 = [freq1 * n for n in range(1, num_harmonics + 1)]
    harmonics2 = [freq2 * n for n in range(1, num_harmonics + 1)]
    amps1 = [decay_rate ** (n - 1) for n in range(1, num_harmonics + 1)]
    amps2 = [decay_rate ** (n - 1) for n in range(1, num_harmonics + 1)]
    total_dissonance = 0.0
    for i in range(num_harmonics):
        for j in range(num_harmonics):
            total_dissonance += pure_tone_roughness(harmonics1[i], harmonics2[j], amps1[i], amps2[j])
    return total_dissonance


def analyze_voicing(chord_freqs, melody_freq=None, num_harmonics=6, decay_rate=0.88):
    chord_baseline = 0.0
    if len(chord_freqs) > 1:
        for f1, f2 in itertools.combinations(chord_freqs, 2):
            chord_baseline += note_pair_dissonance(f1, f2, num_harmonics, decay_rate)
    if melody_freq is None:
        return {"total_dissonance": chord_baseline}
    melody_friction = 0.0
    for chord_note in chord_freqs:
        melody_friction += note_pair_dissonance(chord_note, melody_freq, num_harmonics, decay_rate)
    return {"chord_baseline": chord_baseline, "melody_friction": melody_friction,
            "total_dissonance": chord_baseline + melody_friction}


def get_thermal_color(friction_score, is_chord=True):
    # Chords have an acoustic floor around 0.5. Single notes start at 0.0.
    baseline = 0.5 if is_chord else 0.0
    max_val = 1.5

    perceived = max(0.0, friction_score - baseline)
    range_val = max_val - baseline
    normalized = min(1.0, max(0.0, perceived / range_val))

    # 5-Stop Scientific Gradient (Plotly "Plasma" Palette)
    stops = [
        (0.00, (13, 8, 135)),  # Dark Indigo
        (0.25, (126, 3, 168)),  # Deep Purple
        (0.50, (204, 71, 120)),  # Magenta
        (0.75, (248, 149, 64)),  # Orange
        (1.00, (240, 249, 33))  # Bright Yellow
    ]

    for i in range(len(stops) - 1):
        t1, color1 = stops[i]
        t2, color2 = stops[i + 1]
        if t1 <= normalized <= t2:
            local_t = (normalized - t1) / (t2 - t1)
            r = int(color1[0] + local_t * (color2[0] - color1[0]))
            g = int(color1[1] + local_t * (color2[1] - color1[1]))
            b = int(color1[2] + local_t * (color2[2] - color1[2]))
            return f'rgb({r}, {g}, {b})'

    return 'rgb(240, 249, 33)'  # Fallback to max Plasma Yellow


def get_functional_tension(chord_obj, target_key):
    tonic_root = target_key.tonic.pitchClass
    tonic_3rd = (tonic_root + (3 if target_key.mode == 'minor' else 4)) % 12
    tonic_5th = (tonic_root + 7) % 12

    tension = 0.0
    for p in chord_obj.pitches:
        pc = p.pitchClass
        if pc == tonic_root:
            continue
        elif pc == tonic_3rd or pc == tonic_5th:
            tension += 0.1
        else:
            dist_to_root = min((pc - tonic_root) % 12, (12 - (pc - tonic_root)) % 12)
            dist_to_3rd = min((pc - tonic_3rd) % 12, (12 - (pc - tonic_3rd)) % 12)

            if dist_to_root == 1:
                tension += 1.0
            elif dist_to_3rd == 1:
                tension += 0.7
            elif dist_to_root == 2:
                tension += 0.4
            else:
                tension += 0.3

    avg_tension = tension / len(chord_obj.pitches)
    return min(1.5, avg_tension * 2.0)


def get_note_functional_gravity(pc, target_key):
    tonic_root = target_key.tonic.pitchClass
    tonic_3rd = (tonic_root + (3 if target_key.mode == 'minor' else 4)) % 12
    tonic_5th = (tonic_root + 7) % 12

    if pc == tonic_root: return 0.0
    if pc == tonic_3rd or pc == tonic_5th: return 0.2

    dist_to_root = min((pc - tonic_root) % 12, (12 - (pc - tonic_root)) % 12)
    dist_to_3rd = min((pc - tonic_3rd) % 12, (12 - (pc - tonic_3rd)) % 12)

    if dist_to_root == 1: return 1.5
    if dist_to_3rd == 1: return 1.0
    if dist_to_root == 2: return 0.6
    return 0.4


def generate_fretboard_matrix(tuning_notes, max_frets=22):
    fretboard = []
    for string_root in tuning_notes:
        p = pitch.Pitch(string_root)
        string_notes = []
        for _ in range(max_frets + 1):
            string_notes.append(p.pitchClass)
            p.transpose(1, inPlace=True)
        fretboard.append(string_notes)
    return fretboard


def generate_movable_shapes(tuning, root_pc, quality, matrix):
    templates = MOVABLE_TEMPLATES.get(tuning, {}).get(quality, {})
    shapes = []
    for shape_name, config in templates.items():
        root_string_idx = config['root_string']
        offsets = config['offsets']
        string_notes = matrix[root_string_idx]
        root_frets = [f for f, pc in enumerate(string_notes) if pc == root_pc]
        for rf in root_frets:
            actual_shape = []
            is_valid = True
            for offset in offsets:
                if offset == 'X':
                    actual_shape.append('X')
                else:
                    fret = rf + offset
                    if fret < 0 or fret > 15:
                        is_valid = False
                        break
                    actual_shape.append(fret)
            if is_valid: shapes.append((shape_name, actual_shape))
    shapes.sort(key=lambda x: min([f for f in x[1] if isinstance(f, int)]))
    return shapes


def find_voicings(matrix, target_pcs, bass_pc=None, max_span=5):
    all_shapes = []
    num_strings = len(matrix)
    string_options = []
    for string_idx in range(num_strings):
        options = [('X', None)]
        for fret in range(len(matrix[string_idx])):
            if matrix[string_idx][fret] in target_pcs:
                options.append((fret, matrix[string_idx][fret]))
        string_options.append(options)

    target_set = set(target_pcs)
    target_len = len(target_set)

    for combo in itertools.product(*string_options):
        frets_used = [fret for fret, pc in combo if fret != 'X' and fret != 0]
        notes_present = set([pc for fret, pc in combo if pc != None])

        # EXTENDED CHORD FLEXIBILITY
        if target_len <= 4:
            if len(notes_present) != target_len: continue
        else:
            if len(notes_present) < 4: continue

        if frets_used and (max(frets_used) - min(frets_used) > max_span): continue

        shape = [fret for fret, pc in combo]
        played_mask = [f != 'X' for f in shape]

        if any(played_mask):
            first_played = played_mask.index(True)

            # STRICT BASS NOTE ENFORCEMENT (INVERSIONS)
            if bass_pc is not None:
                actual_bass_pc = combo[first_played][1]
                if actual_bass_pc != bass_pc:
                    continue

            last_played = len(played_mask) - 1 - played_mask[::-1].index(True)
            if any(not played_mask[i] for i in range(first_played, last_played + 1)): continue

        all_shapes.append(shape)
    return all_shapes


def select_display_chords(shapes):
    if not shapes: return []
    shape_stats = []
    for s in shapes:
        played = [f for f in s if f != 'X']
        if len(played) < 3: continue
        frets = [f for f in played if f > 0]
        shape_stats.append({'shape': s, 'min_fret': min(frets) if frets else 0, 'num_strings': len(played)})
    if not shape_stats: return []
    shape_stats.sort(key=lambda x: x['min_fret'])
    selected = []
    for s in shape_stats:
        if len(selected) >= 6: break
        if s['shape'] not in selected: selected.append(s['shape'])
    return selected


def calculate_lazy_distance(shape1, shape2):
    dist = 0
    for f1, f2 in zip(shape1, shape2):
        if f1 == f2: continue
        if f1 == 'X' and f2 != 'X':
            dist += 3
        elif f1 != 'X' and f2 == 'X':
            dist += 2
        elif f1 != 'X' and f2 != 'X':
            dist += abs(f1 - f2)
    return dist


# --- PILL AND BUTTON GENERATORS ---
def make_note_pill(note_name, bg_color, tooltip_text=""):
    return html.Span(note_name, title=tooltip_text, style={
        'backgroundColor': bg_color, 'color': 'white', 'padding': '4px 12px',
        'borderRadius': '12px', 'marginRight': '6px', 'fontWeight': 'bold',
        'display': 'inline-block', 'marginBottom': '6px', 'fontSize': '13px',
        'border': f'1px solid {bg_color}', 'cursor': 'help'
    })


def make_heatmap_button(numeral, is_safe, idx, is_active, tooltip_text="", thermal_bg=None):
    bg_color = thermal_bg if thermal_bg else ('#e8f5e9' if is_safe else '#ffe6e6')
    text_color = 'white' if thermal_bg else ('#28a745' if is_safe else '#dc3545')
    icon = '🟢' if is_safe else '🔴'

    if is_active:
        border_style = '3px solid white' if thermal_bg else f'3px solid {"#28a745" if is_safe else "#dc3545"}'
        box_shadow = '0 0 8px rgba(0,0,0,0.5)' if thermal_bg else '0 2px 6px rgba(0,0,0,0.2)'
        transform = 'scale(1.05)'
    else:
        border_style = f'1px solid {bg_color}' if thermal_bg else f'1px solid {"#28a745" if is_safe else "#dc3545"}'
        transform = 'scale(1)'
        box_shadow = 'none'

    return html.Button(
        f"{numeral} {icon}",
        title=tooltip_text,
        id={'type': 'chord-btn', 'index': idx},
        n_clicks=0,
        style={
            'backgroundColor': bg_color, 'color': text_color, 'padding': '6px 12px',
            'borderRadius': '6px', 'marginRight': '8px', 'fontWeight': 'bold',
            'border': border_style, 'display': 'inline-block', 'marginBottom': '8px',
            'cursor': 'pointer', 'outline': 'none', 'transition': 'all 0.2s',
            'transform': transform, 'boxShadow': box_shadow
        }
    )


def make_text_pill(text, bg_color, tooltip_text=""):
    return html.Span(text, title=tooltip_text, style={
        'backgroundColor': bg_color, 'color': 'white', 'padding': '4px 10px',
        'borderRadius': '10px', 'marginRight': '6px', 'fontWeight': 'bold',
        'display': 'inline-block', 'marginBottom': '6px', 'fontSize': '12px',
        'border': f'1px solid {bg_color}', 'cursor': 'help'
    })


def get_diatonic_chords(selected_key, selected_scale):
    scale_type = selected_scale.split(' ')[0]
    major_scale_chords = ["I", "ii", "iii", "IV", "V", "vi", "vii°"]
    minor_scale_chords = ["i", "ii°", "III", "iv", "v", "VI", "VII"]

    MODE_CHORDS = {
        'Ionian': major_scale_chords,
        'Aeolian': minor_scale_chords,
        'Mixolydian': ["I", "ii", "iii°", "IV", "v", "vi", "VII"],
        'Dorian': ["i", "ii", "III", "IV", "v", "vi°", "VII"],
        'Lydian': ["I", "II", "iii", "iv°", "V", "vi", "vii"],
        'Phrygian': ["i", "II", "III", "iv", "v°", "VI", "vii"],
        'Locrian': ["i°", "II", "iii", "iv", "V", "VI", "vii"]
    }

    if scale_type in MODE_CHORDS:
        return MODE_CHORDS[scale_type]
    elif scale_type == "Majorpentatonic":
        return ["I", "IV", "V"]
    elif scale_type == "Minorpentatonic":
        return ["i", "iv", "v"]
    elif scale_type in ["Minorblues", "Majorblue"]:
        return ["I7", "IV7", "V7"]
    else:
        return []


# --- ADD label_mode='notes' TO THE DEFINITION ---
def generate_master_roadmap_svg(scale_pc_set, matrix, chord_root_pc, chord_pcs, tuning_notes, heatmap_mode='off',
                                chord_freqs=None, target_key=None, label_mode='notes'):
    num_strings = len(matrix)
    start_fret = 1
    end_fret = 20
    width = 1400
    height = 200
    margin_x, margin_y = 40, 30

    # --- NEW: Extract Master Root for interval math ---
    master_root_pc = target_key.tonic.pitchClass if target_key else 0

    string_spacing = (height - 2 * margin_y) / (num_strings - 1) if num_strings > 1 else 0
    fret_spacing = (width - 2 * margin_x) / (end_fret - start_fret + 1)

    svg = f'<svg width="100%" height="100%" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">'

    # ... (Keep the fret drawing loops exactly the same) ...
    for i in range(end_fret - start_fret + 2):
        x = margin_x + i * fret_spacing
        stroke_width = 4 if i == 0 else 2
        svg += f'<line x1="{x}" y1="{margin_y}" x2="{x}" y2="{height - margin_y}" stroke="#bbb" stroke-width="{stroke_width}"/>'

    for i in range(num_strings):
        y = margin_y + (num_strings - 1 - i) * string_spacing
        svg += f'<line x1="{margin_x}" y1="{y}" x2="{width - margin_x}" y2="{y}" stroke="#888" stroke-width="2"/>'

    for i in range(end_fret - start_fret + 1):
        actual_fret = start_fret + i
        if actual_fret in [3, 5, 7, 9, 12, 15, 17, 19]:
            x_text = margin_x + (i * fret_spacing) + (fret_spacing / 2)
            svg += f'<text x="{x_text}" y="{height - 5}" font-family="Arial" font-size="14" fill="#999" text-anchor="middle">{actual_fret}</text>'

    for string_idx in range(num_strings):
        y = margin_y + (num_strings - 1 - string_idx) * string_spacing

        for fret in range(0, end_fret + 1):
            if fret >= len(matrix[string_idx]): continue
            pc = matrix[string_idx][fret]

            if pc in scale_pc_set:
                if fret == 0:
                    x = margin_x - 20
                else:
                    x = margin_x + ((fret - start_fret) * fret_spacing) + (fret_spacing / 2)

                # --- NEW: Dynamic Text Logic ---
                if label_mode == 'intervals':
                    display_text = SEMITONE_INTERVALS[(pc - master_root_pc) % 12]
                else:
                    display_text = STANDARD_PITCHES[pc]

                if heatmap_mode == 'acoustic' and chord_freqs:
                    melody_pitch = pitch.Pitch(STANDARD_PITCHES[pc])
                    melody_pitch.octave = 5
                    friction = analyze_voicing(chord_freqs, melody_pitch.frequency)['melody_friction']
                    fill_color = get_thermal_color(friction, is_chord=False)
                elif heatmap_mode == 'functional' and target_key:
                    gravity = get_note_functional_gravity(pc, target_key)
                    fill_color = get_thermal_color(gravity, is_chord=False)
                else:
                    if pc == chord_root_pc:
                        fill_color = COLOR_ROOT
                    elif pc in chord_pcs:
                        fill_color = COLOR_CHORD
                    else:
                        fill_color = COLOR_SCALE

                svg += f'<circle cx="{x}" cy="{y}" r="14" fill="{fill_color}"/>'
                # Swap note_name for display_text
                svg += f'<text x="{x}" y="{y + 4}" font-family="Arial" font-size="12" fill="white" text-anchor="middle" font-weight="bold">{display_text}</text>'

            elif fret == 0:
                string_label = tuning_notes[string_idx]
                svg += f'<text x="{margin_x - 20}" y="{y + 5}" font-family="Arial" font-size="14" fill="#333" font-weight="bold" text-anchor="middle">{string_label}</text>'

    svg += '</svg>'
    return svg


def generate_chord_box_svg(shape, chord_name, matrix, chord_root_pc, chord_pcs, scale_pc_set, heatmap_mode='off',
                           chord_freqs=None, target_key=None, common_pcs=None):
    num_strings = len(shape)
    frets_played = [f for f in shape if isinstance(f, int) and f > 0]
    min_fret = min(frets_played) if frets_played else 1

    # Anchor 1st-position chords to the nut
    if min_fret <= 2:
        min_fret = 1

    max_fret = max(frets_played) if frets_played else 4
    if max_fret - min_fret < 3: max_fret = min_fret + 3

    width, height = 150, 200
    margin_x, margin_y = 30, 50
    string_spacing = (width - 2 * margin_x) / (num_strings - 1) if num_strings > 1 else 0
    fret_spacing = (height - 2 * margin_y) / (max_fret - min_fret + 1)

    svg = f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">'
    svg += f'<text x="{width / 2}" y="25" font-family="Arial" font-size="14" font-weight="bold" text-anchor="middle">{chord_name}</text>'

    for i in range(max_fret - min_fret + 2):
        y = margin_y + i * fret_spacing
        stroke_width = 4 if (min_fret == 1 and i == 0) else 1.5
        svg += f'<line x1="{margin_x}" y1="{y}" x2="{width - margin_x}" y2="{y}" stroke="black" stroke-width="{stroke_width}"/>'
    for i in range(num_strings):
        x = margin_x + i * string_spacing
        svg += f'<line x1="{x}" y1="{margin_y}" x2="{x}" y2="{height - margin_y}" stroke="black" stroke-width="1.5"/>'
    if min_fret > 1:
        svg += f'<text x="{margin_x - 15}" y="{margin_y + fret_spacing / 2 + 5}" font-family="Arial" font-size="12">{min_fret}fr</text>'

    for i, fret in enumerate(shape):
        x = margin_x + i * string_spacing
        if fret == 'X':
            svg += f'<text x="{x}" y="{margin_y - 10}" font-family="Arial" font-size="14" text-anchor="middle">X</text>'
        else:
            pc = matrix[i][fret]

            if heatmap_mode == 'acoustic' and chord_freqs:
                note_name = STANDARD_PITCHES[pc]
                melody_pitch = pitch.Pitch(note_name)
                melody_pitch.octave = 5
                friction = analyze_voicing(chord_freqs, melody_pitch.frequency)['melody_friction']
                fill_color = get_thermal_color(friction, is_chord=False)
            elif heatmap_mode == 'functional' and target_key:
                gravity = get_note_functional_gravity(pc, target_key)
                fill_color = get_thermal_color(gravity, is_chord=False)
            else:
                if common_pcs and pc in common_pcs:
                    fill_color = "#ffc107"  # Gold
                elif pc == chord_root_pc:
                    fill_color = COLOR_ROOT
                elif pc in chord_pcs:
                    fill_color = COLOR_CHORD
                else:
                    fill_color = COLOR_SCALE

            if fret == 0:
                svg += f'<circle cx="{x}" cy="{margin_y - 15}" r="7" fill="{fill_color}"/>'
            else:
                y = margin_y + ((fret - min_fret) * fret_spacing) + (fret_spacing / 2)
                svg += f'<circle cx="{x}" cy="{y}" r="8" fill="{fill_color}"/>'
    svg += '</svg>'
    return svg


def generate_overlay_svg(shape, chord_obj, scale_pc_set, matrix, chord_name="", heatmap_mode='off', chord_freqs=None,
                         target_key=None, common_pcs=None):
    num_strings = len(shape)
    frets_played = [f for f in shape if isinstance(f, int) and f > 0]
    min_fret = min(frets_played) if frets_played else 1
    max_fret = max(frets_played) if frets_played else 4

    start_fret = max(1, min_fret - 1)
    end_fret = start_fret + 4
    if max_fret > end_fret:
        end_fret = max_fret
        start_fret = max(1, end_fret - 4)

    width, height = 180, 240
    margin_x, margin_y = 30, 40
    string_spacing = (width - 2 * margin_x) / (num_strings - 1) if num_strings > 1 else 0
    fret_spacing = (height - 2 * margin_y) / 5

    chord_root_pc = chord_obj.root().pitchClass
    chord_pcs = [p.pitchClass for p in chord_obj.pitches]

    def get_color(pc):
        if heatmap_mode == 'acoustic' and chord_freqs:
            note_name = STANDARD_PITCHES[pc]
            melody_pitch = pitch.Pitch(note_name)
            melody_pitch.octave = 5
            friction = analyze_voicing(chord_freqs, melody_pitch.frequency)['melody_friction']
            return get_thermal_color(friction, is_chord=False)
        elif heatmap_mode == 'functional' and target_key:
            gravity = get_note_functional_gravity(pc, target_key)
            return get_thermal_color(gravity, is_chord=False)
        else:
            if common_pcs and pc in common_pcs:
                return "#ffc107"
            elif pc == chord_root_pc:
                return COLOR_ROOT
            elif pc in chord_pcs:
                return COLOR_CHORD
            else:
                return COLOR_SCALE

    svg = f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">'
    svg += f'<text x="{width / 2}" y="20" font-family="Arial" font-size="14" font-weight="bold" text-anchor="middle">{chord_name}</text>'

    for i in range(6):
        y = margin_y + i * fret_spacing
        stroke_width = 4 if (start_fret == 1 and i == 0) else 1.5
        svg += f'<line x1="{margin_x}" y1="{y}" x2="{width - margin_x}" y2="{y}" stroke="#aaa" stroke-width="{stroke_width}"/>'
    for i in range(num_strings):
        x = margin_x + i * string_spacing
        svg += f'<line x1="{x}" y1="{margin_y}" x2="{x}" y2="{height - margin_y}" stroke="#aaa" stroke-width="1.5"/>'

    for i in range(5):
        y_text = margin_y + (i * fret_spacing) + (fret_spacing / 2) + 4
        svg += f'<text x="{margin_x - 18}" y="{y_text}" font-family="Arial" font-size="10" fill="#666">{start_fret + i}fr</text>'

    for string_idx in range(num_strings):
        x = margin_x + string_idx * string_spacing
        if shape[string_idx] == 'X':
            svg += f'<text x="{x}" y="{margin_y - 8}" font-family="Arial" font-size="12" fill="#888" text-anchor="middle">X</text>'
        elif shape[string_idx] == 0:
            open_pc = matrix[string_idx][0]
            if open_pc in chord_pcs or open_pc in scale_pc_set:
                label = SEMITONE_INTERVALS[(open_pc - chord_root_pc) % 12]
                color = get_color(open_pc)
                svg += f'<circle cx="{x}" cy="{margin_y - 12}" r="9" fill="{color}"/>'
                svg += f'<text x="{x}" y="{margin_y - 8}" font-family="Arial" font-size="10" fill="white" text-anchor="middle" font-weight="bold">{label}</text>'

        for fret in range(start_fret, end_fret + 1):
            if fret >= len(matrix[string_idx]): continue
            y = margin_y + ((fret - start_fret) * fret_spacing) + (fret_spacing / 2)

            note_pc = matrix[string_idx][fret]
            is_in_chord = (fret == shape[string_idx])

            if note_pc in scale_pc_set or note_pc in chord_pcs:
                label = SEMITONE_INTERVALS[(note_pc - chord_root_pc) % 12]
                color = get_color(note_pc)

                if is_in_chord:
                    svg += f'<circle cx="{x}" cy="{y}" r="11" fill="{color}"/>'
                    svg += f'<text x="{x}" y="{y + 4}" font-family="Arial" font-size="11" fill="white" text-anchor="middle" font-weight="bold">{label}</text>'
                else:
                    svg += f'<circle cx="{x}" cy="{y}" r="10" fill="none" stroke="{color}" stroke-width="2"/>'
                    svg += f'<text x="{x}" y="{y + 4}" font-family="Arial" font-size="10" fill="{color}" text-anchor="middle" font-weight="bold">{label}</text>'

    svg += '</svg>'
    return svg


# --- APP INITIALIZATION & LAYOUT ---
app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server
app.title = "Jam Session Theory Engine"

KEY_OPTIONS = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']

app.layout = html.Div(
    style={'fontFamily': 'Arial, sans-serif', 'padding': '20px', 'backgroundColor': '#f4f7f6', 'minHeight': '100vh'},
    children=[
        html.H1("Jam Session Theory Engine", style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '30px'}),

        # --- NEW: MASTER TAB SYSTEM ---
        dcc.Tabs(id="master-tabs", value='tab-main', style={'marginBottom': '20px'}, children=[

            # --- TAB 1: THE CORE DASHBOARD ---
            dcc.Tab(label='Core Dashboard', value='tab-main',
                    style={'fontWeight': 'bold', 'fontSize': '16px', 'padding': '12px'},
                    selected_style={'fontWeight': 'bold', 'fontSize': '16px', 'padding': '12px',
                                    'backgroundColor': '#e8f5e9', 'borderTop': '4px solid #2ca02c'},
                    children=[
                        html.Div(style={'paddingTop': '20px'}, children=[

                            html.Div(
                                style={'display': 'flex', 'flexDirection': 'row', 'gap': '20px', 'marginBottom': '20px',
                                       'alignItems': 'stretch', 'flexWrap': 'wrap'}, children=[

                                    html.Div(style={'flex': '1.5', 'minWidth': '350px', 'backgroundColor': '#ffffff',
                                                    'padding': '20px',
                                                    'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.05)'},
                                             children=[
                                                 html.H3("Setup & Progression",
                                                         style={'marginTop': '0', 'color': '#34495e'}),

                                                 html.Div(
                                                     style={'display': 'flex', 'gap': '15px', 'marginBottom': '15px'},
                                                     children=[
                                                         html.Div(style={'flex': '1'}, children=[
                                                             html.Label("Instrument/Tuning:",
                                                                        style={'fontWeight': 'bold'}),
                                                             dcc.Dropdown(id='tuning-dropdown',
                                                                          options=[{'label': k, 'value': k} for k in
                                                                                   TUNINGS_FB.keys()],
                                                                          value='Standard Guitar', clearable=False)
                                                         ]),
                                                         html.Div(style={'flex': '1'}, children=[
                                                             html.Label("Rhythm Engine Mode:",
                                                                        style={'fontWeight': 'bold'}),
                                                             dcc.Dropdown(
                                                                 id='engine-mode-toggle',
                                                                 options=[
                                                                     {'label': 'CAGED / Movable', 'value': 'movable'},
                                                                     {'label': 'Algorithmic Explorer',
                                                                      'value': 'algo'}],
                                                                 value='movable', clearable=False
                                                             )
                                                         ]),
                                                         html.Div(style={'flex': '1'}, children=[
                                                             html.Label("Analysis Heatmap Mode:",
                                                                        style={'fontWeight': 'bold',
                                                                               'color': '#d62728'}),
                                                             dcc.RadioItems(
                                                                 id='heatmap-mode',
                                                                 options=[
                                                                     {'label': ' Off', 'value': 'off'},
                                                                     {'label': ' Acoustic (Physics)',
                                                                      'value': 'acoustic'},
                                                                     {'label': ' Functional (Theory)',
                                                                      'value': 'functional'}
                                                                 ],
                                                                 value='off',
                                                                 style={'marginTop': '8px', 'fontWeight': 'bold',
                                                                        'display': 'flex',
                                                                        'flexDirection': 'column', 'gap': '4px'}
                                                             )
                                                         ])
                                                     ]),

                                                 html.Div(
                                                     style={'display': 'flex', 'gap': '15px', 'marginBottom': '15px'},
                                                     children=[
                                                         html.Div(style={'flex': '1'}, children=[
                                                             html.Label("Master Key:", style={'fontWeight': 'bold'}),
                                                             dcc.Dropdown(id='key-dropdown',
                                                                          options=[{'label': k, 'value': k} for k in
                                                                                   KEY_OPTIONS], value='G',
                                                                          clearable=False)
                                                         ]),
                                                         html.Div(style={'flex': '1'}, children=[
                                                             html.Label("Capo Fret:", style={'fontWeight': 'bold'}),
                                                             dcc.Dropdown(id='capo-dropdown',
                                                                          options=[{'label': '0 (Open)',
                                                                                    'value': 0}] + [
                                                                                      {'label': f'Fret {i}', 'value': i}
                                                                                      for i in range(1, 12)],
                                                                          value=0, clearable=False)
                                                         ]),
                                                         html.Div(style={'flex': '1.5'}, children=[
                                                             html.Label("Lead Scale:",
                                                                        style={'fontWeight': 'bold'}),
                                                             dcc.Dropdown(id='scale-dropdown',
                                                                          options=[{'label': k, 'value': v} for k, v in
                                                                                   SCALE_OPTIONS.items()],
                                                                          value='Ionian', clearable=False)
                                                         ]),
                                                         html.Div(style={'flex': '1.5'}, children=[
                                                             html.Label("Roadmap Labels:",
                                                                        style={'fontWeight': 'bold'}),
                                                             dcc.Dropdown(id='label-dropdown',
                                                                          options=[{'label': 'Note Names (A, B, C)',
                                                                                    'value': 'notes'},
                                                                                   {
                                                                                       'label': 'Scale Intervals (R, 3, 5)',
                                                                                       'value': 'intervals'}],
                                                                          value='notes', clearable=False)
                                                         ])
                                                     ]),

                                                 html.Hr(style={'borderTop': '1px solid #eee'}),

                                                 html.Div(
                                                     style={'display': 'flex', 'gap': '15px', 'alignItems': 'flex-end'},
                                                     children=[
                                                         html.Div(style={'flex': '1'}, children=[
                                                             html.Label("Progression Preset:",
                                                                        style={'fontWeight': 'bold'}),
                                                             dcc.Dropdown(id='preset-dropdown', options=PRESET_OPTIONS,
                                                                          value='I, V, vi, IV',
                                                                          clearable=False)
                                                         ]),
                                                         html.Div(style={'flex': '2'}, children=[
                                                             html.Label("Custom Progression:",
                                                                        style={'fontWeight': 'bold'}),
                                                             dcc.Input(id='custom-progression', type='text',
                                                                       value='I, V, vi, IV',
                                                                       style={'width': '100%', 'padding': '8px',
                                                                              'boxSizing': 'border-box'})
                                                         ])
                                                     ]),

                                                 html.Div(id='custom-input-advice', style={'display': 'none'}),
                                                 dcc.Store(id='deep-dive-index', data=0)
                                             ]),

                                    html.Div(style={'flex': '1.2', 'minWidth': '350px', 'backgroundColor': '#f8f9fa',
                                                    'padding': '20px',
                                                    'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.05)',
                                                    'border': '1px solid #dee2e6',
                                                    'display': 'flex', 'flexDirection': 'column',
                                                    'justifyContent': 'space-between'}, children=[

                                        html.Div(id='advice-content'),

                                        html.Div(style={'marginTop': '20px', 'borderTop': '1px solid #ddd',
                                                        'paddingTop': '15px'}, children=[
                                            html.Div("Auto-Play Progression:",
                                                     style={'fontWeight': 'bold', 'marginBottom': '10px',
                                                            'fontSize': '14px', 'color': '#555'}),
                                            html.Div(style={'display': 'flex', 'gap': '15px', 'alignItems': 'center'},
                                                     children=[
                                                         html.Div(style={'display': 'flex', 'alignItems': 'center'},
                                                                  children=[
                                                                      html.Label("BPM:", style={'fontWeight': 'bold',
                                                                                                'fontSize': '14px',
                                                                                                'marginRight': '8px'}),
                                                                      dcc.Input(id='bpm-input', type='number', value=85,
                                                                                min=40, max=240,
                                                                                style={'width': '70px',
                                                                                       'padding': '8px',
                                                                                       'borderRadius': '5px',
                                                                                       'border': '1px solid #ccc',
                                                                                       'textAlign': 'center'})
                                                                  ]),
                                                         html.Button("▶ Auto-Play", id='play-button', n_clicks=0,
                                                                     style={'backgroundColor': '#28a745',
                                                                            'color': 'white', 'border': 'none',
                                                                            'borderRadius': '5px',
                                                                            'padding': '10px 20px',
                                                                            'fontWeight': 'bold',
                                                                            'cursor': 'pointer', 'fontSize': '14px',
                                                                            'flex': '1'}),
                                                         dcc.Interval(id='jam-interval', disabled=True)
                                                     ])
                                        ])
                                    ])
                                ]),

                            html.Div(style={'backgroundColor': 'white', 'padding': '15px', 'borderRadius': '10px',
                                            'boxShadow': '0 4px 8px rgba(0,0,0,0.1)', 'marginBottom': '20px'},
                                     children=[
                                         html.H3("Master Scale Roadmap",
                                                 style={'marginTop': '0', 'marginBottom': '15px',
                                                        'textAlign': 'center'}),

                                         html.Div(
                                             style={'display': 'flex', 'flexDirection': 'row', 'alignItems': 'center',
                                                    'justifyContent': 'center', 'gap': '30px', 'flexWrap': 'wrap'},
                                             children=[
                                                 html.Div(
                                                     style={'flex': '1', 'minWidth': '600px', 'textAlign': 'center'},
                                                     children=[
                                                         html.Img(id='fretboard-image',
                                                                  style={'maxWidth': '100%', 'height': 'auto',
                                                                         'maxHeight': '220px'})
                                                     ]),

                                                 html.Div(style={'backgroundColor': '#f8f9fa', 'padding': '15px',
                                                                 'borderRadius': '8px',
                                                                 'border': '1px solid #ddd', 'minWidth': '160px',
                                                                 'boxShadow': '0 2px 4px rgba(0,0,0,0.05)'}, children=[
                                                     html.Div("Color Key",
                                                              style={'fontWeight': 'bold', 'marginBottom': '12px',
                                                                     'textAlign': 'center',
                                                                     'borderBottom': '1px solid #ccc',
                                                                     'paddingBottom': '5px'}),
                                                     html.Div(style={'display': 'flex', 'alignItems': 'center',
                                                                     'marginBottom': '8px'},
                                                              children=[
                                                                  html.Div(
                                                                      style={'width': '16px', 'height': '16px',
                                                                             'backgroundColor': '#ffc107',
                                                                             'borderRadius': '50%',
                                                                             'marginRight': '12px'}),
                                                                  html.Span("Pivot Note", style={'fontWeight': 'bold',
                                                                                                 'fontSize': '14px',
                                                                                                 'color': '#b38600'})
                                                              ]),
                                                     html.Div(style={'display': 'flex', 'alignItems': 'center',
                                                                     'marginBottom': '8px'},
                                                              children=[
                                                                  html.Div(
                                                                      style={'width': '16px', 'height': '16px',
                                                                             'backgroundColor': COLOR_ROOT,
                                                                             'borderRadius': '50%',
                                                                             'marginRight': '12px'}),
                                                                  html.Span("Root Note", style={'fontWeight': 'bold',
                                                                                                'fontSize': '14px'})
                                                              ]),
                                                     html.Div(style={'display': 'flex', 'alignItems': 'center',
                                                                     'marginBottom': '8px'},
                                                              children=[
                                                                  html.Div(
                                                                      style={'width': '16px', 'height': '16px',
                                                                             'backgroundColor': COLOR_CHORD,
                                                                             'borderRadius': '50%',
                                                                             'marginRight': '12px'}),
                                                                  html.Span("Chord Tone", style={'fontWeight': 'bold',
                                                                                                 'fontSize': '14px'})
                                                              ]),
                                                     html.Div(style={'display': 'flex', 'alignItems': 'center'},
                                                              children=[
                                                                  html.Div(style={'width': '16px', 'height': '16px',
                                                                                  'backgroundColor': COLOR_SCALE,
                                                                                  'borderRadius': '50%',
                                                                                  'marginRight': '12px'}),
                                                                  html.Span("Scale Tone",
                                                                            style={'color': '#555', 'fontSize': '14px'})
                                                              ]),
                                                 ])
                                             ])
                                     ]),

                            dcc.Tabs(id="tabs-engine", value='tab-rhythm', children=[
                                dcc.Tab(label='Rhythm Voicings', value='tab-rhythm', style={'fontWeight': 'bold'},
                                        selected_style={'fontWeight': 'bold', 'backgroundColor': '#e6f2ff',
                                                        'borderTop': '3px solid #007BFF'}, children=[
                                        html.Div(style={'backgroundColor': 'white', 'padding': '20px',
                                                        'borderRadius': '0 0 10px 10px',
                                                        'boxShadow': '0 4px 8px rgba(0,0,0,0.1)'}, children=[
                                            html.Div(id='progression-grid-container',
                                                     style={'display': 'flex', 'flexDirection': 'row', 'gap': '15px',
                                                            'overflowX': 'auto',
                                                            'paddingBottom': '10px', 'alignItems': 'flex-start'})
                                        ])
                                    ]),
                                dcc.Tab(label='Lead Roadmap (Scale Overlay)', value='tab-lead',
                                        style={'fontWeight': 'bold'},
                                        selected_style={'fontWeight': 'bold', 'backgroundColor': '#e8f5e9',
                                                        'borderTop': '3px solid #2ca02c'}, children=[
                                        html.Div(style={'backgroundColor': 'white', 'padding': '20px',
                                                        'borderRadius': '0 0 10px 10px',
                                                        'boxShadow': '0 4px 8px rgba(0,0,0,0.1)'}, children=[
                                            html.Div(id='lead-grid-container',
                                                     style={'display': 'flex', 'flexDirection': 'row', 'gap': '15px',
                                                            'overflowX': 'auto',
                                                            'paddingBottom': '10px', 'alignItems': 'flex-start'})
                                        ])
                                    ])
                            ])
                        ])
                    ]),

            # --- TAB 2: CAGED ARPEGGIO EXPLORER ---
            dcc.Tab(label='CAGED Arpeggio Explorer', value='tab-expansion',
                    style={'fontWeight': 'bold', 'fontSize': '16px', 'padding': '12px'},
                    selected_style={'fontWeight': 'bold', 'fontSize': '16px', 'padding': '12px',
                                    'backgroundColor': '#e6f2ff', 'borderTop': '4px solid #007BFF'},
                    children=[
                        html.Div(style={'backgroundColor': '#ffffff', 'padding': '20px', 'marginTop': '20px',
                                        'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.05)'}, children=[
                            html.H3("Arpeggio Matrix", style={'marginTop': '0', 'color': '#34495e'}),

                            # Isolated Tab 2 Setup
                            html.Div(style={'display': 'flex', 'gap': '15px', 'marginBottom': '20px',
                                            'paddingBottom': '15px', 'borderBottom': '1px solid #eee'}, children=[
                                html.Div(style={'flex': '1'}, children=[
                                    html.Label("Instrument/Tuning:", style={'fontWeight': 'bold'}),
                                    dcc.Dropdown(id='tuning-dropdown-tab2',
                                                 options=[{'label': k, 'value': k} for k in TUNINGS_FB.keys()],
                                                 value='Standard Guitar', clearable=False)
                                ]),
                                html.Div(style={'flex': '1'}, children=[
                                    html.Label("Capo Fret:", style={'fontWeight': 'bold'}),
                                    dcc.Dropdown(id='capo-dropdown-tab2',
                                                 options=[{'label': '0 (Open)', 'value': 0}] + [
                                                     {'label': f'Fret {i}', 'value': i} for i in range(1, 12)], value=0,
                                                 clearable=False)
                                ]),
                            ]),

                            # Dynamic Input Rows Container
                            html.Div(id='arp-rows-container', children=[]),

                            html.Button("➕ Add Arpeggio", id='add-arp-btn', n_clicks=0,
                                        style={'backgroundColor': '#28a745', 'color': 'white', 'padding': '8px 16px',
                                               'borderRadius': '6px', 'border': 'none', 'fontWeight': 'bold',
                                               'cursor': 'pointer', 'marginTop': '10px'})
                        ]),

                        # Master Overlap Roadmap
                        html.Div(style={'backgroundColor': 'white', 'padding': '15px', 'borderRadius': '10px',
                                        'boxShadow': '0 4px 8px rgba(0,0,0,0.1)', 'marginTop': '20px',
                                        'textAlign': 'center'}, children=[
                            html.H3("Master Overlap Roadmap", style={'marginTop': '0', 'marginBottom': '15px'}),
                            html.Div(id='arp-master-svg-container', style={'overflowX': 'auto'})
                        ]),

                        # --- NEW: CAGED Shape Legend ---
                        html.Div(
                            style={'display': 'flex', 'justifyContent': 'center', 'gap': '20px', 'marginTop': '20px',
                                   'flexWrap': 'wrap', 'backgroundColor': 'white', 'padding': '10px',
                                   'borderRadius': '8px', 'border': '1px solid #eee'}, children=[
                                html.Div(style={'display': 'flex', 'alignItems': 'center'}, children=[html.Div(
                                    style={'width': '14px', 'height': '14px', 'backgroundColor': '#dc3545',
                                           'marginRight': '6px', 'borderRadius': '3px'}), html.Span("C-Shape", style={
                                    'fontWeight': 'bold', 'fontSize': '13px', 'color': '#555'})]),
                                html.Div(style={'display': 'flex', 'alignItems': 'center'}, children=[html.Div(
                                    style={'width': '14px', 'height': '14px', 'backgroundColor': '#fd7e14',
                                           'marginRight': '6px', 'borderRadius': '3px'}), html.Span("A-Shape", style={
                                    'fontWeight': 'bold', 'fontSize': '13px', 'color': '#555'})]),
                                html.Div(style={'display': 'flex', 'alignItems': 'center'}, children=[html.Div(
                                    style={'width': '14px', 'height': '14px', 'backgroundColor': '#28a745',
                                           'marginRight': '6px', 'borderRadius': '3px'}), html.Span("G-Shape", style={
                                    'fontWeight': 'bold', 'fontSize': '13px', 'color': '#555'})]),
                                html.Div(style={'display': 'flex', 'alignItems': 'center'}, children=[html.Div(
                                    style={'width': '14px', 'height': '14px', 'backgroundColor': '#007BFF',
                                           'marginRight': '6px', 'borderRadius': '3px'}), html.Span("E-Shape", style={
                                    'fontWeight': 'bold', 'fontSize': '13px', 'color': '#555'})]),
                                html.Div(style={'display': 'flex', 'alignItems': 'center'}, children=[html.Div(
                                    style={'width': '14px', 'height': '14px', 'backgroundColor': '#6f42c1',
                                           'marginRight': '6px', 'borderRadius': '3px'}), html.Span("D-Shape", style={
                                    'fontWeight': 'bold', 'fontSize': '13px', 'color': '#555'})]),
                            ]),

                        # CAGED Breakdowns
                        html.Div(id='caged-breakdown-container',
                                 style={'marginTop': '20px', 'display': 'flex', 'flexDirection': 'column',
                                        'gap': '20px'})
                    ])
        ]),  # <-- End of Master Tabs

        # --- FORK IN THE ROAD MODAL (Stays outside tabs) ---
        html.Div(id='branch-modal-overlay', style={'display': 'none'}, children=[
            html.Div(style={'backgroundColor': 'white', 'padding': '30px', 'borderRadius': '12px', 'width': '90%',
                            'maxWidth': '650px', 'boxShadow': '0 10px 30px rgba(0,0,0,0.5)', 'position': 'relative'},
                     children=[
                         html.Button("✕", id='close-modal-btn', n_clicks=0,
                                     style={'position': 'absolute', 'top': '15px', 'right': '15px', 'border': 'none',
                                            'background': 'none', 'fontSize': '24px', 'cursor': 'pointer',
                                            'color': '#888'}),
                         html.H3("The Fork in the Road",
                                 style={'marginTop': '0', 'color': '#2c3e50', 'borderBottom': '2px solid #eee',
                                        'paddingBottom': '10px'}),
                         html.P(id='modal-context-text',
                                style={'fontSize': '16px', 'color': '#555', 'marginBottom': '20px',
                                       'fontWeight': 'bold'}),
                         html.Div(id='modal-branch-container',
                                  style={'display': 'flex', 'flexDirection': 'column', 'gap': '15px'})
                     ])
        ])
    ])


# --- STATE MANAGEMENT CALLBACKS ---
@app.callback(
    [Output('jam-interval', 'disabled'),
     Output('jam-interval', 'interval'),
     Output('play-button', 'children'),
     Output('play-button', 'style')],
    [Input('play-button', 'n_clicks'),
     Input('bpm-input', 'value')],
    [State('jam-interval', 'disabled')]
)
def toggle_play(n_clicks, bpm, is_disabled):
    trigger = ctx.triggered_id
    bpm = bpm if bpm and bpm > 0 else 85
    interval_ms = int((240 / bpm) * 1000)

    if trigger == 'play-button':
        is_disabled = not is_disabled

    if is_disabled:
        btn_text = "▶ Auto-Play"
        btn_style = {'backgroundColor': '#28a745', 'color': 'white', 'border': 'none', 'borderRadius': '5px',
                     'padding': '10px 20px', 'fontWeight': 'bold', 'cursor': 'pointer', 'fontSize': '14px', 'flex': '1'}
    else:
        btn_text = "⏸ Pause"
        btn_style = {'backgroundColor': '#dc3545', 'color': 'white', 'border': 'none', 'borderRadius': '5px',
                     'padding': '10px 20px', 'fontWeight': 'bold', 'cursor': 'pointer', 'fontSize': '14px', 'flex': '1'}

    return is_disabled, interval_ms, btn_text, btn_style


@app.callback(
    Output('deep-dive-index', 'data'),
    [Input({'type': 'chord-btn', 'index': ALL}, 'n_clicks'),
     Input('preset-dropdown', 'value'),
     Input('custom-progression', 'value'),
     Input('jam-interval', 'n_intervals')],
    [State('deep-dive-index', 'data'),
     State('key-dropdown', 'value')] # <-- Added Master Key State
)
def update_deep_dive_index(btn_clicks, preset, custom_prog, n_intervals, current_idx, selected_key):
    trigger = ctx.triggered_id

    if trigger in ['preset-dropdown', 'custom-progression']:
        return 0

    if trigger == 'jam-interval':
        prog_string = custom_prog if preset == 'custom' else preset
        # prog_list = [c.strip() for c in prog_string.split(',') if c.strip()]
        prog_list = parse_progression_input(prog_string, selected_key)
        if not prog_list: prog_list = ['I']
        return (current_idx + 1) % len(prog_list)

    if trigger and isinstance(trigger, dict) and trigger.get('type') == 'chord-btn':
        if any(clicks and clicks > 0 for clicks in btn_clicks):
            return trigger['index']

    return dash.no_update


@app.callback(
    Output('visual-tracker', 'children'),
    [Input('preset-dropdown', 'value'),
     Input('custom-progression', 'value'),
     Input('deep-dive-index', 'data')]
)
def update_visual_tracker(preset, custom_prog, active_idx):
    prog_string = custom_prog if preset == 'custom' else preset
    prog_list = [chord.strip() for chord in prog_string.split(',') if chord.strip()]
    if not prog_list: prog_list = ['I']

    if active_idx >= len(prog_list) or active_idx < 0:
        active_idx = 0

    tracker_elements = []
    for i, chord in enumerate(prog_list):
        if i == active_idx:
            tracker_elements.append(
                html.Span(f" [ {chord} ] ", style={'color': '#d62728', 'borderBottom': '3px solid #d62728'}))
        else:
            tracker_elements.append(html.Span(f" {chord} ", style={'color': '#888'}))
    return tracker_elements

@app.callback(
    Output('preset-dropdown', 'value', allow_duplicate=True),
    Input('custom-progression', 'value'),
    State('preset-dropdown', 'value'),
    prevent_initial_call=True
)
def auto_switch_to_custom(custom_val, current_preset):
    # If the user types anything and the dropdown isn't already set to 'custom', switch it!
    if custom_val and current_preset != 'custom':
        return 'custom'
    return dash.no_update

@app.callback(
    Output('advice-content', 'children'),
    [Input('deep-dive-index', 'data'),
     Input('key-dropdown', 'value'),
     Input('scale-dropdown', 'value'),
     Input('preset-dropdown', 'value'),
     Input('custom-progression', 'value'),
     Input('heatmap-mode', 'value')]
)
def update_synergy_box(active_idx, selected_key, selected_scale, preset, custom_prog, heatmap_mode):
    target_key = key.Key(selected_key)
    root_pc = pitch.Pitch(selected_key).pitchClass
    mode_key = selected_scale.split(' ')[0]
    scale_pc_set = set([(root_pc + i) % 12 for i in SCALE_INTERVALS[mode_key]])

    prog_string = custom_prog if preset == 'custom' else preset
    # --- INTERCEPTION ---
    prog_list = parse_progression_input(prog_string, selected_key)

    if active_idx >= len(prog_list) or active_idx < 0:
        active_idx = 0

    selected_numeral = prog_list[active_idx]

    try:
        active_chord_obj = roman.RomanNumeral(selected_numeral, target_key)
        active_pcs = [p.pitchClass for p in active_chord_obj.pitches]
        active_root_pc = active_chord_obj.root().pitchClass
        chord_name_display = active_chord_obj.root().name

        c4_chord = chord.Chord([p.name for p in active_chord_obj.pitches])
        c4_chord.closedPosition(forceOctave=4, inPlace=True)
        chord_freqs = [p.frequency for p in c4_chord.pitches]
        chord_tension_score = analyze_voicing(chord_freqs)['total_dissonance']
    except:
        active_chord_obj = None
        active_pcs = []
        active_root_pc = 0
        chord_name_display = "Unknown"
        chord_freqs = []
        chord_tension_score = 0.0

    heatmap_elements = []
    for i, numeral in enumerate(prog_list):
        try:
            temp_chord = roman.RomanNumeral(numeral, target_key)
            temp_pcs = set([p.pitchClass for p in temp_chord.pitches])
            temp_clashes = temp_pcs - scale_pc_set
            is_safe = len(temp_clashes) == 0

            if is_safe:
                tip = f"The {numeral} chord fits perfectly into your {selected_scale} scale."
            else:
                clash_names = [STANDARD_PITCHES[pc] for pc in temp_clashes]
                tip = f"WARNING: The {numeral} chord uses notes ({', '.join(clash_names)}) that clash with your scale."

            thermal_bg = None
            if heatmap_mode == 'acoustic':
                c4_temp = chord.Chord([p.name for p in temp_chord.pitches])
                c4_temp.closedPosition(forceOctave=4, inPlace=True)
                temp_freqs = [p.frequency for p in c4_temp.pitches]
                temp_tension = analyze_voicing(temp_freqs)['total_dissonance']
                thermal_bg = get_thermal_color(temp_tension, is_chord=True)
                tip += f" | Acoustic Friction: {temp_tension:.2f}"
            elif heatmap_mode == 'functional':
                temp_tension = get_functional_tension(temp_chord, target_key)
                thermal_bg = get_thermal_color(temp_tension, is_chord=True)
                tip += f" | Functional Tension: {temp_tension:.2f}"

            heatmap_elements.append(make_heatmap_button(numeral, is_safe, i, i == active_idx, tip, thermal_bg))
        except:
            heatmap_elements.append(html.Span(numeral))

    heatmap_elements.append(html.Button(
        "➕ Next Chord", id='open-modal-btn', n_clicks=0,
        style={'backgroundColor': '#2c3e50', 'color': 'white', 'padding': '6px 12px',
               'borderRadius': '6px', 'fontWeight': 'bold', 'border': 'none',
               'cursor': 'pointer', 'marginLeft': '10px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.2)'}
    ))

    def create_hybrid_pill(note_name, bg_color, tip, pc):
        if heatmap_mode == 'off' or not chord_freqs:
            return make_note_pill(note_name, bg_color, tip)

        if heatmap_mode == 'acoustic':
            melody_pitch = pitch.Pitch(note_name)
            melody_pitch.octave = 5
            val = analyze_voicing(chord_freqs, melody_pitch.frequency)['melody_friction']
            lbl = "Acoustic Friction"
        elif heatmap_mode == 'functional':
            val = get_note_functional_gravity(pc, target_key)
            lbl = "Functional Gravity"

        dynamic_bg = get_thermal_color(val, is_chord=False)
        pill_text = f"{note_name} ({val:.2f})"
        enhanced_tip = f"{tip} | {lbl}: {val:.2f}"

        return make_note_pill(pill_text, dynamic_bg, enhanced_tip)

    scale_pills = []
    for i in SCALE_INTERVALS[mode_key]:
        pc = (root_pc + i) % 12
        note_name = STANDARD_PITCHES[pc]
        if pc == root_pc:
            color, tip = COLOR_ROOT, "MASTER KEY ROOT"
        else:
            color, tip = COLOR_SCALE, "DIATONIC: Safe scale tone."
        scale_pills.append(create_hybrid_pill(note_name, color, tip, pc))

    chord_pills = []
    if active_chord_obj:
        for p in active_chord_obj.pitches:
            pc = p.pitchClass
            note_name = STANDARD_PITCHES[pc]
            if pc not in scale_pc_set:
                color, tip = COLOR_TENSION, "TENSION: Out of scale!"
            elif pc == active_root_pc:
                color, tip = COLOR_ROOT, "CHORD ROOT"
            else:
                color, tip = COLOR_CHORD, "CHORD TONE"
            chord_pills.append(create_hybrid_pill(note_name, color, tip, pc))

    clashing_pcs = set(active_pcs) - scale_pc_set if active_chord_obj else set()

    if not clashing_pcs:
        synergy_text = html.Div([
            html.Span("🟢 Safe: ", style={'fontWeight': 'bold'}),
            "All notes fit perfectly into your active scale."
        ])
        status_bg, status_color = '#d4edda', '#155724'
    else:
        clashing_names = [STANDARD_PITCHES[pc] for pc in clashing_pcs]
        advice_elements = []

        # Context-Aware Theory Checks
        is_major_or_dom = active_chord_obj and any(
            x in active_chord_obj.commonName.lower() for x in ['major', 'dominant', 'augmented'])
        is_minor_scale = mode_key in ['Minorpentatonic', 'Minorblues', 'Aeolian', 'Dorian', 'Phrygian', 'Locrian']

        leading_tone_pc = (root_pc - 1) % 12
        has_leading_tone = leading_tone_pc in clashing_pcs

        anchor_pcs = set(active_pcs).intersection(scale_pc_set)
        anchor_names = [STANDARD_PITCHES[pc] for pc in anchor_pcs]

        # 1. The Blues Exception vs. Standard Clash
        if is_minor_scale and is_major_or_dom:
            status_bg, status_color = '#fff3cd', '#856404'  # Orange Warning
            advice_elements.append(html.Div([
                html.Span("🟠 Blues Rub: ", style={'fontWeight': 'bold'}),
                f"The note(s) ({', '.join(clashing_names)}) clash with your minor scale. Lean into this tension! Bend your scale notes to match the chord, or use them as gritty passing tones."
            ], style={'marginBottom': '10px'}))
        else:
            status_bg, status_color = '#f8d7da', '#721c24'  # Red Danger
            advice_elements.append(html.Div([
                html.Span("🔴 Clash: ", style={'fontWeight': 'bold'}),
                f"Watch out for the note(s) ({', '.join(clashing_names)}). They step outside your scale."
            ], style={'marginBottom': '10px'}))

        # 2. The Leading Tone Detector
        if has_leading_tone:
            lt_name = STANDARD_PITCHES[leading_tone_pc]
            advice_elements.append(html.Div([
                html.Span("🧲 Leading Tone: ", style={'fontWeight': 'bold'}),
                f"This chord introduces a {lt_name}. This creates a massive gravitational pull back to your {STANDARD_PITCHES[root_pc]} root note."
            ], style={'marginBottom': '10px'}))

        # 3. The Common Tone Anchor
        if anchor_names:
            advice_elements.append(html.Div([
                html.Span("🟢 Safe Anchors: ", style={'fontWeight': 'bold'}),
                f"The note(s) ({', '.join(anchor_names)}) exist in both the chord and your scale. Camp out on these to safely ride out the chord change!"
            ]))

        synergy_text = html.Div(advice_elements)

    # --- UPDATED: 5-Stop Gradient Legend ---
    tension_display = None
    dissonance_legend = None
    if heatmap_mode != 'off' and active_chord_obj:
        if heatmap_mode == 'acoustic':
            val = chord_tension_score
            lbl = "Acoustic Chord Tension"
        else:
            val = get_functional_tension(active_chord_obj, target_key)
            lbl = "Functional Chord Tension"

        tension_display = html.Div(f"{lbl}: {val:.2f}",
                                   style={'fontWeight': 'bold', 'color': '#d62728', 'marginBottom': '5px',
                                          'fontSize': '14px'})
        dissonance_legend = html.Div([
            html.Span("Friction Key: ",
                      style={'fontWeight': 'bold', 'fontSize': '12px', 'marginRight': '8px', 'color': '#555'}),
            html.Span("0.0 (Smooth)", style={'fontSize': '11px', 'color': '#555', 'marginRight': '5px'}),
            html.Div(style={
                'width': '150px', 'height': '12px', 'borderRadius': '6px',
                'background': 'linear-gradient(to right, rgb(13, 8, 135), rgb(126, 3, 168), rgb(204, 71, 120), rgb(248, 149, 64), rgb(240, 249, 33))',
                'display': 'inline-block', 'marginRight': '5px'
            }),
            html.Span("1.5+ (Harsh)", style={'fontSize': '11px', 'color': '#555'})
        ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '15px', 'paddingBottom': '10px',
                  'borderBottom': '1px solid #ccc'})

    return html.Div([
        html.H3("Synergy Analysis",
                style={'marginTop': '0', 'color': '#34495e', 'fontSize': '20px', 'borderBottom': '2px solid #eee',
                       'paddingBottom': '10px'}),
        tension_display,
        dissonance_legend,
        html.Div("Progression Timeline (Click a chord to inspect):",
                 style={'fontWeight': 'bold', 'marginBottom': '8px', 'fontSize': '14px', 'color': '#555'}),
        html.Div(heatmap_elements, style={'marginBottom': '20px'}),
        html.Div(f"Deep Dive: The {selected_numeral} Chord",
                 style={'fontWeight': 'bold', 'marginBottom': '8px', 'fontSize': '14px', 'color': '#555'}),

        html.Div(style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '8px', 'flexWrap': 'wrap'},
                 children=[
                     html.Span(f"{selected_scale}: ",
                               style={'fontSize': '13px', 'width': '95px', 'fontWeight': 'bold', 'color': '#666'}),
                     html.Div(scale_pills, style={'display': 'flex', 'flexWrap': 'wrap'})
                 ]),

        html.Div(style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '15px', 'flexWrap': 'wrap'},
                 children=[
                     html.Span(f"{chord_name_display} Chord: ",
                               style={'fontSize': '13px', 'width': '95px', 'fontWeight': 'bold', 'color': '#666'}),
                     html.Div(chord_pills, style={'display': 'flex', 'flexWrap': 'wrap'})
                 ]),

        html.Div(synergy_text,
                 style={'color': status_color, 'backgroundColor': status_bg, 'padding': '12px', 'borderRadius': '8px',
                        'fontSize': '14px', 'border': f'1px solid {status_color}'})
    ])


@app.callback(
    [Output('fretboard-image', 'src'),
     Output('progression-grid-container', 'children'),
     Output('lead-grid-container', 'children')],
    [Input('tuning-dropdown', 'value'),
     Input('key-dropdown', 'value'),
     Input('scale-dropdown', 'value'),
     Input('engine-mode-toggle', 'value'),
     Input('deep-dive-index', 'data'),
     Input('heatmap-mode', 'value'),
     Input('capo-dropdown', 'value'),
     Input('label-dropdown', 'value')],
    [State('preset-dropdown', 'value'),
     State('custom-progression', 'value')]
)
def update_dashboard(selected_tuning, selected_key, selected_scale, engine_mode, active_idx, heatmap_mode, capo_fret, label_mode, preset, custom_prog):
    target_key = key.Key(selected_key)

    prog_string = custom_prog if preset == 'custom' else preset
    # --- INTERCEPTION ---
    prog_list = parse_progression_input(prog_string, selected_key)

    if active_idx >= len(prog_list) or active_idx < 0:
        active_idx = 0

    selected_numeral = prog_list[active_idx]

    try:
        active_chord_obj = roman.RomanNumeral(selected_numeral, target_key)
        active_pcs = [p.pitchClass for p in active_chord_obj.pitches]
        active_root_pc = active_chord_obj.root().pitchClass

        c4_chord = chord.Chord([p.name for p in active_chord_obj.pitches])
        c4_chord.closedPosition(forceOctave=4, inPlace=True)
        chord_freqs = [p.frequency for p in c4_chord.pitches]
    except:
        active_pcs = []
        active_root_pc = 0
        chord_freqs = []

    matrix = generate_fretboard_matrix(TUNINGS_PITCHES[selected_tuning])
    root_pc = pitch.Pitch(selected_key).pitchClass
    mode_key = selected_scale.split(' ')[0]
    scale_pc_set = set([(root_pc + i) % 12 for i in SCALE_INTERVALS[mode_key]])
    tuning_notes = TUNINGS_FB[selected_tuning]

    active_heatmap = heatmap_mode

    # 3. PASS THE VARIABLE HERE
    roadmap_svg = generate_master_roadmap_svg(scale_pc_set, matrix, active_root_pc, active_pcs, tuning_notes,
                                              active_heatmap, chord_freqs, target_key, label_mode)
    fb_src = f"data:image/svg+xml;base64,{base64.b64encode(roadmap_svg.encode('utf-8')).decode('utf-8')}"

    grid_cols_rhythm = []
    grid_cols_lead = []
    previous_lazy_shape = None

    for idx, numeral in enumerate(prog_list):
        try:
            chord_obj = roman.RomanNumeral(numeral, target_key)
        except:
            chord_obj = roman.RomanNumeral('I', target_key)

        transposed_chord_obj = chord_obj.transpose(-capo_fret) if capo_fret else chord_obj

        target_pcs = [p.pitchClass for p in transposed_chord_obj.pitches]
        root_pc_chord = transposed_chord_obj.root().pitchClass
        bass_pc_chord = transposed_chord_obj.bass().pitchClass

        next_numeral = prog_list[(idx + 1) % len(prog_list)]
        try:
            next_chord_obj = roman.RomanNumeral(next_numeral, target_key)
        except:
            next_chord_obj = roman.RomanNumeral('I', target_key)

        next_transposed = next_chord_obj.transpose(-capo_fret) if capo_fret else next_chord_obj
        common_pcs = set(target_pcs).intersection(set([p.pitchClass for p in next_transposed.pitches]))

        c_name = transposed_chord_obj.commonName
        if c_name in ['major triad', 'major']:
            clean_quality = 'Major'
        elif c_name in ['minor triad', 'minor']:
            clean_quality = 'Minor'
        elif c_name == 'dominant seventh':
            clean_quality = '7'
        elif c_name == 'minor seventh':
            clean_quality = 'm7'
        elif c_name == 'major seventh':
            clean_quality = 'maj7'
        elif 'augmented' in c_name:
            clean_quality = 'Augmented'
        elif 'diminished' in c_name:
            clean_quality = 'Diminished'
        else:
            clean_quality = c_name.title().replace(' Triad', '')

        root_name = STANDARD_PITCHES[root_pc_chord]
        bass_name = STANDARD_PITCHES[bass_pc_chord]

        if root_pc_chord != bass_pc_chord:
            dict_key = f"{root_name} {clean_quality} / {bass_name}"
        else:
            dict_key = f"{root_name} {clean_quality}"

        absolute_root_name = STANDARD_PITCHES[chord_obj.root().pitchClass]
        if capo_fret and capo_fret > 0:
            row_title = html.Div([
                html.Span(f"{numeral} ({absolute_root_name})",
                          style={'fontSize': '13px', 'color': '#666', 'fontWeight': 'normal'}),
                html.Br(),
                html.Span(f"Shape: {dict_key}", style={'fontSize': '16px', 'color': '#2c3e50'})
            ], style={'textAlign': 'center', 'lineHeight': '1.2'})
        else:
            row_title = html.Div(f"{numeral} ({dict_key})",
                                 style={'fontWeight': 'bold', 'fontSize': '16px', 'textAlign': 'center'})

        seen_shapes = set()

        raw_shapes = find_voicings(matrix, target_pcs, bass_pc=bass_pc_chord)
        curated_shapes = select_display_chords(raw_shapes)

        lazy_shape = None
        if previous_lazy_shape is None:
            lazy_shape = curated_shapes[0] if curated_shapes else None
        else:
            best_dist = float('inf')
            for shape in raw_shapes:
                if len([f for f in shape if f != 'X']) >= 3:
                    dist = calculate_lazy_distance(previous_lazy_shape, shape)
                    if dist < best_dist:
                        best_dist = dist
                        lazy_shape = shape
            if not lazy_shape and raw_shapes: lazy_shape = raw_shapes[0]
        previous_lazy_shape = lazy_shape

        col_elements_rhythm = [html.Div(row_title, style={'marginBottom': '10px', 'height': '40px', 'display': 'flex',
                                                          'alignItems': 'center', 'justifyContent': 'center'})]
        col_elements_lead = [html.Div(row_title, style={'marginBottom': '10px', 'height': '40px', 'display': 'flex',
                                                        'alignItems': 'center', 'justifyContent': 'center'})]

        shapes_to_render = []
        standard_shape = STANDARD_SHAPES.get((selected_tuning, dict_key), None)
        movable_quality = 'Major' if clean_quality in ['Major', '7', 'maj7'] else 'Minor' if clean_quality in ['Minor',
                                                                                                               'm7'] else None
        supports_caged = selected_tuning in MOVABLE_TEMPLATES

        if not standard_shape and supports_caged and movable_quality:
            movables = generate_movable_shapes(selected_tuning, root_pc_chord, movable_quality, matrix)
            if movables: standard_shape = movables[0][1]

        if standard_shape:
            shapes_to_render.append(("Standard", standard_shape, '#007BFF', '#e6f2ff'))
            seen_shapes.add(str(standard_shape))
        elif curated_shapes:
            shapes_to_render.append(("Algorithmic 1", curated_shapes[0], '#17a2b8', '#e0f7fa'))
            seen_shapes.add(str(curated_shapes[0]))

        if engine_mode == 'movable' and supports_caged and movable_quality:
            movable_shapes = generate_movable_shapes(selected_tuning, root_pc_chord, movable_quality, matrix)
            for name, shape in movable_shapes:
                if str(shape) not in seen_shapes:
                    shapes_to_render.append((name, shape, '#6f42c1', 'white'))
                    seen_shapes.add(str(shape))
        else:
            labels = ["Alt 1", "Alt 2", "Alt 3", "Alt 4", "Alt 5", "Alt 6"]
            label_idx = 0
            for shape in curated_shapes:
                if str(shape) not in seen_shapes:
                    title = labels[label_idx] if label_idx < len(labels) else f"Extra"
                    shapes_to_render.append((title, shape, '#ddd', 'white'))
                    seen_shapes.add(str(shape))
                    label_idx += 1

        is_active = (idx == active_idx)
        cell_heatmap = heatmap_mode if is_active else 'off'

        for title, shape, border_col, bg_col in shapes_to_render:
            rhythm_svg = generate_chord_box_svg(shape, title, matrix, root_pc_chord, target_pcs, scale_pc_set,
                                                cell_heatmap, chord_freqs, target_key, common_pcs)
            encoded_rhythm = base64.b64encode(rhythm_svg.encode('utf-8')).decode('utf-8')
            col_elements_rhythm.append(html.Img(src=f"data:image/svg+xml;base64,{encoded_rhythm}",
                                                style={'border': f'2px solid {border_col}', 'borderRadius': '8px',
                                                       'backgroundColor': bg_col}))

            lead_svg = generate_overlay_svg(shape, chord_obj, scale_pc_set, matrix, title, cell_heatmap,
                                            chord_freqs, target_key, common_pcs)
            encoded_lead = base64.b64encode(lead_svg.encode('utf-8')).decode('utf-8')
            col_elements_lead.append(html.Img(src=f"data:image/svg+xml;base64,{encoded_lead}",
                                              style={'border': f'2px solid {border_col}', 'borderRadius': '8px',
                                                     'backgroundColor': bg_col}))

        grid_cols_rhythm.append(html.Div(style={
            'display': 'flex', 'flexDirection': 'column', 'alignItems': 'center', 'gap': '15px', 'padding': '15px',
            'borderRadius': '10px',
            'backgroundColor': '#ffe6e6' if is_active else 'white',
            'border': '3px solid #d62728' if is_active else '1px solid #eee',
            'minWidth': '180px'
        }, children=col_elements_rhythm))

        grid_cols_lead.append(html.Div(style={
            'display': 'flex', 'flexDirection': 'column', 'alignItems': 'center', 'gap': '15px', 'padding': '15px',
            'borderRadius': '10px',
            'backgroundColor': 'white', 'border': '1px solid #eee',
            'minWidth': '210px'
        }, children=col_elements_lead))

    return fb_src, grid_cols_rhythm, grid_cols_lead


@app.callback(
    [Output('custom-input-advice', 'children'),
     Output('custom-input-advice', 'style')],
    [Input('preset-dropdown', 'value'),
     Input('key-dropdown', 'value'),
     Input('scale-dropdown', 'value')]
)
def update_custom_advice(preset, current_key, current_scale):
    if preset != 'custom':
        return None, {'display': 'none'}

    formatting_guide = html.Div([
        html.P(html.Strong("Format Guide (Powered by Music21):")),
        html.Ul([
            html.Li(html.Span(["Basic: ", html.Span("Capital for Major (I, V), lowercase for minor (ii, vi)",
                                                    style={'fontWeight': 'normal'})])),
            html.Li(html.Span(["Accidentals: ", html.Span("Use 'b' or '#' before the numeral (e.g., bVII, #iv)",
                                                          style={'fontWeight': 'normal'})])),
            html.Li(html.Span(["Extensions: ",
                               html.Span("Add 7, 9, 11, 13 (e.g., V7, ii9, Imaj7)", style={'fontWeight': 'normal'})])),
            html.Li(html.Span(["Dim & Half-Dim: ",
                               html.Span("Add 'o' or 'ø7' (e.g., viio, viiø7)", style={'fontWeight': 'normal'})])),
            html.Li(html.Span(["Augmented: ", html.Span("Add '+' (e.g., V+, bIII+)", style={'fontWeight': 'normal'})])),
            html.Li(html.Span(["Inversions: ", html.Span("Add '6' or '64' (e.g., I6 for 1st inversion, I64 for 2nd)",
                                                         style={'fontWeight': 'normal'})])),
        ], style={'marginTop': '5px', 'marginBottom': '15px', 'fontSize': '13px'})
    ])

    diatonic_chords_list = get_diatonic_chords(current_key, current_scale)
    if diatonic_chords_list:
        pills_section = html.Div([
            html.Span("Recommended Diatonic Chords:",
                      style={'fontWeight': 'bold', 'marginRight': '10px', 'width': '220px', 'display': 'inline-block'}),
            html.Div(
                [make_text_pill(chord, COLOR_SCALE, f"Safe: Built strictly from notes of the {current_scale} scale") for
                 chord in
                 diatonic_chords_list],
                style={'display': 'inline-flex', 'flexWrap': 'wrap', 'gap': '5px'})
        ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '10px'})
    else:
        pills_section = html.Div([
            html.P("Recommended standard chords aren't standardly defined for this scale type.",
                   style={'marginBottom': '10px'})
        ])

    scale_type = current_scale.split(' ')[0]
    borrowed_chords_list = []

    if scale_type in ['Ionian', 'Mixolydian', 'Lydian', 'Majorpentatonic']:
        borrowed_chords_list = ['bIII', 'iv', 'v', 'bVI', 'bVII']
        borrowed_desc = "Borrowed from Parallel Minor: Adds unexpected color, darkness, and cinematic tension."
    elif scale_type in ['Aeolian', 'Dorian', 'Phrygian', 'Locrian', 'Minorpentatonic']:
        borrowed_chords_list = ['I', 'IV', 'V']
        borrowed_desc = "Borrowed from Parallel Major: A major 'I' or 'V' in a minor key creates a powerful, dramatic resolution."

    borrowed_section = None
    if borrowed_chords_list:
        borrowed_section = html.Div([
            html.Span("Common Borrowed Chords:",
                      style={'fontWeight': 'bold', 'marginRight': '10px', 'width': '220px', 'display': 'inline-block'}),
            html.Div([make_text_pill(chord, '#fd7e14', borrowed_desc) for chord in borrowed_chords_list],
                     style={'display': 'inline-flex', 'flexWrap': 'wrap', 'gap': '5px'})
        ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '15px'})

    description = html.Div([
        html.P(html.Span(["Diatonic chords are the standard, safe triads built entirely from your selected ",
                          html.Strong(current_scale),
                          " scale. Borrowed chords reach slightly outside the scale to add emotion without fully changing the key."],
                         style={'fontSize': '13px', 'fontStyle': 'italic'}))
    ])

    content = html.Div([
        html.H4("💡 Custom Progression Advice", style={'marginTop': '0', 'color': '#856404'}),
        formatting_guide,
        pills_section,
        borrowed_section,
        description
    ])

    box_style = {
        'marginTop': '15px',
        'backgroundColor': '#fff3cd',
        'border': '1px solid #ffeeba',
        'color': '#856404',
        'padding': '15px',
        'borderRadius': '8px',
        'display': 'block',
    }

    return content, box_style


@app.callback(
    [Output('branch-modal-overlay', 'style'),
     Output('modal-context-text', 'children'),
     Output('modal-branch-container', 'children'),
     Output('custom-progression', 'value'),
     Output('preset-dropdown', 'value')],
    [Input('open-modal-btn', 'n_clicks'),
     Input('close-modal-btn', 'n_clicks'),
     Input({'type': 'branch-btn', 'chord': ALL}, 'n_clicks')],
    [State('branch-modal-overlay', 'style'),
     State('custom-progression', 'value'),
     State('preset-dropdown', 'value'),
     State('key-dropdown', 'value'),
     State('scale-dropdown', 'value')],
    prevent_initial_call=True
)
def toggle_modal(open_clicks, close_clicks, branch_clicks, current_style, current_prog, current_preset, current_key,
                 current_scale):
    ctx_trigger = ctx.triggered_id

    hidden_style = {'display': 'none'}
    flex_style = {'display': 'flex', 'position': 'fixed', 'top': 0, 'left': 0, 'width': '100%', 'height': '100%',
                  'backgroundColor': 'rgba(0,0,0,0.8)', 'zIndex': 1000, 'justifyContent': 'center',
                  'alignItems': 'center'}

    if not ctx_trigger:
        return dash.no_update

    # --- 1. DETERMINE INPUT TYPE AND TRANSLATE ---
    import re
    active_prog_string = current_prog if current_preset == 'custom' else current_preset
    raw_chords = [c.strip() for c in active_prog_string.split(',') if c.strip()]

    # Detect if the user is typing in literal letters (A-G)
    is_literal = False
    if raw_chords and re.match(r'^[A-G]', raw_chords[-1], re.IGNORECASE):
        is_literal = True

    # Translate to clean Roman Numerals for the Brain to evaluate
    prog_list = parse_progression_input(active_prog_string, current_key)
    if not prog_list:
        prog_list = ['I']

    last_chord = prog_list[-1]
    prev_chord = prog_list[-2] if len(prog_list) > 1 else None

    # --- 2. ACTION: User clicked a branch button ---
    if isinstance(ctx_trigger, dict) and ctx_trigger.get('type') == 'branch-btn':
        clicked_rn = ctx_trigger.get('chord')

        # Reverse-translate the numeral if the user originally typed literal letters
        if is_literal:
            append_chord = roman_to_literal(clicked_rn, current_key)
        else:
            append_chord = clicked_rn

        updated_prog = active_prog_string + ", " + append_chord if active_prog_string else append_chord
        return hidden_style, "", [], updated_prog, 'custom'

    # --- 3. ACTION: User opened the modal ---
    if ctx_trigger == 'open-modal-btn' and open_clicks and open_clicks > 0:
        context_text = f"You are currently resting on the {last_chord} chord. Where do you want to take the progression next?"

        options = []
        if last_chord in ['I', 'i']:
            options = [
                ('🟢 Resolve & Flow', 'IV', 'Moves the story forward gracefully. A highly stable stepping stone.'),
                ('🟠 Build Tension', 'V',
                 'Creates a strong, driving pull back to home. Essential for forward momentum.'),
                ('🔴 Jam Blueprint', 'bVII',
                 'A staple for extended, floating improvisational jams and sweeping acoustic arrangements.')
            ]
        elif last_chord in ['IV', 'iv']:
            options = [
                ('🟢 Return Home', 'I', 'The classic "Amen" cadence. Sounds deeply resolved and final.'),
                ('🟠 Push Higher', 'V', 'Climbs the ladder to peak tension before returning home.'),
                ('🔴 Melancholy Shift', 'iv',
                 'The famous "minor 4" borrowed chord. Instant acoustic heartbreak and nostalgia.')
            ]
        elif last_chord in ['V', 'V7', 'v']:
            options = [
                ('🟢 Perfect Resolution', 'I', 'The most satisfying release in western music.'),
                ('🟠 Deceptive Cadence', 'vi', 'Fools the ear! Pulls to the relative minor instead of home.'),
                ('🔴 Blues Crunch', 'IV7', 'Slides down a whole step for a dirty, cross-harp blues turnaround.')
            ]
        elif last_chord in ['vi', 'VI']:
            options = [
                ('🟢 Brighten Up', 'IV', 'Steps out of the minor feel into an uplifting major chord.'),
                ('🟠 Turnaround', 'V', 'Prepares the ear to jump all the way back to the I chord.'),
                ('🔴 Chromatic Descent', 'III7',
                 'Creates intense pull downwards. Very sophisticated theory application.')
            ]
        else:
            options = [
                ('🟢 Safe Return', 'I', 'Bring it back to the tonal center.'),
                ('🟠 Standard Pivot', 'IV', 'Move to the subdominant to keep the progression moving.'),
                ('🔴 Dark Turn', 'vi', 'Pivot into the relative minor for an emotional shift.')
            ]

        if len(prog_list) >= 2:
            if prev_chord in ['ii', 'II'] and last_chord in ['V', 'V7']:
                opt4 = ('🔵 Pattern: Jazz Finish', 'I', 'Resolves the classic 2-5-1 turnaround.')
            elif prev_chord in ['I', 'i'] and last_chord in ['V', 'v']:
                opt4 = ('🔵 Pattern: Pop Axis', 'vi', 'Completes the classic 4-chord progression arc.')
            elif prev_chord in ['IV', 'iv'] and last_chord in ['I', 'i']:
                opt4 = ('🔵 Pattern: Plagal', 'V', 'Prepares the next phrase after a soft "Amen" return.')
            elif prev_chord in ['vi', 'VI'] and last_chord in ['IV', 'iv']:
                opt4 = ('🔵 Pattern: Modern Rock', 'I', 'The most common punk/rock resolution.')
            else:
                opt4 = ('🔵 Pattern: Continuation', 'ii', 'Keeps the sequence moving through the circle of fifths.')
        else:
            opt4 = ('🔵 Pattern: Momentum', 'ii', 'A fantastic second chord to establish motion.')
        options.append(opt4)

        mode = current_scale.split(' ')[0]
        if mode == 'Mixolydian':
            opt5 = ('🟣 Mode Filter (Mixolydian)', 'v', 'The minor 5th chord is the absolute signature of Mixolydian.')
        elif mode == 'Dorian':
            opt5 = ('🟣 Mode Filter (Dorian)', 'IV',
                    'A major 4th chord beautifully highlights the bright Dorian 6th note.')
        elif mode == 'Aeolian':
            opt5 = ('🟣 Mode Filter (Aeolian)', 'VI', 'A lush, dramatic major chord native to the natural minor scale.')
        elif mode == 'Phrygian':
            opt5 = ('🟣 Mode Filter (Phrygian)', 'II',
                    'The flat-2 major chord gives that unmistakable dark, Spanish flavor.')
        elif mode == 'Lydian':
            opt5 = ('🟣 Mode Filter (Lydian)', 'II',
                    'A major 2nd chord highlights the sharp 4th for a floating, dream-like quality.')
        else:
            opt5 = ('🟣 Mode Filter (Diatonic)', 'iii',
                    'A safe, melancholic diatonic stepping stone in your major scale.')
        options.append(opt5)

        if last_chord not in ['bVII', 'VII']:
            opt6 = ('🎸 Genre: Jam Band', 'bVII', 'The ultimate Grateful Dead / Allman Bros mixolydian jam chord.')
        elif last_chord not in ['II']:
            opt6 = ('🎸 Genre: Jam Band', 'II',
                    'A major 2nd chord. Gives a bright, exploratory country-jam vibe (Think Phish/Dead).')
        else:
            opt6 = ('🎸 Genre: Jam Band', 'IV', 'Settle into a long, floating subdominant groove.')
        options.append(opt6)

        branch_buttons = []
        for label, chord, desc in options:
            if '🟢' in label:
                border_color, bg_color = '#28a745', '#e8f5e9'
            elif '🟠' in label:
                border_color, bg_color = '#fd7e14', '#fff3cd'
            elif '🔴' in label:
                border_color, bg_color = '#dc3545', '#f8d7da'
            elif '🔵' in label:
                border_color, bg_color = '#007bff', '#e6f2ff'
            elif '🟣' in label:
                border_color, bg_color = '#6f42c1', '#f3e8fc'
            else:
                border_color, bg_color = '#17a2b8', '#e0f7fa'

            branch_buttons.append(html.Div([
                html.Button(f"{label}: {chord}", id={'type': 'branch-btn', 'chord': chord}, n_clicks=0,
                            style={'minWidth': '180px', 'padding': '12px', 'fontSize': '14px', 'fontWeight': 'bold',
                                   'backgroundColor': 'white', 'border': f'2px solid {border_color}',
                                   'borderRadius': '8px', 'cursor': 'pointer', 'color': '#333', 'textAlign': 'left'}),
                html.Div(desc, style={'flex': '1', 'marginLeft': '15px', 'fontSize': '14px', 'color': '#555',
                                      'display': 'flex', 'alignItems': 'center'})
            ], style={'display': 'flex', 'alignItems': 'stretch', 'backgroundColor': bg_color, 'padding': '10px',
                      'borderRadius': '8px', 'border': f'1px solid {border_color}'}))

        return flex_style, context_text, branch_buttons, dash.no_update, dash.no_update

    # --- 4. ACTION: User closed the modal ---
    if ctx_trigger == 'close-modal-btn':
        return hidden_style, dash.no_update, dash.no_update, dash.no_update, dash.no_update

    return dash.no_update


# --- TAB 2 CALLBACKS ---

# 1. Manage Dynamic Rows
@app.callback(
    Output('arp-rows-container', 'children'),
    [Input('add-arp-btn', 'n_clicks'),
     Input({'type': 'remove-arp-btn', 'index': ALL}, 'n_clicks')],
    [State('arp-rows-container', 'children')]
)
def manage_arp_rows(add_clicks, remove_clicks, current_children):
    ctx_trigger = ctx.triggered_id

    if not current_children and add_clicks == 0:
        # Default starting row
        ctx_trigger = 'add-arp-btn'

    if ctx_trigger == 'add-arp-btn' or (not current_children and add_clicks == 0):
        new_idx = len(current_children) if current_children else 0
        new_row = html.Div(
            id={'type': 'arp-row', 'index': new_idx},
            style={'display': 'flex', 'gap': '10px', 'marginBottom': '10px', 'alignItems': 'flex-end'},
            children=[
                html.Div(style={'flex': '1'}, children=[
                    html.Label("Root Note:" if new_idx == 0 else ""),
                    dcc.Dropdown(id={'type': 'arp-root', 'index': new_idx},
                                 options=[{'label': p, 'value': i} for i, p in enumerate(STANDARD_PITCHES)], value=7,
                                 clearable=False)  # Default G
                ]),
                html.Div(style={'flex': '1.5'}, children=[
                    html.Label("Arpeggio Type:" if new_idx == 0 else ""),
                    dcc.Dropdown(id={'type': 'arp-type', 'index': new_idx},
                                 options=[{'label': k, 'value': k} for k in ARPEGGIO_TYPES.keys()], value='Major Triad',
                                 clearable=False)
                ]),
                html.Div(style={'flex': '1'}, children=[
                    html.Label("Color:" if new_idx == 0 else ""),
                    dcc.Dropdown(id={'type': 'arp-color', 'index': new_idx}, options=ARP_COLORS,
                                 value=ARP_COLORS[new_idx % len(ARP_COLORS)]['value'], clearable=False)
                ]),
                html.Button("❌", id={'type': 'remove-arp-btn', 'index': new_idx}, n_clicks=0,
                            style={'height': '36px', 'backgroundColor': '#f8d7da', 'border': '1px solid #f5c6cb',
                                   'borderRadius': '4px', 'cursor': 'pointer'})
            ]
        )
        current_children.append(new_row)

    elif isinstance(ctx_trigger, dict) and ctx_trigger['type'] == 'remove-arp-btn':
        remove_idx = ctx_trigger['index']
        current_children = [child for child in current_children if child['props']['id']['index'] != remove_idx]

    return current_children


# 2. Render the Master Roadmap & CAGED Vertical Columns
@app.callback(
    [Output('arp-master-svg-container', 'children'),
     Output('caged-breakdown-container', 'children')],
    [Input('tuning-dropdown-tab2', 'value'),
     Input('capo-dropdown-tab2', 'value'),
     Input({'type': 'arp-root', 'index': ALL}, 'value'),
     Input({'type': 'arp-type', 'index': ALL}, 'value'),
     Input({'type': 'arp-color', 'index': ALL}, 'value')]
)
def render_arpeggio_explorer(tuning, capo, roots, types, colors):
    if not roots: return "", ""

    matrix = generate_fretboard_matrix(TUNINGS_PITCHES[tuning])
    tuning_notes = TUNINGS_FB[tuning]
    num_strings = len(matrix)

    # --- 1. Master Overlap Roadmap (Horizontal) ---
    width, height = 1400, 200
    margin_x, margin_y = 40, 30
    fret_spacing = (width - 2 * margin_x) / 20
    string_spacing = (height - 2 * margin_y) / (num_strings - 1) if num_strings > 1 else 0

    pc_color_map = {i: [] for i in range(12)}
    active_arps = []

    for r_val, t_val, c_val in zip(roots, types, colors):
        if r_val is None or t_val is None: continue
        effective_root = (r_val - capo) % 12
        intervals = ARPEGGIO_TYPES[t_val]
        arp_pcs = [(effective_root + i) % 12 for i in intervals]

        active_arps.append(
            {'name': f"{STANDARD_PITCHES[r_val]} {t_val}", 'root': effective_root, 'pcs': arp_pcs, 'color': c_val})

        for pc in arp_pcs:
            if c_val not in pc_color_map[pc]:
                pc_color_map[pc].append(c_val)

    svg = f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg"><defs>'
    for pc, color_list in pc_color_map.items():
        if len(color_list) > 1:
            grad_id = "grad_" + "_".join([c.replace('#', '') for c in color_list])
            svg += f'<linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            chunk = 100 / len(color_list)
            for i, c in enumerate(color_list):
                svg += f'<stop offset="{i * chunk}%" stop-color="{c}" />'
                svg += f'<stop offset="{(i + 1) * chunk}%" stop-color="{c}" />'
            svg += '</linearGradient>'
    svg += '</defs>'

    for i in range(21):
        x = margin_x + i * fret_spacing
        svg += f'<line x1="{x}" y1="{margin_y}" x2="{x}" y2="{height - margin_y}" stroke="#bbb" stroke-width="{4 if i == 0 else 2}"/>'
    for i in range(num_strings):
        y = margin_y + (num_strings - 1 - i) * string_spacing
        svg += f'<line x1="{margin_x}" y1="{y}" x2="{width - margin_x}" y2="{y}" stroke="#888" stroke-width="2"/>'

    for i in [3, 5, 7, 9, 12, 15, 17, 19]:
        # Subtract 1 from the fret number (i - 1) so it aligns perfectly with the correct space
        x_text = margin_x + ((i - 1) * fret_spacing) + (fret_spacing / 2)
        svg += f'<text x="{x_text}" y="{height - 5}" font-family="Arial" font-size="14" fill="#999" text-anchor="middle">{i}</text>'

    for s_idx in range(num_strings):
        y = margin_y + (num_strings - 1 - s_idx) * string_spacing
        for f_idx in range(21):
            if f_idx >= len(matrix[s_idx]): continue
            pc = matrix[s_idx][f_idx]
            colors_for_pc = pc_color_map[pc]
            if colors_for_pc:
                x = margin_x - 20 if f_idx == 0 else margin_x + (f_idx * fret_spacing) - (fret_spacing / 2)
                fill = colors_for_pc[0] if len(colors_for_pc) == 1 else f"url(#grad_" + "_".join(
                    [c.replace('#', '') for c in colors_for_pc]) + ")"
                svg += f'<circle cx="{x}" cy="{y}" r="14" fill="{fill}"/>'
                svg += f'<text x="{x}" y="{y + 4}" font-family="Arial" font-size="12" fill="white" text-anchor="middle" font-weight="bold">{STANDARD_PITCHES[pc]}</text>'

    svg += '</svg>'
    master_img = html.Img(src=f"data:image/svg+xml;base64,{base64.b64encode(svg.encode('utf-8')).decode('utf-8')}")

    # --- 2. Vertical Arpeggio Columns (The CAGED Matrix) ---
    caged_cols = []

    # Mathematical rules for anchoring CAGED shapes on the neck
    caged_anchors = [
        ('E-Shape', 0, 0, 3),  # Anchors on Low E (Root to Root+3 frets)
        ('D-Shape', 2, -1, 2),  # Anchors on D string
        ('C-Shape', 1, -3, 0),  # Anchors on A string
        ('A-Shape', 1, 0, 3),  # Anchors on A string
        ('G-Shape', 0, -3, 0)  # Anchors on Low E
    ]

    for arp in active_arps:
        # --- 1. WIDENED CANVAS FOR PILLS ---
        v_width, v_height = 360, 800  # Widened from 250 to 360 to fit the pills
        m_top, m_bottom = 30, 20
        m_left, m_right = 40, 100  # Adjusted margins
        f_spacing = (v_height - m_top - m_bottom) / 20
        s_spacing = (v_width - m_left - m_right) / (num_strings - 1) if num_strings > 1 else 0

        v_svg = f'<svg width="{v_width}" height="{v_height}" xmlns="http://www.w3.org/2000/svg">'

        # Calculate distinct CAGED brackets
        shapes_found = []
        if tuning == 'Standard Guitar':
            seen_windows = set()
            for shape_name, string_idx, win_start, win_end in caged_anchors:
                root_frets = [f for f, p in enumerate(matrix[string_idx]) if p == arp['root'] and f > 0]
                for rf in root_frets:
                    min_f = max(1, rf + win_start)
                    max_f = min(20, rf + win_end)
                    if min_f > 20: continue
                    win_id = (shape_name, min_f)
                    if win_id not in seen_windows:
                        seen_windows.add(win_id)
                        shapes_found.append((shape_name, min_f, max_f))
            shapes_found.sort(key=lambda x: x[1])

        # Draw the visual CAGED Brackets on the right side
        for shape_name, min_f, max_f in shapes_found:
            y1 = m_top + (min_f - 1) * f_spacing
            y2 = m_top + max_f * f_spacing
            ymid = (y1 + y2) / 2

            shape_color = CAGED_COLORS.get(shape_name, arp["color"])

            v_svg += f'<path d="M {v_width - m_right + 10} {y1} L {v_width - m_right + 20} {y1} L {v_width - m_right + 20} {y2} L {v_width - m_right + 10} {y2}" stroke="{shape_color}" stroke-width="2" fill="none"/>'
            v_svg += f'<text x="{v_width - m_right + 25}" y="{ymid + 4}" font-family="Arial" font-size="12" font-weight="bold" fill="{shape_color}" text-anchor="start">{shape_name}</text>'

        # Draw Strings (Vertical)
        for i in range(num_strings):
            x = m_left + i * s_spacing
            v_svg += f'<line x1="{x}" y1="{m_top}" x2="{x}" y2="{v_height - m_bottom}" stroke="#888" stroke-width="2"/>'

        # Draw Frets (Horizontal) & Fret Labels (Left side)
        for i in range(21):
            y = m_top + i * f_spacing
            stroke_w = 4 if i == 0 else 2
            v_svg += f'<line x1="{m_left}" y1="{y}" x2="{v_width - m_right}" y2="{y}" stroke="#bbb" stroke-width="{stroke_w}"/>'
            if i in [3, 5, 7, 9, 12, 15, 17, 19]:
                v_svg += f'<text x="{m_left - 15}" y="{y - f_spacing / 2 + 4}" font-family="Arial" font-size="12" fill="#999" text-anchor="end">{i}</text>'

        # --- 2. DRAW NOTES AS PILLS ---
        for s_i in range(num_strings):
            for f_i in range(21):
                if f_i >= len(matrix[s_i]): continue
                pc = matrix[s_i][f_i]
                if pc in arp['pcs']:
                    x = m_left + s_i * s_spacing
                    if f_i == 0:
                        y = m_top - 15
                    else:
                        y = m_top + (f_i - 1) * f_spacing + f_spacing / 2

                    is_root = (pc == arp['root'])
                    fill = arp['color'] if not is_root else '#000000'  # Black roots for high visibility

                    # Calculate the specific interval
                    interval_str = SEMITONE_INTERVALS[(pc - arp['root']) % 12]
                    note_str = STANDARD_PITCHES[pc]
                    display_text = f"{note_str} | {interval_str}"

                    # Pill Geometry
                    rect_w = 48  # Wide enough for "G# | b3"
                    rect_h = 22
                    rect_x = x - (rect_w / 2)
                    rect_y = y - (rect_h / 2)

                    # Draw the rounded rectangle and text
                    v_svg += f'<rect x="{rect_x}" y="{rect_y}" width="{rect_w}" height="{rect_h}" rx="11" ry="11" fill="{fill}"/>'
                    v_svg += f'<text x="{x}" y="{y + 4}" font-family="Arial" font-size="11" fill="white" font-weight="bold" text-anchor="middle">{display_text}</text>'

        v_svg += '</svg>'

        # Assemble Column
        col_div = html.Div([
            html.H4(arp['name'], style={'textAlign': 'center', 'color': arp['color'], 'margin': '0 0 15px 0'}),
            html.Img(src=f"data:image/svg+xml;base64,{base64.b64encode(v_svg.encode('utf-8')).decode('utf-8')}",
                     style={'border': '1px solid #eee', 'borderRadius': '8px', 'backgroundColor': '#fcfcfc',
                            'boxShadow': '0 2px 4px rgba(0,0,0,0.05)'})
        ], style={'display': 'flex', 'flexDirection': 'column', 'alignItems': 'center'})

        caged_cols.append(col_div)

    # Wrap the columns in a horizontal Flexbox so they line up left-to-right
    cols_container = html.Div(caged_cols,
                              style={'display': 'flex', 'flexDirection': 'row', 'flexWrap': 'nowrap', 'gap': '30px',
                                     'overflowX': 'auto', 'justifyContent': 'center'})

    return master_img, cols_container

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)