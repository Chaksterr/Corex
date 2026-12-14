# -*- mode: ruby -*-
# SLURM cluster: 1 controller + 2 compute nodes

BOX  = "bento/ubuntu-22.04"
CPUS = 2

NODES = [
  { name: "slurm-master", ip: "192.168.56.10", memory: 3072 },
  { name: "slurm-node1",  ip: "192.168.56.11", memory: 1536 },
  { name: "slurm-node2",  ip: "192.168.56.12", memory: 1536 },
]

Vagrant.configure("2") do |config|
  config.vm.box              = BOX
  config.vm.box_check_update = false

  NODES.each do |node|
    config.vm.define node[:name] do |vm|
      vm.vm.hostname = node[:name]
      vm.vm.network "private_network", ip: node[:ip]

      vm.vm.provider "virtualbox" do |vb|
        vb.name   = node[:name]
        vb.memory = node[:memory]
        vb.cpus   = CPUS
      end

      # Ansible runs once, after the last VM is up, on all VMs
      if node == NODES.last
        vm.vm.provision "ansible" do |ansible|
          ansible.compatibility_mode = "2.0"
          ansible.config_file        = "ansible/ansible.cfg"
          ansible.playbook           = "ansible/site.yml"
          ansible.inventory_path     = "ansible/inventory.ini"
          ansible.limit              = "all"
        end
      end
    end
  end
end
