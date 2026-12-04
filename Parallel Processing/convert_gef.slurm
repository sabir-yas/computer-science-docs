#!/bin/bash

#SBATCH --account=amc-general

#SBATCH --time=4:00:00

#SBATCH --qos=normal

#SBATCH --partition=amilan

#SBATCH --nodes=1

#SBATCH --cpus-per-task=16

#SBATCH --mem=64G

#SBATCH --job-name=gef2punkst

#SBATCH --output=logs/%x.%j.out

#SBATCH --error=logs/%x.%j.err

#SBATCH --mail-type=BEGIN,END,FAIL

#SBATCH --mail-user=yaseer.a.sabir@cuanschutz.edu

# Activate your venv

# source ~/my_project/venv/bin/activate

# Run the conversion

python /scratch/alpine/ysabir@xsede.org/gef_to_punkst.py \

    /scratch/alpine/ysabir@xsede.org/sampledata.gef \

    /scratch/alpine/ysabir@xsede.org/output/


