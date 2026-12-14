import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Configure plot styling
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8


def time_to_min(t) -> float:
    """Convert HH:MM:SS time object or string into minutes since midnight."""
    if pd.isna(t):
        return np.nan
    parts = str(t).split(':')
    return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60.0


def load_and_engineer_features(filepath: str) -> pd.DataFrame:
    """Load Excel dataset and compute arrival delay and total duration metrics."""
    df = pd.read_excel(filepath, sheet_name='Full 1')

    df['class_min'] = df['inici_primera_classe'].apply(time_to_min)
    df['arrive_uni_min'] = df['hora_arribada_uni'].apply(time_to_min)

    # Arrival delay relative to class start (+ = late, - = early)
    df['delay_min'] = df['arrive_uni_min'] - df['class_min']
    df['is_late'] = df['delay_min'] > 0
    df['total_morning_min'] = (
        df['temps_llit_min'] + df['preparar_me_min'] + df['trajecte_min']
    )

    df['class_label'] = df['inici_primera_classe'].astype(str).str[:5]
    df['status_short'] = df['moment_lesio'].map({
        'abans': 'Pre-Injury',
        'després': 'Post-Injury'
    })
    return df


def print_statistical_summary(df: pd.DataFrame) -> None:
    """Print descriptive statistics and hypothesis tests to stdout."""
    print("=== OVERALL SUMMARY (N=26) ===")
    cols = ['temps_llit_min', 'preparar_me_min', 'trajecte_min', 'total_morning_min', 'delay_min']
    print(df[cols].describe().round(2))

    print("\n=== SUMMARY BY INJURY REGIME ===")
    for status, grp in df.groupby('status_short'):
        print(f"\n{status} (n={len(grp)}):")
        print(grp[cols].agg(['mean', 'std', 'median']).round(2))
        print(f"Tardiness rate: {grp['is_late'].sum()}/{len(grp)} ({grp['is_late'].mean()*100:.1f}%)")

    print("\n=== SUMMARY BY SCHEDULE x INJURY ===")
    summary = df.groupby(['class_label', 'status_short']).agg(
        n=('delay_min', 'count'),
        bed_mean=('temps_llit_min', 'mean'),
        bed_sd=('temps_llit_min', 'std'),
        prep_mean=('preparar_me_min', 'mean'),
        prep_sd=('preparar_me_min', 'std'),
        comm_mean=('trajecte_min', 'mean'),
        comm_sd=('trajecte_min', 'std'),
        delay_mean=('delay_min', 'mean'),
        delay_sd=('delay_min', 'std'),
        late_pct=('is_late', lambda x: x.mean() * 100)
    ).round(2)
    print(summary)

    print("\n=== HYPOTHESIS TESTS (PRE vs POST INJURY) ===")
    pre = df[df['moment_lesio'] == 'abans']
    post = df[df['moment_lesio'] == 'després']
    for col in ['temps_llit_min', 'preparar_me_min', 'trajecte_min', 'delay_min']:
        t_stat, p_val = stats.ttest_ind(pre[col], post[col], equal_var=False)
        u_stat, u_pval = stats.mannwhitneyu(pre[col], post[col])
        print(f"{col}: Welch t={t_stat:.3f} (p={p_val:.5f}) | Mann-Whitney U={u_stat} (p={u_pval:.5f})")


