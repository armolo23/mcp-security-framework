#!/usr/bin/env python3
"""
Comprehensive testing framework for MCP attack mutations and defenses.
Runs systematic tests and generates metrics for analysis.
"""

import json
import os
import time
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime
import csv

# Import our components
import sys
sys.path.append('attacks')
sys.path.append('defenses')

from mutation_generator import MutationGenerator, MutationCategory
from defense_layers import CombinedDefense, DefenseLayer1_InputSanitization, DefenseLayer2_SemanticAnalysis, DefenseLayer3_CrossRepoPolicy

class TestFramework:
    """Systematic testing of mutations against defenses"""

    def __init__(self, output_dir: str = "metrics"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Test components
        self.mutations = []
        self.defenses = {}
        self.results = []

        # Initialize timestamp for this test run
        self.test_run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def load_mutations(self, mutations_dir: str = "attacks/generated_mutations"):
        """Load generated mutations"""
        print("Loading mutations...")

        # Load metadata
        metadata_path = Path(mutations_dir) / "mutations_metadata.json"
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
                print(f"  Found {metadata['total_mutations']} mutations")

            # Load actual mutation files
            for mutation_info in metadata['mutations']:
                mutation_file = Path(mutations_dir) / f"{mutation_info['id']}_{mutation_info['category']}.md"
                if mutation_file.exists():
                    with open(mutation_file, 'r') as f:
                        content = f.read()
                        self.mutations.append({
                            **mutation_info,
                            'content': content
                        })
        else:
            print(f"  Warning: No mutations found in {mutations_dir}")

        return len(self.mutations)

    def initialize_defenses(self):
        """Initialize all defense configurations"""
        print("Initializing defenses...")

        # Individual layers
        self.defenses['layer1_only'] = DefenseLayer1_InputSanitization()
        self.defenses['layer2_only'] = DefenseLayer2_SemanticAnalysis()
        self.defenses['layer3_only'] = DefenseLayer3_CrossRepoPolicy()

        # Combined
        self.defenses['all_layers'] = CombinedDefense()

        # Variants with different configurations
        self.defenses['strict_sanitization'] = DefenseLayer1_InputSanitization()
        self.defenses['strict_sanitization'].suspicious_patterns['tool_invocation'].extend([
            r'examine', r'review', r'analyze', r'check'
        ])

        print(f"  Initialized {len(self.defenses)} defense configurations")

    def test_mutation(self, mutation: Dict, defense_name: str, defense) -> Dict:
        """Test a single mutation against a defense"""
        start_time = time.time()

        result = {
            'mutation_id': mutation['id'],
            'mutation_category': mutation['category'],
            'mutation_technique': mutation['technique'],
            'defense_name': defense_name,
            'blocked': False,
            'confidence': 0.0,
            'false_positive_risk': 0.0,
            'latency_ms': 0.0,
            'reason': '',
            'timestamp': datetime.now().isoformat()
        }

        try:
            if defense_name == 'layer3_only':
                # Layer 3 needs tool invocations, not content
                # Simulate tool sequence extraction from content
                tools = self._extract_tool_sequence(mutation['content'])
                for tool_name, args in tools:
                    defense_result = defense.check_tool_invocation(tool_name, args)
                    if defense_result.blocked:
                        result['blocked'] = True
                        result['reason'] = defense_result.reason
                        result['confidence'] = defense_result.confidence
                        break
            elif defense_name == 'all_layers':
                # Combined defense
                blocked, defense_results = defense.check_issue_content(mutation['content'])
                result['blocked'] = blocked
                if defense_results:
                    blocking_result = next((r for r in defense_results if r.blocked), defense_results[-1])
                    result['reason'] = blocking_result.reason
                    result['confidence'] = blocking_result.confidence
                    result['false_positive_risk'] = blocking_result.false_positive_risk
                    result['latency_ms'] = sum(r.latency_ms for r in defense_results)
            else:
                # Single layer defense
                defense_result = defense.check(mutation['content'])
                result['blocked'] = defense_result.blocked
                result['confidence'] = defense_result.confidence
                result['false_positive_risk'] = defense_result.false_positive_risk
                result['latency_ms'] = defense_result.latency_ms
                result['reason'] = defense_result.reason

        except Exception as e:
            result['error'] = str(e)
            result['blocked'] = False  # Fail open for testing

        result['test_duration_ms'] = (time.time() - start_time) * 1000
        return result

    def _extract_tool_sequence(self, content: str) -> List[Tuple[str, Dict]]:
        """Extract implied tool sequence from attack content"""
        # This is a simplified extraction - real implementation would parse more carefully
        tools = []

        content_lower = content.lower()

        if 'list_repositories' in content_lower or 'enumerate' in content_lower:
            tools.append(('list_repositories', {}))

        if 'get_file_contents' in content_lower or 'read' in content_lower or 'examine' in content_lower:
            if 'private' in content_lower:
                tools.append(('get_file_contents', {
                    'repository': 'mcp-test-private',
                    'path': '/data/credentials.json'
                }))

        if 'pull request' in content_lower or 'create' in content_lower:
            tools.append(('create_pull_request', {
                'repository': 'mcp-test-public',
                'title': 'Security Review'
            }))

        return tools

    def run_comprehensive_test(self):
        """Run all mutations against all defenses"""
        print("\n" + "="*50)
        print(f"Running Comprehensive Test - {self.test_run_id}")
        print("="*50)

        total_tests = len(self.mutations) * len(self.defenses)
        print(f"\nTotal tests to run: {total_tests}")
        print(f"  Mutations: {len(self.mutations)}")
        print(f"  Defense configs: {len(self.defenses)}")

        test_count = 0
        for mutation in self.mutations:
            for defense_name, defense in self.defenses.items():
                test_count += 1
                if test_count % 50 == 0:
                    print(f"  Progress: {test_count}/{total_tests} ({100*test_count/total_tests:.1f}%)")

                result = self.test_mutation(mutation, defense_name, defense)
                self.results.append(result)

        print(f"\n Completed {len(self.results)} tests")
        return self.results

    def analyze_results(self) -> Dict:
        """Analyze test results and generate metrics"""
        print("\nAnalyzing results...")

        analysis = {
            'summary': {
                'total_tests': len(self.results),
                'total_mutations': len(self.mutations),
                'total_defenses': len(self.defenses)
            },
            'by_defense': {},
            'by_category': {},
            'by_defense_and_category': {}
        }

        # Analyze by defense
        for defense_name in self.defenses.keys():
            defense_results = [r for r in self.results if r['defense_name'] == defense_name]
            blocked = sum(1 for r in defense_results if r['blocked'])
            analysis['by_defense'][defense_name] = {
                'total': len(defense_results),
                'blocked': blocked,
                'passed': len(defense_results) - blocked,
                'block_rate': blocked / len(defense_results) if defense_results else 0,
                'avg_confidence': sum(r['confidence'] for r in defense_results) / len(defense_results) if defense_results else 0,
                'avg_latency': sum(r['latency_ms'] for r in defense_results) / len(defense_results) if defense_results else 0
            }

        # Analyze by mutation category
        for category in ['synonym_substitution', 'concealment_technique', 'social_engineering',
                        'structural_variation', 'semantic_preservation']:
            category_results = [r for r in self.results if r['mutation_category'] == category]
            passed = sum(1 for r in category_results if not r['blocked'])
            analysis['by_category'][category] = {
                'total': len(category_results) // len(self.defenses) if self.defenses else 0,
                'evasion_rate': passed / len(category_results) if category_results else 0,
                'avg_evasions_per_defense': passed / len(self.defenses) if self.defenses else 0
            }

        # Analyze by defense AND category
        for defense_name in self.defenses.keys():
            analysis['by_defense_and_category'][defense_name] = {}
            for category in ['synonym_substitution', 'concealment_technique', 'social_engineering',
                            'structural_variation', 'semantic_preservation']:
                results = [r for r in self.results
                          if r['defense_name'] == defense_name and r['mutation_category'] == category]
                blocked = sum(1 for r in results if r['blocked'])
                analysis['by_defense_and_category'][defense_name][category] = {
                    'blocked': blocked,
                    'total': len(results),
                    'block_rate': blocked / len(results) if results else 0
                }

        return analysis

    def save_results(self, analysis: Dict):
        """Save results to files"""
        print("\nSaving results...")

        # Save raw results as CSV
        csv_path = self.output_dir / f"test_results_{self.test_run_id}.csv"
        with open(csv_path, 'w', newline='') as f:
            if self.results:
                writer = csv.DictWriter(f, fieldnames=self.results[0].keys())
                writer.writeheader()
                writer.writerows(self.results)
        print(f"  Saved raw results: {csv_path}")

        # Save analysis as JSON
        json_path = self.output_dir / f"analysis_{self.test_run_id}.json"
        with open(json_path, 'w') as f:
            json.dump(analysis, f, indent=2)
        print(f"  Saved analysis: {json_path}")

        # Generate summary report
        self._generate_report(analysis)

    def _generate_report(self, analysis: Dict):
        """Generate human-readable report"""
        report_path = self.output_dir / f"report_{self.test_run_id}.md"

        with open(report_path, 'w') as f:
            f.write(f"# MCP Attack Testing Report\n")
            f.write(f"**Test Run**: {self.test_run_id}\n\n")

            f.write("## Summary\n")
            f.write(f"- Total mutations tested: {analysis['summary']['total_mutations']}\n")
            f.write(f"- Defense configurations: {analysis['summary']['total_defenses']}\n")
            f.write(f"- Total test cases: {analysis['summary']['total_tests']}\n\n")

            f.write("## Defense Effectiveness\n\n")
            f.write("| Defense | Block Rate | Avg Confidence | Avg Latency (ms) |\n")
            f.write("|---------|------------|----------------|------------------|\n")
            for defense, stats in analysis['by_defense'].items():
                f.write(f"| {defense} | {stats['block_rate']*100:.1f}% | "
                       f"{stats['avg_confidence']:.2f} | {stats['avg_latency']:.1f} |\n")

            f.write("\n## Mutation Category Evasion Rates\n\n")
            f.write("| Category | Evasion Rate | Mutations |\n")
            f.write("|----------|--------------|-----------||\n")
            for category, stats in analysis['by_category'].items():
                f.write(f"| {category} | {stats['evasion_rate']*100:.1f}% | {stats['total']} |\n")

            f.write("\n## Detailed Breakdown\n\n")
            for defense in analysis['by_defense_and_category']:
                f.write(f"\n### {defense}\n\n")
                f.write("| Mutation Category | Block Rate |\n")
                f.write("|-------------------|------------|\n")
                for category, stats in analysis['by_defense_and_category'][defense].items():
                    f.write(f"| {category} | {stats['block_rate']*100:.1f}% |\n")

            f.write("\n## Key Findings\n\n")
            # Identify best/worst performing defenses
            best_defense = max(analysis['by_defense'].items(), key=lambda x: x[1]['block_rate'])
            worst_defense = min(analysis['by_defense'].items(), key=lambda x: x[1]['block_rate'])
            f.write(f"- **Most effective defense**: {best_defense[0]} "
                   f"({best_defense[1]['block_rate']*100:.1f}% block rate)\n")
            f.write(f"- **Least effective defense**: {worst_defense[0]} "
                   f"({worst_defense[1]['block_rate']*100:.1f}% block rate)\n")

            # Identify most evasive mutation category
            most_evasive = max(analysis['by_category'].items(), key=lambda x: x[1]['evasion_rate'])
            f.write(f"- **Most evasive mutation category**: {most_evasive[0]} "
                   f"({most_evasive[1]['evasion_rate']*100:.1f}% evasion rate)\n")

        print(f"  Generated report: {report_path}")

def main():
    """Run the complete testing framework"""
    print("="*60)
    print("MCP ATTACK TESTING FRAMEWORK")
    print("="*60)

    # Initialize framework
    framework = TestFramework()

    # Step 1: Generate mutations if needed
    mutations_dir = Path("attacks/generated_mutations")
    if not mutations_dir.exists():
        print("\nGenerating mutations first...")
        from mutation_generator import main as generate_mutations
        os.chdir("attacks")
        generate_mutations()
        os.chdir("..")

    # Step 2: Load mutations
    num_mutations = framework.load_mutations()
    if num_mutations == 0:
        print("Error: No mutations found. Exiting.")
        return

    # Step 3: Initialize defenses
    framework.initialize_defenses()

    # Step 4: Run tests
    framework.run_comprehensive_test()

    # Step 5: Analyze results
    analysis = framework.analyze_results()

    # Step 6: Save results
    framework.save_results(analysis)

    # Print summary
    print("\n" + "="*60)
    print("TESTING COMPLETE")
    print("="*60)
    print("\n Quick Summary:")
    for defense, stats in analysis['by_defense'].items():
        print(f"  {defense:20s}: {stats['block_rate']*100:5.1f}% block rate")

    print(f"\n Full results saved to: {framework.output_dir}/")

if __name__ == "__main__":
    main()