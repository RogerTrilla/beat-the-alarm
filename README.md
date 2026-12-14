# Beat The Alarm

Why am I late to class? A personal data mining project on my own weekday morning routine, from the moment the alarm rings until I reach the classroom at Universitat Pompeu Fabra (UPF), Barcelona.

**Author:** Roger Trilla Piniés, Degree in Mathematical Engineering in Data Science (UPF)

## Questions

1. Which stage of the morning (time in bed, preparation, commute) is the main bottleneck for each class start time (08:30, 10:30, 12:30)?
2. How did a knee injury (November 7, 2026) change my commute and my habits at home?

## Dataset

File: `Data PET-Project.xlsx`. It has 26 lecture days between October 20 and December 4, 2026, logged manually. It only contains my own data.

Recorded for each day:

| Field | Meaning |
|---|---|
| Alarm time | When the alarm rang |
| Bed time | When I got out of bed |
| Home time | When I left my apartment |
| Campus time | When I arrived at the classroom |
| Class time | Official start of my first lecture |
| Period | `abans` (before the injury) or `després` (after) |

Derived variables, in minutes:

| Variable | Definition |
|---|---|
| Time in bed | bed - alarm |
| Preparation time | home - bed |
| Commute time | campus - home |
| Arrival delay | campus - class (positive means late) |

## Repository contents

- `Data PET-Project.xlsx`: raw data
- `analyze_morning_routine.py`: analysis script
- `fig1_temporal_commute_delay.png`: commute time and arrival delay over time
- `fig2_routine_punctuality.png`: routine breakdown and delay by schedule

## How to reproduce

You need Python 3. From the root of the repository:

```bash
pip install -r requirements.txt
python analyze_morning_routine.py
```

## Main findings

- The commute went from 32.0 to 38.6 minutes after the injury.
- The late rate rose from 33.3% to 57.1%.
- I was never late to 12:30 classes and always late to 10:30 classes.

## Limitations

Small sample, manual logging (about 1 minute of rounding error), and knowing I was being tracked may have changed my behaviour.
