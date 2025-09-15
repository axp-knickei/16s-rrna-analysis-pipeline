# **16S rRNA Amplicon Sequencing Analysis Pipeline**

This repository contains a Python script to automate a standard 16S rRNA analysis workflow using QIIME 2\. This pipeline performs quality control, denoising (with DADA2), phylogenetic tree construction, diversity analysis, and taxonomic classification.

It is designed to be run from the command line, making it a reusable and adaptable tool for microbiome analysis projects.

## **Prerequisites**

Before you begin, ensure you have the following installed:

1. A Unix-like environment (Linux, macOS, or Windows Subsystem for Linux \- WSL).  
2. **Miniconda** or **Anaconda**. You can download it [here](https://docs.conda.io/en/latest/miniconda.html).

## **⚙️ Installation**

All analysis is performed within a dedicated Conda environment. This ensures all software dependencies are managed correctly.

**1\. Clone this Repository (Optional)**

If you want to have the script locally:

git clone \<your-repository-url\>  
cd \<your-repository-name\>

Otherwise, you can just download the run\_pipeline.py script.

**2\. Install the QIIME 2 Environment**

This command downloads the official QIIME 2 environment file and creates the conda environment. This step can take 15-20 minutes.

wget \[https://data.qiime2.org/distro/core/qiime2-2023.9-py38-linux-conda.yml\](https://data.qiime2.org/distro/core/qiime2-2023.9-py38-linux-conda.yml)  
conda env create \-n qiime2-env \--file qiime2-2023.9-py38-linux-conda.yml

**3\. Activate the Environment**

You must activate this environment **every time** you want to run the pipeline.

conda activate qiime2-env

**4\. Download the Taxonomic Classifier**

For taxonomic assignment, you need a pre-trained classifier. We will use the SILVA database classifier. This is a large file and will take some time to download. It's recommended to download it once and store it in a central location.

wget \-O "silva-138-99-nb-classifier.qza" "\[https://data.qiime2.org/2023.9/common/silva-138-99-nb-classifier.qza\](https://data.qiime2.org/2023.9/common/silva-138-99-nb-classifier.qza)"

## **🚀 Usage**

The script is run from your terminal. Make sure your QIIME 2 conda environment is activated (conda activate qiime2-env).

Here is the basic command structure:

python run\_pipeline.py \\  
  \--input-seqs path/to/your/sequences.qza \\  
  \--metadata path/to/your/metadata.tsv \\  
  \--classifier path/to/your/silva-138-99-nb-classifier.qza \\  
  \--output-dir path/to/your/results\_directory \\  
  \--trunc-len 120 \\  
  \--sampling-depth 1000 \\  
  \--diversity-metadata-column "treatment-group"

### **Argument Explanations**

* \--input-seqs: (Required) Path to your demultiplexed sequences artifact (.qza).  
* \--metadata: (Required) Path to your sample metadata file in TSV format.  
* \--classifier: (Required) Path to the pre-trained taxonomic classifier you downloaded.  
* \--output-dir: (Required) The directory where all results will be saved.  
* \--trunc-len: (Required) The length at which to truncate reads during DADA2 denoising. You should determine this value by inspecting the quality plots of your data.  
* \--sampling-depth: (Required) The rarefaction depth for diversity analyses. This should be chosen based on the feature table summary to retain the maximum number of samples without being biased by sequencing depth.  
* \--diversity-metadata-column: (Required) The name of the column in your metadata file that you want to use for group comparisons in diversity tests (e.g., 'body-site', 'treatment').  
* \--trim-left: (Optional) Position to trim from the 5' end of the reads. Defaults to 0\.

## **📂 Output**

All results will be saved in the directory specified by \--output-dir. Key files include:

* table-dada2.qza: The final ASV abundance table.  
* rep-seqs-dada2.qza: The representative sequences for each ASV.  
* rooted-tree.qza: The phylogenetic tree of your ASVs.  
* taxonomy.qza: The taxonomic assignments for each ASV.  
* taxa-bar-plots.qzv: An interactive visualization of the taxonomic composition of your samples.  
* core-metrics-results/: A directory containing alpha and beta diversity results, including PCoA plots and statistical tests.

### **Viewing Results**

QIIME 2 visualization files (.qzv) are interactive. To view them, drag and drop the file onto the [**QIIME 2 View website**](https://view.qiime2.org).