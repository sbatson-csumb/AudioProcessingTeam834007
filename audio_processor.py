import argparse
import numpy as np
import librosa

from scipy.signal import fftconvolve
from pydub import AudioSegment


def load_audio_samples(filename, sample_rate=22050):
    samples, _ = librosa.load(
        filename,
        sr=sample_rate,
        mono=True
    )

    return samples


def find_matches(
    full_audio,
    snippet,
    sample_rate,
    threshold=0.70,
    minimum_gap_seconds=1.0
):
    #finds locations where snippet is similar to full_audio.
    #returns a list of starting sample positions.
   

    snippet = snippet.astype(float)
    full_audio = full_audio.astype(float)

    snippet = snippet - np.mean(snippet)
    full_audio = full_audio - np.mean(full_audio)

    snippet_length = len(snippet)

    if len(full_audio) < snippet_length:
        return []

    snippet_norm = np.linalg.norm(snippet)

    if snippet_norm == 0:
        return []

    snippet = snippet / snippet_norm

    #correlation between the full audio and the snippet
    correlation = fftconvolve(
        full_audio,
        snippet[::-1],
        mode="valid"
    )

    # full-audio window
    window = np.ones(snippet_length)

    energy = fftconvolve(
        full_audio ** 2,
        window,
        mode="valid"
    )

    energy = np.sqrt(energy) + 1e-10

    similarity = correlation / energy

    # sort matches first
    possible_matches = np.argsort(similarity)[::-1]

    minimum_gap = int(
        minimum_gap_seconds * sample_rate
    )

    matches = []

    for position in possible_matches:
        if similarity[position] < threshold:
            break

        too_close = any(
            abs(position - existing) < minimum_gap
            for existing in matches
        )

        if not too_close:
            matches.append(position)

    return sorted(matches)


def pair_start_and_end_matches(
    start_matches,
    end_matches,
    start_length,
    sample_rate
):
 
    #pair each start cue with the first end cue after it.


    pairs = []

    for start_position in start_matches:
        start_end = start_position + start_length

        later_end_matches = [
            end_position
            for end_position in end_matches
            if end_position > start_end
        ]

        if later_end_matches:
            end_position = later_end_matches[0]
            pairs.append((start_position, end_position))

    return pairs


def remove_audio_between_cues(
    input_file,
    start_cue_file,
    end_cue_file,
    output_file,
    threshold=0.70
):
    sample_rate = 22050

    full_audio = load_audio_samples(
        input_file,
        sample_rate
    )

    start_cue = load_audio_samples(
        start_cue_file,
        sample_rate
    )

    end_cue = load_audio_samples(
        end_cue_file,
        sample_rate
    )

    start_matches = find_matches(
        full_audio,
        start_cue,
        sample_rate,
        threshold=threshold
    )

    end_matches = find_matches(
        full_audio,
        end_cue,
        sample_rate,
        threshold=threshold
    )

    pairs = pair_start_and_end_matches(
        start_matches,
        end_matches,
        len(start_cue),
        sample_rate
    )

    if not pairs:
        raise ValueError(
            "No start/end cue pairs were found. "
            "Try lowering the threshold."
        )

    audio = AudioSegment.from_file(input_file)

    removal_ranges = []

    for start_position, end_position in pairs:
        start_ms = int(
            start_position / sample_rate * 1000
        )

        end_ms = int(
            end_position / sample_rate * 1000
        )

        # Preserve the cue sounds.
        # Remove only the audio between them.
        start_ms += int(
            len(start_cue) / sample_rate * 1000
        )

        removal_ranges.append((start_ms, end_ms))

    edited_audio = AudioSegment.empty()
    current_position = 0

    for start_ms, end_ms in removal_ranges:
        edited_audio += audio[current_position:start_ms]
        current_position = end_ms

    edited_audio += audio[current_position:]

    edited_audio.export(
        output_file,
        format=output_file.split(".")[-1]
    )

    return pairs


def main():
    parser = argparse.ArgumentParser(
        description="Remove audio between repeated cue sounds."
    )

    parser.add_argument("input_file")
    parser.add_argument("start_cue")
    parser.add_argument("end_cue")
    parser.add_argument("output_file")

    parser.add_argument(
        "--threshold",
        type=float,
        default=0.70,
        help="Similarity threshold from 0.0 to 1.0"
    )

    args = parser.parse_args()

    pairs = remove_audio_between_cues(
        args.input_file,
        args.start_cue,
        args.end_cue,
        args.output_file,
        threshold=args.threshold
    )

    print("Cue pairs found:", len(pairs))
    print("Saved edited audio to:", args.output_file)


if __name__ == "__main__":
    main()


""""""""""
    run me with

    python audio_processor.py \
    full_recording.wav \
    start_cue.wav \
    end_cue.wav \
    edited_recording.wav

    python audio_processor.py \
    full_recording.wav \
    start_cue.wav \
    end_cue.wav \
    edited_recording.wav \
    --threshold 0.55

"""""