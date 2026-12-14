import argparse
import numpy as np
import librosa

from scipy.signal import fftconvolve
from pydub import AudioSegment


def load_audio_samples(filename, sample_rate=22050):
    samples, _ = librosa.load(filename, sr=sample_rate, mono=True)

    return samples


def find_matches(
    full_audio, snippet, sample_rate, threshold=0.86, minimum_gap_seconds=10.0
):
    # finds locations where snippet is similar to full_audio.
    # returns a list of starting sample positions.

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

    window = np.ones(snippet_length)

    correlation = fftconvolve(full_audio, snippet[::-1], mode="valid")

    window_sum = fftconvolve(full_audio, window, mode="valid")

    window_sum_squared = fftconvolve(full_audio**2, window, mode="valid")

    variance = window_sum_squared - (window_sum**2 / snippet_length)

    variance = np.maximum(variance, 0)

    similarity = correlation / (snippet_norm * np.sqrt(variance) + 1e-10)

    # sort matches first
    possible_matches = np.argsort(similarity)[::-1]

    minimum_gap = int(minimum_gap_seconds * sample_rate)

    matches = []

    for position in possible_matches:
        if similarity[position] < threshold:
            break

        too_close = any(abs(position - existing) < minimum_gap for existing in matches)

        if not too_close:
            matches.append(position)

    return sorted(matches)


def pair_start_and_end_matches(
    start_matches,
    end_matches,
    start_length,
    sample_rate,
    max_gap_seconds=300,
    minimum_duration_seconds=15,
):
    # pair each start cue with the first end cue after it.

    pairs = []

    max_gap = int(max_gap_seconds * sample_rate)

    minimum_duration = int(minimum_duration_seconds * sample_rate)

    used_end_matches = set()

    for start_position in start_matches:
        start_end = start_position + start_length

        later_end_matches = [
            end_position
            for end_position in end_matches
            if (
                end_position > start_end
                and end_position - start_position <= max_gap
                and end_position - start_position >= minimum_duration
                and end_position not in used_end_matches
            )
        ]

        if later_end_matches:
            end_position = later_end_matches[0]
            pairs.append((start_position, end_position))
            used_end_matches.add(end_position)

    return pairs


def remove_audio_between_cues(
    input_file, start_cue_file, end_cue_file, output_file, threshold=0.86
):
    sample_rate = 22050

    full_audio = load_audio_samples(input_file, sample_rate)

    start_cue = load_audio_samples(start_cue_file, sample_rate)

    end_cue = load_audio_samples(end_cue_file, sample_rate)

    start_matches = find_matches(
        full_audio, start_cue, sample_rate, threshold=threshold
    )

    end_matches = find_matches(full_audio, end_cue, sample_rate, threshold=threshold)

    pairs = pair_start_and_end_matches(
        start_matches,
        end_matches,
        len(start_cue),
        sample_rate,
        max_gap_seconds=300,
        minimum_duration_seconds=15,
    )

    if not pairs:
        raise ValueError(
            "No valid start/end cue pairs were found. Try lowering the threshold."
        )

    audio = AudioSegment.from_file(input_file)

    removal_ranges = []

    for start_position, end_position in pairs:
        start_ms = int(start_position / sample_rate * 1000)

        end_ms = int(end_position / sample_rate * 1000)

        # Preserve the cue sounds.
        # Remove only the audio between them.
        start_ms += int(len(start_cue) / sample_rate * 1000)

        if 0 < end_ms - start_ms <= 300000:
            removal_ranges.append((start_ms, end_ms))

    removal_ranges.sort()

    merged_ranges = []

    for start_ms, end_ms in removal_ranges:
        if not merged_ranges:
            merged_ranges.append((start_ms, end_ms))
        else:
            previous_start, previous_end = merged_ranges[-1]

            if start_ms <= previous_end:
                merged_ranges[-1] = (previous_start, max(previous_end, end_ms))
            else:
                merged_ranges.append((start_ms, end_ms))

    edited_audio = AudioSegment.empty()
    current_position = 0

    for start_ms, end_ms in merged_ranges:
        edited_audio += audio[current_position:start_ms]
        current_position = end_ms

    edited_audio += audio[current_position:]

    edited_audio.export(output_file, format=output_file.split(".")[-1].lower())

    return pairs


# The world's most cursed way to manually strip the adverts from the beginning and end of a podcast:
def strip_audio(input_file, opening_timestamp, closing_timestamp, output_file):
    # Grabs the audio from the input file path
    audio = AudioSegment.from_file(input_file)
    # sets the timeframe of the Audio that we want to keep, trimming off the rest at either end
    kept = audio[opening_timestamp * 1000 : closing_timestamp * 1000]
    # Saves the part of the audio file we want to keep in the specified location of output_file
    # Which is just a string filepath, similar to our other function.
    kept.export(output_file, format=output_file.split(".")[-1].lower())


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
        default=0.86,
        help="Similarity threshold from 0.0 to 1.0",
    )

    args = parser.parse_args()

    pairs = remove_audio_between_cues(
        args.input_file,
        args.start_cue,
        args.end_cue,
        args.output_file,
        threshold=args.threshold,
    )

    print("Cue pairs found:", len(pairs))
    print("Saved edited audio to:", args.output_file)


if __name__ == "__main__":
    main()


"""
    run me with

python audio_processor.py \
full_recording.wav \
start_cue.wav \
end_cue.wav \
edited_recording.wav \
--threshold 0.90

"""