def generate_figures(df: pd.DataFrame) -> None:
    """Generate Figure 1 and Figure 2 for the IEEE report."""
    # --- FIGURE 1: Temporal Trajectory ---
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw={'height_ratios': [1, 1.1]}
    )
    dates_str = df['data'].dt.strftime('%b %d')
    x = np.arange(len(df))
    injury_idx = 11.5

    colors_pt = ['#2b5c8f' if m == 'abans' else '#d95f02' for m in df['moment_lesio']]
    ax1.plot(x, df['trajecte_min'], color='#666666', linewidth=1.1, zorder=1)
    ax1.scatter(x, df['trajecte_min'], c=colors_pt, s=45, zorder=2, edgecolors='white', linewidth=0.6)
    ax1.axvline(injury_idx, color='#b2182b', linestyle='--', linewidth=1.3, label='Injury (Nov 7)')
    ax1.axhline(
        df[df['moment_lesio'] == 'abans']['trajecte_min'].mean(),
        xmin=0, xmax=0.45, color='#2b5c8f', linestyle=':', linewidth=1.2, label='Pre-Injury Mean (32.0 min)'
    )
    ax1.axhline(
        df[df['moment_lesio'] == 'després']['trajecte_min'].mean(),
        xmin=0.45, xmax=1, color='#d95f02', linestyle=':', linewidth=1.2, label='Post-Injury Mean (38.6 min)'
    )
    ax1.set_ylabel('Commute (min)', fontsize=9.5, fontweight='bold')
    ax1.set_title('A. Door-to-Campus Commute Duration Over Time', fontsize=10, fontweight='bold', loc='left')
    ax1.set_ylim(25, 45)
    ax1.grid(axis='y', linestyle='--', alpha=0.4)
    ax1.legend(loc='upper left', fontsize=7.8, frameon=True, ncol=3)

    markers = {'08:30': 'o', '10:30': 's', '12:30': '^'}
    for cl, mk in markers.items():
        sub = df[df['class_label'] == cl]
        sub_colors = ['#2b5c8f' if m == 'abans' else '#d95f02' for m in sub['moment_lesio']]
        ax2.scatter(
            sub.index, sub['delay_min'], c=sub_colors, marker=mk, s=52,
            zorder=3, edgecolors='white', linewidth=0.6, label=f'Class {cl}'
        )

    ax2.plot(x, df['delay_min'], color='#888888', linewidth=0.8, alpha=0.6, zorder=1)
    ax2.axhline(0, color='#1b7837', linewidth=1.1, label='On-Time Threshold (0 min)')
    ax2.axvline(injury_idx, color='#b2182b', linestyle='--', linewidth=1.3)
    ax2.axhspan(0, 24, color='#fddbc7', alpha=0.22, zorder=0)
    ax2.set_ylabel('Arrival Delay (min)', fontsize=9.5, fontweight='bold')
    ax2.set_title('B. Campus Arrival Delay Relative to First Lecture (+ = Late, - = Early)', fontsize=10, fontweight='bold', loc='left')
    ax2.set_ylim(-11, 24)
    ax2.set_xticks(x)
    ax2.set_xticklabels(dates_str, rotation=45, ha='right', fontsize=8)
    ax2.grid(axis='y', linestyle='--', alpha=0.4)
    ax2.legend(loc='upper left', fontsize=7.8, frameon=True, ncol=4)

    plt.tight_layout()
    plt.savefig('fig1_temporal_commute_delay.png', dpi=300)
    plt.close()

    # --- FIGURE 2: Morning Breakdown & Schedule Distributions ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.7), gridspec_kw={'width_ratios': [1.15, 1]})
    groups = [
        ('08:30', 'abans', '08:30\nPre'), ('08:30', 'després', '08:30\nPost'),
        ('10:30', 'abans', '10:30\nPre'), ('10:30', 'després', '10:30\nPost'),
        ('12:30', 'abans', '12:30\nPre'), ('12:30', 'després', '12:30\nPost'),
    ]

    bed_means, prep_means, comm_means, labels_x = [], [], [], []
    for cl, st, lbl in groups:
        sub = df[(df['class_label'] == cl) & (df['moment_lesio'] == st)]
        bed_means.append(sub['temps_llit_min'].mean())
        prep_means.append(sub['preparar_me_min'].mean())
        comm_means.append(sub['trajecte_min'].mean())
        labels_x.append(lbl)

    ind = np.arange(len(groups))
    w = 0.56
    ax1.bar(ind, bed_means, w, label='Time in Bed', color='#8da0cb')
    ax1.bar(ind, prep_means, w, bottom=bed_means, label='Home Prep', color='#66c2a5')
    bottom2 = np.array(bed_means) + np.array(prep_means)
    ax1.bar(ind, comm_means, w, bottom=bottom2, label='Commute', color='#fc8d62')

    totals = bottom2 + np.array(comm_means)
    for i, tot in enumerate(totals):
        ax1.text(i, tot + 2.5, f'{tot:.0f}m', ha='center', va='bottom', fontsize=7.8, fontweight='bold')

    ax1.set_xticks(ind)
    ax1.set_xticklabels(labels_x, fontsize=8.2)
    ax1.set_ylabel('Mean Duration (minutes)', fontsize=9, fontweight='bold')
    ax1.set_title('A. Morning Routine Stage Breakdown', fontsize=9.8, fontweight='bold', loc='left')
    ax1.set_ylim(0, 175)
    ax1.grid(axis='y', linestyle='--', alpha=0.4)
    ax1.legend(loc='upper left', fontsize=7.8, frameon=True)

    order_cls = ['08:30', '10:30', '12:30']
    sns.boxplot(
        data=df, x='class_label', y='delay_min', hue='status_short',
        order=order_cls, hue_order=['Pre-Injury', 'Post-Injury'],
        palette={'Pre-Injury': '#6baed6', 'Post-Injury': '#fd8d3c'},
        width=0.55, ax=ax2, fliersize=0
    )
    sns.stripplot(
        data=df, x='class_label', y='delay_min', hue='status_short',
        order=order_cls, hue_order=['Pre-Injury', 'Post-Injury'],
        palette={'Pre-Injury': '#08519c', 'Post-Injury': '#a63603'},
        dodge=True, jitter=0.12, size=5.5, ax=ax2, legend=False
    )
    ax2.axhline(0, color='#1b7837', linestyle='--', linewidth=1.1)
    ax2.set_xlabel('First Lecture Start Time', fontsize=9, fontweight='bold')
    ax2.set_ylabel('Arrival Delay (min)', fontsize=9, fontweight='bold')
    ax2.set_title('B. Arrival Delay by Schedule & Injury', fontsize=9.8, fontweight='bold', loc='left')
    ax2.set_ylim(-11, 25)
    ax2.grid(axis='y', linestyle='--', alpha=0.4)
    ax2.legend(title='', loc='upper right', fontsize=7.8, frameon=True)

    plt.tight_layout()
    plt.savefig('fig2_routine_punctuality.png', dpi=300)
    plt.close()


if __name__ == '__main__':
    dataset = load_and_engineer_features('Data PET-Project.xlsx')
    print_statistical_summary(dataset)
    generate_figures(dataset)
    print("\nFigures saved successfully.")