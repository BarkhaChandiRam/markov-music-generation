# music generation project - Extension 5
# markov chains to generate music from midi files
# dataset: Nottingham MIDI collection

import os
import random
from collections import defaultdict, Counter
import numpy as np
import matplotlib.pyplot as plt
from music21 import converter, note, stream, chord

# ask user how many notes to group as one state
while True:
    try:
        group_size = int(input("Enter group size (how many notes = 1 state, e.g. 2, 4, 6, 8): "))
        if group_size > 0:
            break
        else:
            print("please enter a positive number")
    except ValueError:
        print("please enter a valid number")

# load all notes from midi files in the folder
def get_notes(folder_path):
    all_notes = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith('.mid'):
                filepath = os.path.join(root, file)
                try:
                    song = converter.parse(filepath)
                    parts = song.parts
                    if parts:
                        part = parts[0]
                    else:
                        part = song
                    for element in part.flatten().notes:
                        if isinstance(element, note.Note):
                            # single note
                            all_notes.append(str(element.pitch))
                        elif isinstance(element, chord.Chord):
                            # chord - take highest note only
                            all_notes.append(str(element.pitches[-1]))
                except:
                    pass
    print(f"total notes extracted: {len(all_notes)}")
    return all_notes

# build 1st order markov chain
# 1 note as current state predicts next 1 note
def build_first_order(notes):
    model = defaultdict(lambda: defaultdict(int))
    for i in range(len(notes) - 1):
        current = notes[i]
        next_note = notes[i + 1]
        model[current][next_note] += 1
    prob_model = {}
    for current, nexts in model.items():
        total = sum(nexts.values())
        prob_model[current] = {n: count/total for n, count in nexts.items()}
    print(f"1st order model: {len(prob_model)} unique notes found")
    return prob_model

# build higher order markov chain - this is my Extension 5
# group_size notes as one state predicts next group_size notes
# example if group_size is 2 then (C4, E4) predicts (G4, A4)
def build_higher_order(notes, group_size):
    model = defaultdict(lambda: defaultdict(int))
    for i in range(0, len(notes) - (2 * group_size) + 1, group_size):
        current_state = tuple(notes[i : i + group_size])
        next_state = tuple(notes[i + group_size : i + (2 * group_size)])
        model[current_state][next_state] += 1
    prob_model = {}
    for current, nexts in model.items():
        total = sum(nexts.values())
        prob_model[current] = {n: count/total for n, count in nexts.items()}
    print(f"higher order model: {len(prob_model)} unique states found (group size = {group_size})")
    return prob_model

# generate music using 1st order model
# starts from one note and keeps predicting the next note
def generate_first_order(model, start_note, length=100):
    song = [start_note]
    current = start_note
    for i in range(length - 1):
        if current not in model:
            break
        next_notes = list(model[current].keys())
        probabilities = list(model[current].values())
        current = random.choices(next_notes, weights=probabilities)[0]
        song.append(current)
    return song

# generate music using higher order model - Extension 5
# starts from group_size notes and predicts next group_size notes each time
def generate_higher_order(model, notes, group_size, length=100):
    start = random.randint(0, len(notes) - group_size)
    song = list(notes[start : start + group_size])
    while len(song) < length:
        current_state = tuple(song[-group_size:])
        if current_state not in model:
            break
        next_states = list(model[current_state].keys())
        probabilities = list(model[current_state].values())
        next_state = random.choices(next_states, weights=probabilities)[0]
        song.extend(next_state)
    return song

# save generated notes as a midi file
def save_midi(note_list, filename):
    new_stream = stream.Stream()
    for n in note_list:
        try:
            new_note = note.Note(n)
            new_note.quarterLength = 0.5
            new_stream.append(new_note)
        except:
            pass
    new_stream.write('midi', fp=filename)
    print(f"saved file: {filename}")

# calculate entropy to measure how varied the music is
# higher entropy means more varied notes
def calculate_entropy(song):
    counts = Counter(song)
    total = sum(counts.values())
    entropy = 0
    for count in counts.values():
        p = count / total
        if p > 0:
            entropy -= p * np.log2(p)
    return entropy

# plot note distribution chart to compare both models visually
def plot_distribution(song1, song2):
    count1 = Counter(song1)
    count2 = Counter(song2)
    all_notes = sorted(set(list(count1.keys()) + list(count2.keys())))
    freq1 = [count1.get(n, 0) for n in all_notes]
    freq2 = [count2.get(n, 0) for n in all_notes]
    x = np.arange(len(all_notes))
    width = 0.35
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(x - width/2, freq1, width, label='1st Order', color='blue', alpha=0.7)
    ax.bar(x + width/2, freq2, width, label='Higher Order', color='orange', alpha=0.7)
    ax.set_xlabel('Notes')
    ax.set_ylabel('Frequency')
    ax.set_title('Note Distribution: 1st Order vs Higher Order Model')
    ax.set_xticks(x)
    ax.set_xticklabels(all_notes, rotation=45)
    ax.legend()
    plt.tight_layout()
    plt.savefig('note_distribution.png')
    plt.show()
    print("chart saved as note_distribution.png")

# main - run everything step by step
print("\nloading notes from midi files...")
notes = get_notes("MIDI")

if len(notes) == 0:
    print("no notes found - check your MIDI folder!")
else:
    print("\nbuilding 1st order model...")
    first_order_model = build_first_order(notes)

    print(f"\nbuilding higher order model with group size {group_size}...")
    higher_order_model = build_higher_order(notes, group_size)

    print("\ngenerating music...")
    start_note = notes[0]
    song1 = generate_first_order(first_order_model, start_note, length=100)
    song2 = generate_higher_order(higher_order_model, notes, group_size, length=100)

    print(f"1st order song first 10 notes: {song1[:10]}")
    print(f"higher order song first 10 notes: {song2[:10]}")
    print(f"higher order song length: {len(song2)} notes")

    save_midi(song1, "generated_first_order.mid")
    save_midi(song2, f"generated_higher_order_group{group_size}.mid")
    print("\ndone! midi files saved in your folder")

    print("\ncomparing both models...")
    entropy1 = calculate_entropy(song1)
    entropy2 = calculate_entropy(song2)
    print(f"entropy of 1st order model:    {entropy1:.4f} bits")
    print(f"entropy of higher order model: {entropy2:.4f} bits")

    print("\nmaking note distribution chart...")
    plot_distribution(song1, song2)