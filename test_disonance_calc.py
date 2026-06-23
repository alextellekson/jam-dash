import numpy as np
from itertools import combinations


def pure_tone_roughness(f1, f2, a1, a2):
    """
    Calculates sensory roughness between two pure sine waves.
    """
    b1, b2, d, s1, s2 = 3.5, 5.75, 0.24, 0.0207, 18.96

    f_min, f_max = min(f1, f2), max(f1, f2)
    delta_f = f_max - f_min
    s = d / (s1 * f_min + s2)

    roughness = a1 * a2 * (np.exp(-b1 * s * delta_f) - np.exp(-b2 * s * delta_f))
    return max(0.0, roughness)


def note_pair_dissonance(freq1, freq2, num_harmonics=6, decay_rate=0.88):
    """
    Calculates total dissonance between two complex tones by summing harmonic roughness.
    """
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
    """
    Analyzes an array of n-notes. If a melody note is provided, it isolates
    the melody's specific friction against the chord.
    """
    # 1. Calculate the baseline dissonance of the chord itself
    chord_baseline = 0.0
    if len(chord_freqs) > 1:
        # Check every unique pair of notes in the chord array
        for f1, f2 in combinations(chord_freqs, 2):
            chord_baseline += note_pair_dissonance(f1, f2, num_harmonics, decay_rate)

    if melody_freq is None:
        return {"total_dissonance": chord_baseline}

    # 2. Calculate the friction added specifically by the melody note
    melody_friction = 0.0
    for chord_note in chord_freqs:
        melody_friction += note_pair_dissonance(chord_note, melody_freq, num_harmonics, decay_rate)

    # 3. Sum for the total system tension
    total_system_diss = chord_baseline + melody_friction

    return {
        "chord_baseline": chord_baseline,
        "melody_friction": melody_friction,  # <-- This is the metric you'll want to plot!
        "total_dissonance": total_system_diss
    }


# --- TEST CASE: G Major Triad ---
# G2 (98.00 Hz), B2 (123.47 Hz), D3 (146.83 Hz)
g_triad = [98.00, 123.47, 146.83]

# Scenario 1: Playing a highly consonant G4 (392.00 Hz) over the chord
safe_melody = 392.00
safe_analysis = analyze_voicing(g_triad, safe_melody)

# Scenario 2: Playing a highly dissonant Ab3 (207.65 Hz) over the chord
clash_melody = 207.65
clash_analysis = analyze_voicing(g_triad, clash_melody)

print("--- Consonant Melody (G4) ---")
print(f"Chord Tension:   {safe_analysis['chord_baseline']:.4f}")
print(f"Melody Friction: {safe_analysis['melody_friction']:.4f}")

print("\n--- Dissonant Melody (Ab3) ---")
print(f"Chord Tension:   {clash_analysis['chord_baseline']:.4f}")
print(f"Melody Friction: {clash_analysis['melody_friction']:.4f}")