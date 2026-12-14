#!/bin/bash
#SBATCH --job-name=mpi-pi
#SBATCH --nodes=2                 # change with: sbatch -N 1 -n 1 mpi_pi.sh
#SBATCH --ntasks=4
#SBATCH --mem-per-cpu=100M
#SBATCH --time=00:10:00
#SBATCH --output=mpi_pi_%j.txt

mpirun /shared/examples/mpi_pi
