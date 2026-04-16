# Software Defined Networking (SDN) Project using Ryu & Mininet

## Overview

This project demonstrates a simple Software Defined Networking (SDN)
implementation using: - Ryu Controller (OpenFlow 1.3) - Mininet Network
Emulator

The project builds a custom L2 switch controller with: - ARP handling -
ICMP-based path tracing - Dynamic flow rule installation - Shortest path
routing using BFS

------------------------------------------------------------------------

## Project Structure

    .
    ├── controller.py   # Ryu SDN controller
    ├── topology.py     # Mininet topology script

------------------------------------------------------------------------

## Features

### 1. Custom L2 Switch Controller

-   Built using Ryu framework
-   Handles ARP packets and installs flow rules
-   Maintains host-to-port mapping

### 2. Path Discovery (Core Logic)

-   Uses BFS (Breadth First Search)
-   Computes shortest path between switches
-   Displays full path from source host to destination host

### 3. ICMP Packet Handling

-   Detects ping (ICMP) traffic
-   Triggers path computation
-   Prints full traversal path

### 4. Static Topology Mapping

-   Switch graph is predefined
-   Host locations are mapped manually

------------------------------------------------------------------------

## Network Topology

Tree topology:

        s1
       /  \
     s2    s3
    /  \     \
   h1  h2    h3
  

------------------------------------------------------------------------

## Requirements

Install the following:

-   Python3
-   Mininet
-   Ryu Controller
-   OpenFlow

------------------------------------------------------------------------

## Installation

### Install Mininet

    sudo apt install mininet

### Install Ryu

    pip install ryu

------------------------------------------------------------------------

## How to Run

### Step 1: Start Ryu Controller

    ryu-manager controller.py

### Step 2: Run Mininet Topology

    sudo python3 topology.py

### Step 3: Test Connectivity

Inside Mininet CLI:

    h1 ping h3

------------------------------------------------------------------------

## Output

The controller prints path tracing:

    ICMP Packet: 10.0.0.1 -> 10.0.0.3

    === FULL PATH TRACE ===
    h1 -> s2 -> s1 -> s3 -> h3
    =======================

------------------------------------------------------------------------

## Key Concepts Used

-   Software Defined Networking (SDN)
-   OpenFlow Protocol (v1.3)
-   Ryu Controller Framework
-   Mininet Emulation
-   Breadth First Search (BFS)
-   Flow Table Management

------------------------------------------------------------------------

## Future Improvements

-   Dynamic topology discovery
-   Load balancing
-   Fault tolerance
-   GUI-based visualization

------------------------------------------------------------------------

## Author

Piyush A Patel
