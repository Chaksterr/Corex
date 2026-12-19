#!/bin/bash
#SBATCH --job-name=hello
#SBATCH --mem=100M
#SBATCH --time=00:02:00
#SBATCH --output=hello_%j.txt

echo "Hello from $(hostname), I am $(whoami)"
sleep 30
