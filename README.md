# Corex

**A 3-node SLURM HPC platform with a web portal, fair-share between teams, quotas, MPI and live monitoring, built entirely from code.**

One controller and two compute nodes run as VirtualBox VMs, created by Vagrant and configured by Ansible roles. The controller schedules jobs with `slurmctld`, records every job in MariaDB through `slurmdbd`, and shares `/shared` over NFS. The compute nodes run the jobs with `slurmd`, and MUNGE signs every message between them. Two teams share the cluster under fair-share priority and QOS limits, MPI programs run across both nodes. Users work from the browser through the Open OnDemand portal, and a Grafana dashboard shows the queue live.

![Vagrant](https://img.shields.io/badge/Vagrant-VirtualBox-2563EB?logo=vagrant&logoColor=white)
![Ansible](https://img.shields.io/badge/Ansible-8%20roles-EE0000?logo=ansible&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04-E95420?logo=ubuntu&logoColor=white)
![SLURM](https://img.shields.io/badge/SLURM-21.08-0B7285)
![MariaDB](https://img.shields.io/badge/slurmdbd-MariaDB-003545?logo=mariadb&logoColor=white)
![Open MPI](https://img.shields.io/badge/Open%20MPI-4.1-6F42C1)
![Open OnDemand](https://img.shields.io/badge/Open%20OnDemand-4.1-1F6FB2)
![Grafana](https://img.shields.io/badge/Grafana-%2B%20Prometheus-F46800?logo=grafana&logoColor=white)

> **Subject:** setting up a platform to manage and schedule HPC compute resources with SLURM.

## Architecture

| VM | IP | RAM | Runs |
|---|---|---|---|
| **slurm-master** | 192.168.56.10 | 3 GB | `slurmctld`, `slurmdbd` + MariaDB, NFS server, MUNGE, Open OnDemand, Prometheus, Grafana |
| **slurm-node1** | 192.168.56.11 | 1.5 GB | `slurmd`, NFS client, MUNGE, node-exporter |
| **slurm-node2** | 192.168.56.12 | 1.5 GB | `slurmd`, NFS client, MUNGE, node-exporter |

| Component | Role in the cluster |
|---|---|
| **MUNGE** | One shared secret key: every SLURM message is signed and checked |
| **NFS** | `/shared` lives on the master and is mounted on the nodes, so jobs read and write the same files everywhere |
| **slurmctld / slurmd** | The scheduler keeps the queue and sends each job to a free CPU on a node |
| **slurmdbd + MariaDB** | Records every job: user, team, node, duration |
| **Fair-share + QOS** | The team that used less goes first; a QOS caps how many jobs a user runs at once |
| **Open MPI** | One program split into processes that run on both nodes |
| **Open OnDemand** | Web portal: users log in, submit jobs, follow them and open their files from the browser |
| **Prometheus + Grafana** | Live charts of jobs, CPUs, memory and team usage |

**Users and teams** (same UID on every VM, password `Corex2026!`):

| Team | Users | Limit |
|---|---|---|
| `lab-ai` | `ahmed`, `yassine` | `yassine`: max 2 running jobs (QOS `limited`) |
| `lab-devops` | `ali`, `karim` | none |

## Platform in Action

<table>
  <tr>
    <td align="center" width="50%">
      <img src="screenshots/ood-dashboard.png" alt="Open OnDemand dashboard">
      <br><b>Open OnDemand Dashboard</b>
      <br>Single web entry point after logging in with a Linux account (PAM over HTTPS)
    </td>
    <td align="center" width="50%">
      <img src="screenshots/ood-files.png" alt="Open OnDemand Files">
      <br><b>Files in the Browser</b>
      <br>The user's <code>/shared/ahmed</code> folder, with job and MPI results written by the compute nodes
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="screenshots/ood-job-composer.png" alt="Job Composer">
      <br><b>One-Click Submission with Job Composer</b>
      <br>A job created from the default template and submitted to SLURM as job <code>86</code>
    </td>
    <td align="center" width="50%">
      <img src="screenshots/ood-active-jobs.png" alt="Active Jobs">
      <br><b>Active Jobs</b>
      <br>The web version of <code>squeue</code>: jobs of the 4 users with their team account, partition and state
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="screenshots/grafana-dashboard.png" alt="Grafana SLURM dashboard" width="80%">
      <br><b>Live SLURM Monitoring in Grafana</b>
      <br>4 CPUs full, 21 jobs waiting, and fair-share at work: <code>lab-devops</code> runs first because <code>lab-ai</code> used more before
    </td>
  </tr>
</table>

## Requirements

| | |
|---|---|
| Host | 8 GB RAM minimum (the VMs use about 6 GB), 4 CPU threads with virtualization on |
| Software | VirtualBox 7, Vagrant 2.4, Ansible (with `ansible.posix` and `community.general`) |
| Box | `vagrant box add bento/ubuntu-22.04 --provider virtualbox` |

## Quick start

**1. Create and configure the cluster** (10–20 minutes the first time):

```bash
vagrant up
```

Vagrant creates the 3 VMs, then runs the Ansible playbook on all of them. The recap must show `failed=0` for each VM.

**2. Check it works**, from `ansible/`:

```bash
ansible cluster -m ping
```
```bash
ansible slurm-master -a "sinfo"
```

```
PARTITION AVAIL  TIMELIMIT  NODES  STATE NODELIST
debug*       up      30:00      2   idle slurm-node[1-2]
long         up 1-00:00:00      2   idle slurm-node[1-2]
```

**3. Open the web interfaces:**

| | URL | Login |
|---|---|---|
| Open OnDemand portal | https://192.168.56.10 | a user, e.g. `ahmed` / `Corex2026!` (accept the self-signed certificate) |
| Grafana dashboard | http://192.168.56.10:3000 | none needed to view |

**Re-run one part only** with its tag:

```bash
ansible-playbook site.yml --tags slurm
```

## Using the cluster

Log in as a user and work in your shared folder:

```bash
vagrant ssh slurm-master
```
```bash
sudo -iu ahmed
```
```bash
cd /shared/ahmed
```

A job script, `job.sh`:

```bash
#!/bin/bash
#SBATCH --job-name=hello
#SBATCH --mem=100M
#SBATCH --time=00:02:00
#SBATCH --output=hello_%j.txt

echo "Hello from $(hostname), I am $(whoami)"
sleep 30
```

| Command | What it does |
|---|---|
| `sbatch job.sh` | submit the job; `hello_<id>.txt` appears in `/shared/ahmed` |
| `sbatch --array=1-10 job.sh` | 10 jobs at once: 4 run (2 nodes × 2 CPUs), 6 wait |
| `squeue` | the queue (`R` running, `PD` pending, with the reason) |
| `srun -N2 hostname` | run a command on both nodes now |
| `sbatch --partition=long job.sh` | use the `long` partition (1 day max instead of 30 min) |
| `scancel <id>` | cancel a job |
| `sacct -a` | history of every job, from the database |

## Fair-share and quotas

**Fair-share:** after `ahmed` (lab-ai) used the cluster, a new job from `ali` (lab-devops) gets a much higher priority, so it starts first:

| User | Team | Priority (`sprio`) |
|---|---|---|
| ahmed | lab-ai (used a lot) | 2000 |
| ali | lab-devops (used nothing) | **10000** → runs first |

**Quota:** `yassine` is held at 2 running jobs even when CPUs are free:

```
JOBID     USER     ST  REASON
17_1      yassine  R   None
17_2      yassine  R   None
17_[3-5]  yassine  PD  QOSMaxJobsPerUserLimit
```

Check with `sprio`, `sshare -a` and `sacctmgr show qos`.

## MPI across two nodes

```bash
sbatch /shared/examples/mpi_hello.sh
```
```
Hello from rank 0 of 4 on slurm-node1
Hello from rank 1 of 4 on slurm-node1
Hello from rank 2 of 4 on slurm-node2
Hello from rank 3 of 4 on slurm-node2
```

Computing π with `mpi_pi.sh` (1 billion steps):

| Processes | Nodes | Time | Speedup |
|---|---|---|---|
| 1 | 1 | 0.98 s | 1× |
| 2 | 1 | 0.49 s | 2× |
| 4 | 2 | 0.28 s | **3.5×** |

## Web portal (Open OnDemand)

Open OnDemand is the platform's front door: a website where users work with the cluster **without the command line**. It does not schedule anything itself; it runs `sbatch`, `squeue` and `scancel` **as the logged-in user**, so fair-share, QOS limits and accounting apply exactly as in a terminal.

```
Browser ──HTTPS──► Apache (login with the Linux password, PAM)
                     └─► a small web server for that user only
                           └─► sbatch / squeue / scancel ──► slurmctld ──► slurmd on the nodes
```

### 1. Log in

Open **https://192.168.56.10** (plain `http://` redirects there).

1. The certificate is self-signed, so the browser shows a warning the first time: click **Advanced → Continue to 192.168.56.10**.
2. Log in with a cluster account, for example `ahmed` / `Corex2026!`.

The top menu has everything: **Files**, **Jobs**, **Clusters** (a shell in the browser), and **Log Out**.

### 2. Files: your folders in the browser

**Files → /shared/ahmed** (or **Home Directory**). From here you can open, edit, upload and download files, create folders, or open a terminal in this folder. Job results written to `/shared` by the compute nodes show up here.

### 3. Submit a job: Job Composer

**Jobs → Job Composer**

1. **New Job → From Default Template** creates a job folder with a script `main_job.sh`.
2. **Open Editor** (right panel) to change the script, for example add `#SBATCH --time=00:05:00` or the command to run. **Job Options** sets the name and the account.
3. Click **Submit**. The status becomes **Queued**, then **Running**, then **Completed**, and the SLURM job ID appears.
4. **Stop** cancels it; **Delete** removes the job folder.

### 4. Follow jobs: Active Jobs

**Jobs → Active Jobs** is the web version of `squeue`. Switch **Your Jobs / All Jobs** at the top right, click **>** on a row for the details (node, times, working directory), and use the red bin to cancel one of **your** jobs (you cannot cancel other users' jobs).

### 5. Shell in the browser

**Clusters → Corex Shell Access** opens a terminal on `slurm-master` as your user (log in with the same password). Everything from [Using the cluster](#using-the-cluster) works there: `sinfo`, `sbatch`, `sacct`…

| In the portal | Same as |
|---|---|
| Files | `ls`, `nano`, `scp` |
| Job Composer → Submit | `sbatch job.sh` |
| Active Jobs | `squeue` |
| Active Jobs → bin icon / Job Composer → Stop | `scancel <id>` |
| Clusters → Shell | `ssh` |

## Monitoring (Grafana)

Open **http://192.168.56.10:3000**. The SLURM dashboard is the home page, refreshes every 5 s, and needs no login to view.

In the screenshot in [Platform in Action](#platform-in-action), the 4 users submitted at the same time: the 4 CPUs are full (100 %) and 21 jobs wait. **Running jobs per team** shows fair-share at work: lab-devops (yellow) ran first, and lab-ai got the CPUs only after, because lab-ai had used more before (**Past usage per team**).

| Panel | Tells you |
|---|---|
| Nodes up · Running · Pending · CPUs allocated | the state of the cluster right now |
| Jobs over time | how the queue grows and empties |
| CPU / Memory per node | how busy each machine is |
| Running jobs per team · Past usage per team | fair-share between `lab-ai` and `lab-devops` |
| Jobs per user | who uses the cluster |

```
squeue / sinfo / sshare ─► slurm-metrics.sh ─► node-exporter ─► Prometheus ─► Grafana
                           (every 15 s)        (:9100)          (:9090)       (:3000)
```

## Ansible roles

| Role | Tag | Runs on | Does |
|---|---|---|---|
| `common` | `common` | all | `/etc/hosts`, time sync, users with fixed UIDs |
| `munge` | `munge` | all | creates the key on the master, copies it to the nodes |
| `nfs` | `nfs` | all | master exports `/shared`, nodes mount it |
| `slurm` | `slurm` | all | `slurm.conf` from each node's real CPUs and RAM, `slurmctld`, `slurmd` |
| `accounting` | `accounting` | master | MariaDB, `slurmdbd`, teams, users, QOS |
| `mpi` | `mpi` | all | Open MPI and the example programs |
| `monitoring` | `monitoring` | all | node-exporter, SLURM metrics, Prometheus, Grafana |
| `ondemand` | `ondemand` | master | Open OnDemand 4.1 over HTTPS, login with Linux accounts (PAM), cluster `corex`, Job Composer database per user |

Running the playbook again changes nothing (`changed=0`).

```
Vagrantfile                 the 3 VMs: names, IPs, RAM
ansible/
├── inventory.ini           controller and compute groups
├── site.yml                one play per role, each with a tag
├── group_vars/all.yml      users, teams, partitions, QOS, passwords
└── roles/<role>/tasks/main.yml
```

**To add a user**, add a line to `users:` in `group_vars/all.yml`, for example `{ name: sara, id: 2005, team: lab-ai }`, then run `ansible-playbook site.yml`.

**Lab passwords** (in `group_vars/all.yml`): users `Corex2026!`, Grafana `admin` / `Grafana2026!`, database `slurm` / `SlurmDb2026!`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `No inventory was parsed` | run Ansible from `ansible/` |
| `UNREACHABLE` | a VM is off: `vagrant status`, then `vagrant up` |
| Node `down` or `drain` | `sudo scontrol update nodename=slurm-node1 state=resume` |
| `Munge decode failed` | `ansible-playbook site.yml --tags munge` |
| Job stays `PD` | read the reason in `squeue`: `Resources`, `Priority` or `QOSMaxJobsPerUserLimit` |
| A service fails | `sudo journalctl -u slurmctld -n 50`, logs in `/var/log/slurm/` |
| Grafana shows "No data" | wait 15 s; check `systemctl status slurm-metrics.timer` |
| Portal shows the Apache default page | `sudo /opt/ood/ood-portal-generator/sbin/update_ood_portal`, then `sudo systemctl restart apache2` |
| Portal login refused | check the user's password with `su - ahmed`; logs in `/var/log/apache2/error.log` |
| Job Composer: "something went wrong" or "change was rejected" | use **https://**; for one user, delete `~/ondemand/data/sys/myjobs` and run `ansible-playbook site.yml --tags ondemand` |
