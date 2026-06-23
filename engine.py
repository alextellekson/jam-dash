from music21 import pitch, interval, scale, harmony


class HarmonicaTheoryEngine:
    def __init__(self):
        # Physical Layout: Semitone offsets relative to Hole 1 Blow
        self.layout_offsets = {
            'blow_bend_whole': {10: 34},
            'blow_bend_half': {8: 27, 9: 30, 10: 35},
            'blow': {1: 0, 2: 4, 3: 7, 4: 12, 5: 16, 6: 19, 7: 24, 8: 28, 9: 31, 10: 36},
            'draw': {1: 2, 2: 7, 3: 11, 4: 14, 5: 17, 6: 21, 7: 23, 8: 26, 9: 29, 10: 33},
            'draw_bend_half': {1: 1, 2: 6, 3: 10, 4: 13, 6: 20},
            'draw_bend_whole': {2: 5, 3: 9},
            'draw_bend_1_5': {3: 8}
        }

        # Mapping positions to their modes and pentatonic drop indices (0-indexed)
        # Mapping all 12 positions to their intervals and default modes
        self.positions = {
            1: {'interval': 'P1', 'mode': scale.MajorScale, 'penta_drops': [3, 6]},  # Ionian
            2: {'interval': 'P5', 'mode': scale.MixolydianScale, 'penta_drops': [3, 6]},  # Mixolydian
            3: {'interval': 'M2', 'mode': scale.DorianScale, 'penta_drops': [1, 5]},  # Dorian
            4: {'interval': 'M6', 'mode': scale.MinorScale, 'penta_drops': [1, 5]},  # Aeolian
            5: {'interval': 'M3', 'mode': scale.PhrygianScale, 'penta_drops': [1, 5]},  # Phrygian
            6: {'interval': 'M7', 'mode': scale.LocrianScale, 'penta_drops': [1, 5]},  # Locrian
            7: {'interval': 'A4', 'mode': scale.MajorScale, 'penta_drops': [3, 6]},  # Highly Chromatic (F# on C harp)
            8: {'interval': 'm2', 'mode': scale.MajorScale, 'penta_drops': [3, 6]},  # Highly Chromatic (Db on C harp)
            9: {'interval': 'm6', 'mode': scale.MajorScale, 'penta_drops': [3, 6]},  # Highly Chromatic (Ab on C harp)
            10: {'interval': 'm3', 'mode': scale.MajorScale, 'penta_drops': [3, 6]},  # Highly Chromatic (Eb on C harp)
            11: {'interval': 'm7', 'mode': scale.MajorScale, 'penta_drops': [3, 6]},  # Highly Chromatic (Bb on C harp)
            12: {'interval': 'P4', 'mode': scale.LydianScale, 'penta_drops': [3, 6]}  # Lydian
        }

    def get_harp_for_song(self, song_key_str, position_num):
        position_num = int(position_num)

        song_root = pitch.Pitch(f"{song_key_str}4")
        pos_data = self.positions.get(position_num)
        if not pos_data: return "Unknown"

        interval_str = pos_data['interval']

        # music21 strictly forbids "-P1" (Descending Perfect Unison)
        # If it's 1st position (P1), the harp key IS the song key.
        if interval_str == 'P1':
            harp_root = song_root
        else:
            reverse_interval = f"-{interval_str}"
            harp_root = song_root.transpose(reverse_interval)

        enharmonic_map = {'A#': 'Bb', 'D#': 'Eb', 'G#': 'Ab', 'C#': 'Db'}
        harp_name = harp_root.name
        return enharmonic_map.get(harp_name, harp_name)

    def _get_simple_interval(self, root_pitch, target_pitch):
        intv = interval.Interval(root_pitch, target_pitch)
        simple_name = intv.simpleName
        if simple_name in ['P1', 'P8']: return 'R'
        return simple_name

    def generate_grid_data(self, harp_key_str, position_num, active_chord_str=None):
        position_num = int(position_num)

        harp_root = pitch.Pitch(f"{harp_key_str}4")
        pos_data = self.positions.get(position_num)
        if not pos_data: raise ValueError(f"Unsupported Position: {position_num}")

        playing_root = harp_root.transpose(pos_data['interval'])
        active_scale = pos_data['mode'](playing_root)

        scale_pitch_names = []
        for p in active_scale.pitches:
            if p.name not in scale_pitch_names:
                scale_pitch_names.append(p.name)

        drops = pos_data['penta_drops']
        penta_pitch_names = [name for i, name in enumerate(scale_pitch_names) if i not in drops]

        # --- NEW: Calculate Blue Notes (m3, d5, m7 relative to the playing root) ---
        blue_pitch_names = [
            playing_root.transpose('m3').name,
            playing_root.transpose('d5').name,
            playing_root.transpose('m7').name
        ]

        # --- NEW: Calculate Arpeggio (Root, 3rd, 5th of the active scale) ---
        # active_scale.pitches is ordered, so indices 0, 2, and 4 are the 1, 3, and 5.
        arpeggio_pitch_names = [
            active_scale.pitches[0].name,
            active_scale.pitches[2].name,
            active_scale.pitches[4].name
        ]

        chord_pitch_names = []
        if active_chord_str:
            try:
                chord_obj = harmony.ChordSymbol(active_chord_str)
                chord_pitch_names = [p.name for p in chord_obj.pitches]
            except Exception:
                pass

        grid_data = {}
        for row_name, holes in self.layout_offsets.items():
            grid_data[row_name] = {}
            for hole_num in range(1, 11):
                if hole_num in holes:
                    offset = holes[hole_num]
                    cell_pitch = harp_root.transpose(offset)
                    interval_str = self._get_simple_interval(playing_root, cell_pitch)

                    grid_data[row_name][hole_num] = {
                        'note': cell_pitch.name,
                        'interval': interval_str,
                        'in_scale': cell_pitch.name in scale_pitch_names,
                        'is_pentatonic': cell_pitch.name in penta_pitch_names,
                        'is_root': cell_pitch.name == playing_root.name,
                        'is_chord_tone': cell_pitch.name in chord_pitch_names,
                        'is_blue_note': cell_pitch.name in blue_pitch_names,  # Added
                        'is_arpeggio': cell_pitch.name in arpeggio_pitch_names  # Added
                    }
                else:
                    grid_data[row_name][hole_num] = None

        return {
            'harp_key': harp_root.name,
            'position': position_num,
            'playing_root': playing_root.name,
            'grid': grid_data
        }