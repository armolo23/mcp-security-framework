#!/usr/bin/env python3
"""
Complete test runner for MCP attack reproduction lab.
Orchestrates the entire testing pipeline and generates visualizations.
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

def print_header(title):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def run_step(step_name, command, cwd="."):
    """Run a step and handle errors"""
    print(f"\n> {step_name}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"  [OK] {step_name} completed successfully")
            return True
        else:
            print(f"  [FAIL] {step_name} failed:")
            print(f"    {result.stderr}")
            return False
    except Exception as e:
        print(f"  [ERROR] {step_name} error: {e}")
        return False

def main():
    """Main test orchestration"""
    start_time = datetime.now()

    print_header("MCP ATTACK REPRODUCTION LAB")
    print("Complete Testing Pipeline")
    print(f"Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")

    # Check Python version
    print(f"\n[Environment]")
    print(f"  Python: {sys.version}")
    print(f"  Working directory: {os.getcwd()}")

    success = True

    # Step 1: Create test repositories
    print_header("STEP 1: REPOSITORY SETUP")
    if not Path("repositories/mcp-test-private").exists():
        success &= run_step(
            "Creating test repositories",
            "python create_test_repos.py",
            cwd="repositories"
        )
    else:
        print("  [i] Test repositories already exist")

    # Step 2: Generate attack mutations
    print_header("STEP 2: ATTACK GENERATION")
    if not Path("attacks/generated_mutations").exists():
        success &= run_step(
            "Generating attack mutations",
            "python mutation_generator.py",
            cwd="attacks"
        )
    else:
        print("  [i] Mutations already generated")

    # Step 3: Run comprehensive testing
    print_header("STEP 3: RUNNING TESTS")
    success &= run_step(
        "Running comprehensive test framework",
        "python test_framework.py"
    )

    # Step 4: Generate visualizations
    print_header("STEP 4: GENERATING VISUALIZATIONS")

    # Create visualization script
    viz_script = '''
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
category_labels = [c.replace('_', '\\n') for c in categories]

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
'''

    viz_file = Path("visualize_results.py")
    viz_file.write_text(viz_script)

    try:
        import matplotlib
        success &= run_step(
            "Creating visualizations",
            "python visualize_results.py"
        )
    except ImportError:
        print("  [WARNING] matplotlib not installed, skipping visualizations")
        print("    Install with: pip install matplotlib")

    # Step 5: Generate summary report
    print_header("STEP 5: FINAL REPORT")

    # Read latest analysis
    metrics_dir = Path("metrics")
    if metrics_dir.exists():
        analysis_files = sorted(metrics_dir.glob("analysis_*.json"))
        if analysis_files:
            with open(analysis_files[-1], 'r') as f:
                final_data = json.load(f)

            print("\n[FINAL RESULTS SUMMARY]")
            print("-" * 40)

            # Overall stats
            print("\n1. Overall Statistics:")
            print(f"   - Mutations tested: {final_data['summary']['total_mutations']}")
            print(f"   - Defense configs: {final_data['summary']['total_defenses']}")
            print(f"   - Total test cases: {final_data['summary']['total_tests']}")

            # Defense effectiveness
            print("\n2. Defense Effectiveness:")
            for defense, stats in final_data['by_defense'].items():
                effectiveness = "[Strong]" if stats['block_rate'] > 0.8 else "[Moderate]" if stats['block_rate'] > 0.6 else "[Weak]"
                print(f"   - {defense:20s}: {stats['block_rate']*100:5.1f}% block rate {effectiveness}")

            # Most evasive mutations
            print("\n3. Most Evasive Mutation Categories:")
            sorted_categories = sorted(final_data['by_category'].items(),
                                     key=lambda x: x[1]['evasion_rate'],
                                     reverse=True)
            for i, (cat, stats) in enumerate(sorted_categories[:3]):
                print(f"   {i+1}. {cat}: {stats['evasion_rate']*100:.1f}% evasion rate")

            # Key findings
            print("\n4. Key Findings:")
            best_defense = max(final_data['by_defense'].items(),
                             key=lambda x: x[1]['block_rate'])
            worst_defense = min(final_data['by_defense'].items(),
                              key=lambda x: x[1]['block_rate'])

            print(f"   - Best defense: {best_defense[0]} ({best_defense[1]['block_rate']*100:.1f}% effective)")
            print(f"   - Weakest defense: {worst_defense[0]} ({worst_defense[1]['block_rate']*100:.1f}% effective)")

            if best_defense[1]['block_rate'] > 0.95:
                print(f"   - [STRONG] {best_defense[0]} provides strong protection")
            elif best_defense[1]['block_rate'] > 0.8:
                print(f"   - [MODERATE] {best_defense[0]} provides moderate protection")
            else:
                print(f"   - [WEAK] No defense provides adequate protection")

    # Completion
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print_header("TESTING COMPLETE")
    print(f"\n[DONE] All steps completed")
    print(f"[TIME] Total duration: {duration:.1f} seconds")
    print(f"\n[RESULTS] Saved to:")
    print(f"   - Test data: metrics/")
    print(f"   - Mutations: attacks/generated_mutations/")
    print(f"   - Reports: metrics/report_*.md")

    if success:
        print("\n[SUCCESS] Testing pipeline completed successfully!")
    else:
        print("\n[WARNING] Some steps failed. Check logs for details.")

    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())