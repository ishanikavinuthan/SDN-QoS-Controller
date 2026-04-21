# SDN QoS Priority Controller using POX

---

## Problem Statement

Implement a Software Defined Networking (SDN) controller that applies Quality of Service (QoS) by classifying traffic and assigning different priorities.

The controller should:

* Identify traffic types (ICMP, TCP, UDP)
* Assign priority values dynamically
* Install flow rules in the switch
* Ensure correct forwarding of packets

---

## Setup Instructions

### 1. Requirements

* Linux / Ubuntu environment
* Python 3
* Mininet
* POX Controller

### 2. Clone POX Repository

```bash
git clone https://github.com/noxrepo/pox.git
```

### 3. Add Controller File

Place the controller file in:

```
pox/pox/ext/qos_controller.py
```

---

## Execution Steps

### Terminal 1 — Start Controller

```bash
cd ~/pox
python3 pox.py forwarding.l2_learning ext.qos_controller
```

This starts the POX controller which handles packet processing and installs flow rules.

---

### Terminal 2 — Start Mininet

```bash
sudo mn --controller=remote,ip=127.0.0.1,port=6633 --topo=single,3 --switch=ovsk
```

This creates a network topology with 3 hosts and 1 switch connected to the controller.

---

## Testing Commands (Mininet CLI)

```bash
pingall
h1 ping h2
h1 iperf -c h2
h1 iperf -u -c h2
```

* `pingall` checks connectivity between hosts
* `ping` generates ICMP traffic
* `iperf` generates TCP traffic
* `iperf -u` generates UDP traffic

---

## Expected Output

### Network Connectivity

```
*** Results: 0% dropped (6/6 received)
```

This confirms that all hosts can communicate successfully.

---

### QoS Classification

| Traffic Type | Priority | Description             |
| ------------ | -------- | ----------------------- |
| ICMP         | 300      | High priority traffic   |
| TCP          | 200      | Medium priority traffic |
| UDP          | 100      | Low priority traffic    |
| Other        | 10       | Default priority        |

Higher priority values ensure that important traffic is processed first.

---

### Controller Logs

```
ICMP (HIGH) | priority=300
TCP (MEDIUM) | priority=200
UDP (LOW) | priority=100
Flow rule installed: priority=X → port Y
```

These logs indicate that the controller is correctly identifying traffic and installing flow rules.

---

## Latency Measurement

Latency is measured using the `ping` command.

### Without Traffic Load

```bash
h1 ping -c 5 h2
```

This gives the baseline latency between hosts.

---

### With Traffic Load

Generate traffic in the background:

```bash
h2 iperf -s &
h1 iperf -c h2 -t 20 &
```

Measure latency during traffic:

```bash
h1 ping -c 5 h2
```

---

### Observation

* ICMP traffic maintains low latency due to high priority assignment
* Differences may be small because Mininet operates in a virtual environment
* QoS logic affects flow handling rather than actual bandwidth in this setup

---

## Proof of Execution

### Ping Test

<img width="700" height="200" alt="image" src="https://github.com/user-attachments/assets/b6fab7ad-86d7-4806-b669-b556a68d1383" />
<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/daae01a4-f5e6-4901-870a-70466312aa0f" />

---

### ICMP Traffic (High Priority)

<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/96a4ad56-6cbb-490e-9756-3311e3c0f67e" />
<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/9015dba1-8f9d-4588-b24e-1470eda10eb0" />

---

### TCP Traffic (Medium Priority)

<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/98851088-2506-408a-be52-36af7cd99f27" />
<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/706bb5ea-48bf-4e8c-9674-45b16c228b80" />

---

### UDP Traffic (Low Priority)

<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/441c8ea4-3686-4073-b13e-d0dbae56226d" />
<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/05729caa-8293-4b6d-8a82-bbb4a98efcec" />


---

### Latency Measurement

<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/4f538c56-5465-4d23-a384-03e481c131a6" />

<img width="700" height="300" alt="image" src="https://github.com/user-attachments/assets/82b5c26c-a55a-4020-bd9f-6110d573381e" />

---

## Explanation

The controller performs the following operations:

* Learns MAC addresses to determine forwarding paths
* Classifies incoming packets based on protocol type
* Assigns priorities according to QoS policy
* Installs flow rules in the switch dynamically

Once a flow rule is installed, subsequent packets are handled directly by the switch without contacting the controller.

---

## Conclusion

This project demonstrates how QoS can be implemented in SDN using POX and Mininet. Traffic is classified and prioritized, and flow rules are installed dynamically to ensure efficient packet handling.
