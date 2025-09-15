#!/usr/bin/env python
# =============================================================================
# 16S rRNA Amplicon Sequencing Analysis Pipeline
# =============================================================================
#
# Author: Gemini
# Date: September 15, 2025
#
# Description:
# This script automates a standard 16S rRNA analysis workflow using QIIME 2.
# It is designed to be run from the command line and takes user-provided
# data files as input. The pipeline performs the following steps:
#   1. Quality control and denoising with DADA2 to generate ASVs.
#   2. Generation of a feature table and representative sequences.
#   3. Phylogenetic tree construction.
#   4. Alpha and Beta diversity analysis.
#   5. Taxonomic classification and visualization.
#
# =============================================================================

import subprocess
import argparse
import os
import sys

def run_command(command):
    """A helper function to run a command and check for errors."""
    print(f"Executing command: {' '.join(command)}")
    try:
        subprocess.run(command, check=True, text=True, capture_output=True)
        print("Command finished successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Error executing command: {' '.join(command)}")
        print(f"Return Code: {e.returncode}")
        print(f"Standard Output:\n{e.stdout}")
        print(f"Standard Error:\n{e.stderr}")
        sys.exit(1) # Exit the script if a command fails

def main():
    parser = argparse.ArgumentParser(description="A QIIME 2 pipeline for 16S rRNA amplicon sequencing data.")
    
    # Input files
    parser.add_argument("--input-seqs", required=True, help="Path to the demultiplexed sequences (.qza file).")
    parser.add_argument("--metadata", required=True, help="Path to the sample metadata file (.tsv format).")
    parser.add_argument("--classifier", required=True, help="Path to the pre-trained taxonomic classifier (.qza file).")
    
    # Output directory
    parser.add_argument("--output-dir", required=True, help="Directory to save all output files.")

    # DADA2 parameters
    parser.add_argument("--trunc-len", type=int, required=True, help="Truncation length for DADA2 denoising.")
    parser.add_argument("--trim-left", type=int, default=0, help="Position to trim from the 5' end of reads. (Default: 0)")

    # Diversity analysis parameters
    parser.add_argument("--sampling-depth", type=int, required=True, help="Rarefaction depth for diversity core metrics.")
    parser.add_argument("--diversity-metadata-column", required=True, help="Metadata column to use for diversity group comparisons (e.g., 'treatment-group').")

    args = parser.parse_args()

    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)

    # --- Step 1: DADA2 Denoising and ASV Generation ---
    print("\n" + "="*50)
    print("STEP 1: Starting DADA2 Denoising and ASV Generation")
    print("="*50 + "\n")
    
    table_path = os.path.join(args.output_dir, "table-dada2.qza")
    rep_seqs_path = os.path.join(args.output_dir, "rep-seqs-dada2.qza")
    stats_path = os.path.join(args.output_dir, "stats-dada2.qza")
    
    dada2_command = [
        "qiime", "dada2", "denoise-single",
        "--i-demultiplexed-seqs", args.input_seqs,
        "--p-trim-left", str(args.trim_left),
        "--p-trunc-len", str(args.trunc_len),
        "--o-representative-sequences", rep_seqs_path,
        "--o-table", table_path,
        "--o-denoising-stats", stats_path
    ]
    run_command(dada2_command)

    # --- Step 2: Feature Table and Phylogenetic Tree ---
    print("\n" + "="*50)
    print("STEP 2: Generating Feature Table Summary and Phylogenetic Tree")
    print("="*50 + "\n")
    
    rooted_tree_path = os.path.join(args.output_dir, "rooted-tree.qza")
    
    tree_command = [
        "qiime", "phylogeny", "align-to-tree-mafft-fasttree",
        "--i-sequences", rep_seqs_path,
        "--o-alignment", os.path.join(args.output_dir, "aligned-rep-seqs.qza"),
        "--o-masked-alignment", os.path.join(args.output_dir, "masked-aligned-rep-seqs.qza"),
        "--o-tree", os.path.join(args.output_dir, "unrooted-tree.qza"),
        "--o-rooted-tree", rooted_tree_path
    ]
    run_command(tree_command)

    # --- Step 3: Diversity Analysis ---
    print("\n" + "="*50)
    print("STEP 3: Running Diversity Analysis")
    print("="*50 + "\n")
    
    core_metrics_dir = os.path.join(args.output_dir, "core-metrics-results")
    
    diversity_command = [
        "qiime", "diversity", "core-metrics-phylogenetic",
        "--i-phylogeny", rooted_tree_path,
        "--i-table", table_path,
        "--p-sampling-depth", str(args.sampling_depth),
        "--m-metadata-file", args.metadata,
        "--output-dir", core_metrics_dir
    ]
    run_command(diversity_command)
    
    # Alpha diversity significance
    alpha_viz_path = os.path.join(core_metrics_dir, "shannon-group-significance.qzv")
    alpha_sig_command = [
        "qiime", "diversity", "alpha-group-significance",
        "--i-alpha-diversity", os.path.join(core_metrics_dir, "shannon_vector.qza"),
        "--m-metadata-file", args.metadata,
        "--o-visualization", alpha_viz_path
    ]
    run_command(alpha_sig_command)
    
    # Beta diversity significance
    beta_viz_path = os.path.join(core_metrics_dir, "bray-curtis-group-significance.qzv")
    beta_sig_command = [
        "qiime", "diversity", "beta-group-significance",
        "--i-distance-matrix", os.path.join(core_metrics_dir, "bray_curtis_distance_matrix.qza"),
        "--m-metadata-file", args.metadata,
        "--m-metadata-column", args.diversity_metadata_column,
        "--o-visualization", beta_viz_path,
        "--p-pairwise"
    ]
    run_command(beta_sig_command)

    # --- Step 4: Taxonomic Analysis ---
    print("\n" + "="*50)
    print("STEP 4: Performing Taxonomic Analysis")
    print("="*50 + "\n")

    taxonomy_path = os.path.join(args.output_dir, "taxonomy.qza")
    taxa_barplot_path = os.path.join(args.output_dir, "taxa-bar-plots.qzv")

    classify_command = [
        "qiime", "feature-classifier", "classify-sklearn",
        "--i-classifier", args.classifier,
        "--i-reads", rep_seqs_path,
        "--o-classification", taxonomy_path
    ]
    run_command(classify_command)

    barplot_command = [
        "qiime", "taxa", "barplot",
        "--i-table", table_path,
        "--i-taxonomy", taxonomy_path,
        "--m-metadata-file", args.metadata,
        "--o-visualization", taxa_barplot_path
    ]
    run_command(barplot_command)

    print("\n" + "="*50)
    print("Pipeline finished successfully!")
    print(f"All results are saved in: {args.output_dir}")
    print(f"To view visualizations (.qzv files), use https://view.qiime2.org")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()
