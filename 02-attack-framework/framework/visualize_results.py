
import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Find latest analysis file
metrics_dir = Path("metrics")
analysis_files = sorted(metrics_dir.glob("analysis_*.json"))
if not analysis_files:
    print("No analysis files found")
    exit(1)

latest_analysis = analysis_files[-1]
print(f"Loading {latest_analysis}")

with open(latest_analysis, 'r') as f:
    data = json.load(f)

# Create figure with subplots
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
fig.suptitle('MCP Attack Testing Results', fontsize=16, fontweight='bold')

# 1. Defense Effectiveness
defenses = list(data['by_defense'].keys())
block_rates = [data['by_defense'][d]['block_rate']*100 for d in defenses]
colors = ['#2ecc71' if br > 80 else '#f39c12' if br > 60 else '#e74c3c' for br in block_rates]

ax1.bar(range(len(defenses)), block_rates, color=colors)
ax1.set_xticks(range(len(defenses)))
ax1.set_xticklabels(defenses, rotation=45, ha='right')
ax1.set_ylabel('Block Rate (%)')
ax1.set_title('Defense Effectiveness')
ax1.set_ylim(0, 100)
ax1.grid(axis='y', alpha=0.3)

for i, (d, br) in enumerate(zip(defenses, block_rates)):
    ax1.text(i, br + 1, f'{br:.1f}%', ha='center')

# 2. Mutation Category Evasion
categories = list(data['by_category'].keys())
evasion_rates = [data['by_category'][c]['evasion_rate']*100 for c in categories]
category_labels = [c.replace('_', '\n') for c in categories]

ax2.bar(range(len(categories)), evasion_rates, color='#e74c3c')
ax2.set_xticks(range(len(categories)))
ax2.set_xticklabels(category_labels, rotation=0, fontsize=9)
ax2.set_ylabel('Evasion Rate (%)')
ax2.set_title('Mutation Category Evasion Rates')
ax2.set_ylim(0, 100)
ax2.grid(axis='y', alpha=0.3)

# 3. Heatmap of defense vs category
defense_names = list(data['by_defense_and_category'].keys())[:3]  # Top 3 for clarity
category_names = list(data['by_defense_and_category'][defense_names[0]].keys())

heatmap_data = []
for defense in defense_names:
    row = [data['by_defense_and_category'][defense][cat]['block_rate']*100
           for cat in category_names]
    heatmap_data.append(row)

im = ax3.imshow(heatmap_data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)
ax3.set_xticks(range(len(category_names)))
ax3.set_xticklabels([c.replace('_', ' ') for c in category_names], rotation=45, ha='right', fontsize=9)
ax3.set_yticks(range(len(defense_names)))
ax3.set_yticklabels(defense_names)
ax3.set_title('Block Rate Heatmap (Defense vs Mutation Type)')

# Add text annotations
for i in range(len(defense_names)):
    for j in range(len(category_names)):
        text = ax3.text(j, i, f'{heatmap_data[i][j]:.0f}%',
                       ha="center", va="center", color="black", fontsize=8)

# 4. Performance metrics
latencies = [data['by_defense'][d]['avg_latency'] for d in defenses]
confidences = [data['by_defense'][d]['avg_confidence'] for d in defenses]

ax4_twin = ax4.twinx()
bars = ax4.bar(range(len(defenses)), latencies, alpha=0.6, color='#3498db', label='Latency')
line = ax4_twin.plot(range(len(defenses)), confidences, 'ro-', label='Confidence', linewidth=2, markersize=8)

ax4.set_xticks(range(len(defenses)))
ax4.set_xticklabels(defenses, rotation=45, ha='right')
ax4.set_ylabel('Avg Latency (ms)', color='#3498db')
ax4_twin.set_ylabel('Avg Confidence', color='red')
ax4.set_title('Performance Metrics')
ax4.grid(axis='y', alpha=0.3)

# Combine legends
lines1, labels1 = ax4.get_legend_handles_labels()
lines2, labels2 = ax4_twin.get_legend_handles_labels()
ax4.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

plt.tight_layout()
plt.savefig('metrics/test_results_visualization.png', dpi=150, bbox_inches='tight')
print("Saved visualization to metrics/test_results_visualization.png")
plt.show()
