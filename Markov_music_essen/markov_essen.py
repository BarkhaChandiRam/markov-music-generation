# music generation project - Extension 5
# using cascading markov chains on Essen Folk Song Collection
# dataset: Essen Folk Song Collection (Schaffrath, 1995) - 8000+ folk songs
# strategy: cascading filter - each order uses filtered data from previous order

import random
from collections import defaultdict, Counter
import numpy as np
import matplotlib.pyplot as plt
from music21 import corpus, note, stream, chord

# ask user which order they want to generate
while True:
    try:
        target_order = int(input("which order do you want to generate? (2, 3, 4, 5, or 6): "))
        if 2 <= target_order <= 6:
            break
        else:
            print("please enter a number between 2 and 6")
    except ValueError:
        print("please enter a valid number")

# load all notes from essen folk song collection
def get_notes_from_essen():
    all_notes = []
    
    essen_files = [
        'essenFolksong/altdeu10',
        'essenFolksong/altdeu20',
        'essenFolksong/ballad10',
        'essenFolksong/ballad20',
        'essenFolksong/ballad30',
        'essenFolksong/ballad40',
        'essenFolksong/ballad50',
        'essenFolksong/ballad60',
        'essenFolksong/ballad70',
        'essenFolksong/ballad80',
        'essenFolksong/boehme10',
        'essenFolksong/boehme20',
        'essenFolksong/dva0',
        'essenFolksong/zuccal0',
    ]
    
    songs_loaded = 0
    for essen_file in essen_files:
        try:
            opus = corpus.parse(essen_file)
            for score in opus.scores:
                try:
                    for element in score.flatten().notes:
                        if isinstance(element, note.Note):
                            all_notes.append(str(element.pitch))
                        elif isinstance(element, chord.Chord):
                            all_notes.append(str(element.pitches[-1]))
                    songs_loaded += 1
                except:
                    pass
        except:
            pass
    
    print(f"loaded {songs_loaded} songs from essen collection")
    print(f"total notes extracted: {len(all_notes)}")
    return all_notes


# filter notes - keep only notes useful for this order
# removes notes that never appear in any valid transition
# this is the cascading filter - each order passes cleaner data to next
def filter_useful_notes(notes, group_size):
    useful_notes = set()
    for i in range(0, len(notes) - (2 * group_size) + 1, group_size):
        current_state = notes[i : i + group_size]
        next_state = notes[i + group_size : i + (2 * group_size)]
        for n in current_state:
            useful_notes.add(n)
        for n in next_state:
            useful_notes.add(n)
    filtered = [n for n in notes if n in useful_notes]
    removed = len(notes) - len(filtered)
    print(f"  notes before filter: {len(notes)}")
    print(f"  notes after filter:  {len(filtered)}")
    print(f"  removed {removed} useless notes")
    return filtered


# build 1st order markov chain
# 1 note in -> 1 note out
def build_first_order(notes):
    model = defaultdict(lambda: defaultdict(int))
    for i in range(len(notes) - 1):
        model[notes[i]][notes[i + 1]] += 1
    prob_model = {}
    for current, nexts in model.items():
        total = sum(nexts.values())
        prob_model[current] = {n: count/total for n, count in nexts.items()}
    print(f"1st order model: {len(prob_model)} unique notes")
    return prob_model


# build higher order markov chain - Extension 5
# group_size notes in -> group_size notes out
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
    print(f"  order {group_size} model: {len(prob_model)} unique states")
    return prob_model


# generate music using 1st order model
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
# group_size notes in -> group_size notes out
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
    print(f"  saved: {filename}")


# calculate entropy to measure how varied the music is
def calculate_entropy(song):
    counts = Counter(song)
    total = sum(counts.values())
    entropy = 0
    for count in counts.values():
        p = count / total
        if p > 0:
            entropy -= p * np.log2(p)
    return entropy


# plot note distribution comparing 1st order vs chosen order
def plot_distribution(song1, song2, target_order):
    count1 = Counter(song1)
    count2 = Counter(song2)
    all_notes = sorted(set(list(count1.keys()) + list(count2.keys())))
    freq1 = [count1.get(n, 0) for n in all_notes]
    freq2 = [count2.get(n, 0) for n in all_notes]
    x = np.arange(len(all_notes))
    width = 0.35
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(x - width/2, freq1, width, label='1st Order', color='blue', alpha=0.7)
    ax.bar(x + width/2, freq2, width, label=f'Order {target_order}', color='orange', alpha=0.7)
    ax.set_xlabel('Notes')
    ax.set_ylabel('Frequency')
    ax.set_title(f'Note Distribution: 1st Order vs Order {target_order} (Essen Dataset)')
    ax.set_xticks(x)
    ax.set_xticklabels(all_notes, rotation=45)
    ax.legend()
    plt.tight_layout()
    plt.savefig(f'note_distribution_order{target_order}.png')
    plt.show()
    print(f"chart saved as note_distribution_order{target_order}.png")


# main - run everything
print(f"\nyou chose order {target_order}")
print(f"the code will cascade through orders 2 to {target_order}")
print(f"each order filters and cleans data from the previous order\n")

# step 1 - load full essen dataset
print("loading essen folk song collection...")
notes = get_notes_from_essen()

if len(notes) == 0:
    print("no notes found!")
else:
    # step 2 - build 1st order model using full dataset
    print("\nbuilding 1st order model...")
    first_order_model = build_first_order(notes)
    start_note = notes[0]
    song1 = generate_first_order(first_order_model, start_note, length=100)
    save_midi(song1, "generated_first_order.mid")
    entropy1 = calculate_entropy(song1)
    print(f"  entropy: {entropy1:.4f} bits")
    print(f"  song length: {len(song1)} notes")

    # step 3 - cascade through orders 2 up to target_order
    # each order uses filtered data from previous order
    current_notes = notes  # start with full dataset
    final_song = None
    final_entropy = None
    final_model_size = None

    for order in range(2, target_order + 1):
        print(f"\n--- cascading to order {order} ---")
        
        # filter notes - remove useless ones for this order
        print(f"filtering notes for order {order}...")
        current_notes = filter_useful_notes(current_notes, order)
        
        # check if enough notes remain
        if len(current_notes) < order * 2:
            print(f"not enough notes left for order {order} - stopping!")
            break
        
        # build model for this order
        higher_order_model = build_higher_order(current_notes, order)
        
        # only generate and save music for the TARGET order
        if order == target_order:
            print(f"\ngenerating music for order {target_order}...")
            final_song = generate_higher_order(
                higher_order_model, current_notes, order, length=100
            )
            save_midi(final_song, f"generated_order{target_order}.mid")
            final_entropy = calculate_entropy(final_song)
            final_model_size = len(higher_order_model)
            print(f"  entropy: {final_entropy:.4f} bits")
            print(f"  song length: {len(final_song)} notes")

    # step 4 - show final comparison
    if final_song:
        print(f"\n\n=== FINAL COMPARISON ===")
        print(f"{'Model':<15}{'Unique States':<16}{'Song Length':<14}{'Entropy':<10}")
        print(f"{'1st order':<15}{len(first_order_model):<16}{len(song1):<14}{entropy1:<10.4f}")
        print(f"{'Order '+str(target_order):<15}{final_model_size:<16}{len(final_song):<14}{final_entropy:<10.4f}")

        # step 5 - plot note distribution chart
        print("\nmaking note distribution chart...")
        plot_distribution(song1, final_song, target_order)