#!/bin/bash

#SBATCH --job-name=build_onetbb

#SBATCH --account=amc-general           # your account

#SBATCH --partition=amilan         # correct build partition

#SBATCH --qos=normal

#SBATCH --nodes=1

#SBATCH --ntasks=1

#SBATCH --cpus-per-task=4

#SBATCH --mem=16G

#SBATCH --time=02:00:00

#SBATCH --output=build_onetbb.out

#SBATCH --error=build_onetbb.err

#SBATCH --mail-user=yaseer.a.sabir@cuanschutz.edu

#SBATCH --mail-type=END,FAIL



# Load Alpine environment

module load slurm

module load cmake/3.31.0

# Install prefix in your project space

PREFIX=/projects/ysabir@xsede.org/onetbb



mkdir -p $PREFIX

cd /projects/ysabir@xsede.org



# Clone TBB if not already present

if [ ! -d oneTBB ]; then

    git clone https://github.com/oneapi-src/oneTBB.git

fi



cd oneTBB

mkdir -p build && cd build



# Configure (disable tests to save time/space)

cmake .. \

  -DCMAKE_BUILD_TYPE=Release \

  -DCMAKE_INSTALL_PREFIX=$PREFIX \

  -DCMAKE_INSTALL_LIBDIR=lib \

  -DTBB_TEST=OFF



# Build with limited parallelism

cmake --build . --parallel 4



# Install into $PREFIX

cmake --install . --prefix $PREFIX


