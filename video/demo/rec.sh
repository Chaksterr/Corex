#!/bin/bash
# rec.sh <scene> <out.cast> [cols rows]: records a scene on slurm-master with asciinema
cd /home/abid/Documents/Corex
K=.vagrant/machines/slurm-master/virtualbox/private_key
script -qfc "stty cols ${3:-100} rows ${4:-26}; asciinema rec -q --overwrite -c \"ssh -tt -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -i $K vagrant@192.168.56.10 'bash /vagrant/video/demo/drive.sh /vagrant/video/demo/$1'\" $2" /dev/null < /dev/null
