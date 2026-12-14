#!/bin/bash
#SBATCH --job-name=mpi-hello
#SBATCH --nodes=2                 # use 2 machines
#SBATCH --ntasks=4                # 4 MPI processes in total
#SBATCH --mem-per-cpu=100M
#SBATCH --time=00:05:00
#SBATCH --output=mpi_hello_%j.txt

mpirun /shared/examples/mpi_hello
