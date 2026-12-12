# Making Music with Markov Chains 

Can a computer write a melody just by learning which note usually comes next? I explored this in my research module at BTU Cottbus-Senftenberg, building on a 2011 paper by Schulze and van der Merwe.

## The idea

My program reads songs, notes down which note tends to follow which, and uses those patterns to create a new melody.

I started with a simple 1st-order model, which looks at one note to choose the next. Then I tried higher orders, where a group of notes leads to the next group (N-in/N-out).

## What's inside

- `Markov_music_nottingham`: my first experiments, using the Nottingham dataset
- `Markov_music_essen`: experiments with the larger Essen Folk Song Collection (3,415 songs)

Each folder has the Python code, some generated MIDI files and note distribution plots.

## What I learned

The data makes a big difference. At order 4, the Nottingham data became very sparse, so the model had few options to choose from. With Essen, it still generated the full range of notes.

I also used Shannon entropy and note distributions to evaluate the results.

## A note on the data

The song datasets are not included here.
