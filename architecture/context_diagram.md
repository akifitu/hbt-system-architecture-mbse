# TCN System Context Diagram
## Tactical Communications Node — System Boundary and External Actors
**Version:** 1.0 | **Status:** Baselined

---

## 1. Overview

The context diagram defines the system boundary of the Tactical Communications
Node (TCN) and identifies all external actors and interfaces. The TCN is the
system-of-interest (SoI); everything outside the dashed boundary is external.

---

## 2. Context Diagram (Mermaid)

```mermaid
graph TB
    %% ─── External Actors ───────────────────────────────────
    OP["👤 Operator\n(Forward Observer / RTO)"]
    HQ["🏛️ HQ Communications Node\n(Battalion / Brigade)"]
    RN["📡 Radio Net\n(Adjacent Units / Relay Nodes)"]
    GPS["🛰️ GPS Satellite Constellation\n(GPS / GNSS)"]
    SKL["🔑 AN/PYQ-10 Fill Device\n(COMSEC Key Loader)"]
    PWR["⚡ Power Source\n(Vehicle 28VDC / BA-5590 Battery)"]
    TACLAN["🖥️ TACLAN Network\n(Command Systems / BFT)"]

    %% ─── System of Interest ────────────────────────────────
    subgraph TCN ["═══ TACTICAL COMMUNICATIONS NODE (System Boundary) ═══"]
        direction TB
        RADIO["📻 Radio Subsystem"]
        ROUTER["🔀 Routing Subsystem"]
        VOIP["🎙️ VoIP Gateway"]
        CRYPTO["🔒 Crypto Module"]
        PWR_MGMT["🔋 Power Management"]
    end

    %% ─── External → System Interfaces ─────────────────────
    OP       -->|"ICD-003: Voice (U-329/U)\nPTT + Audio"| VOIP
    OP       -->|"Operator Panel\nMode select / Status"| TCN
    GPS      -->|"ICD-001 (passive)\nGPS L1/L2 signal\n1575.42 MHz"| ROUTER
    SKL      -->|"ICD-004: DS-101 Serial\n4800 baud / Key material"| CRYPTO
    PWR      -->|"ICD-005: 20–32 VDC\nMIL-DTL-26482 connector"| PWR_MGMT

    %% ─── System → External Interfaces ─────────────────────
    RADIO    -->|"ICD-001: RF Air Interface\n225–512 MHz UHF\nFHSS/DSSS 64 kbps"| HQ
    RADIO    -->|"ICD-001: RF Air Interface\n225–512 MHz UHF\nFHSS/DSSS 64 kbps"| RN
    ROUTER   -->|"ICD-002: IP Network\nGbE / OSPF / VLANs"| TACLAN

    %% ─── Internal Flows (simplified) ──────────────────────
    CRYPTO   -.->|"Encrypted frames"| RADIO
    ROUTER   -.->|"IP routing"| RADIO
    ROUTER   -.->|"IP routing"| VOIP
    PWR_MGMT -.->|"12VDC regulated"| RADIO
    PWR_MGMT -.->|"12VDC regulated"| ROUTER
    PWR_MGMT -.->|"12VDC regulated"| VOIP
    PWR_MGMT -.->|"12VDC regulated"| CRYPTO

    %% ─── Styling ────────────────────────────────────────────
    classDef external fill:#e8f4fd,stroke:#2196F3,stroke-width:2px,color:#0d47a1
    classDef subsystem fill:#e8f5e9,stroke:#4CAF50,stroke-width:2px,color:#1b5e20
    classDef security fill:#fff3e0,stroke:#FF9800,stroke-width:2px,color:#e65100

    class OP,HQ,RN,GPS,SKL,PWR,TACLAN external
    class RADIO,ROUTER,VOIP,PWR_MGMT subsystem
    class CRYPTO security
```

---

## 3. Actor Descriptions

### 3.1 Operator (Forward Observer / RTO)
- **Type:** Human Actor
- **Role:** Primary user of the TCN. Initiates voice calls, selects modes, loads
  cryptographic material, and monitors system status.
- **Interfaces:** ICD-003 (voice handset), operator panel (front-panel controls and display)
- **Related Requirements:** SR-002, SR-005, SR-006

### 3.2 HQ Communications Node
- **Type:** External System (peer TCN or fixed comms node)
- **Role:** Primary communications endpoint. Receives and transmits tactical
  voice and data from/to the forward element.
- **Interfaces:** ICD-001 (RF air interface, bidirectional)
- **Related Requirements:** SR-001, SR-004, SR-014

### 3.3 Radio Net (Adjacent Units / Relay Nodes)
- **Type:** External System (collection of peer TCN nodes)
- **Role:** Forms the tactical MANET. Provides relay capability for multi-hop
  routing and redundancy. Also represents SINCGARS-equipped legacy radios.
- **Interfaces:** ICD-001 (RF air interface)
- **Related Requirements:** SR-003, SR-010, SR-014

### 3.4 GPS Satellite Constellation
- **Type:** External System (space segment)
- **Role:** Provides position and timing reference. TCN is a passive receiver
  only — no uplink to GPS.
- **Interfaces:** L1/L2 GPS signal (passive receive, no ICD required)
- **Related Requirements:** SR-015

### 3.5 AN/PYQ-10 Fill Device (SKL)
- **Type:** External System / Equipment
- **Role:** Approved COMSEC fill device for loading, verifying, and deleting
  cryptographic key material.
- **Interfaces:** ICD-004 (DS-101 serial, 4800 baud)
- **Related Requirements:** SR-007, SR-009

### 3.6 Power Source
- **Type:** External System / Infrastructure
- **Role:** Provides electrical power via vehicle 28 VDC bus or BA-5590
  compatible battery module.
- **Interfaces:** ICD-005 (MIL-DTL-26482 connector, 20–32 VDC)
- **Related Requirements:** SR-012, SR-013

### 3.7 TACLAN Network
- **Type:** External System (tactical LAN)
- **Role:** Backbone IP network connecting command systems, Blue Force Tracker,
  sensors, and other C2 applications to the TCN.
- **Interfaces:** ICD-002 (Gigabit Ethernet, OSPF, VLANs)
- **Related Requirements:** SR-011

---

## 4. Interface Summary

| Interface | From            | To                 | Protocol         | Direction    |
|-----------|-----------------|--------------------|------------------|--------------|
| ICD-001   | Radio Subsystem | HQ / Radio Net     | FHSS/DSSS UHF    | Bidirectional|
| ICD-002   | Routing Sub.    | TACLAN             | GbE / IP / OSPF  | Bidirectional|
| ICD-003   | VoIP Gateway    | Operator Handset   | Analogue Audio   | Bidirectional|
| ICD-004   | Crypto Module   | AN/PYQ-10 SKL      | DS-101 Serial    | Bidirectional|
| ICD-005   | Power Mgmt      | Power Source       | 28 VDC           | Input only   |
| GPS-RF    | GPS Satellites  | Routing Subsystem  | L1/L2 GPS signal | Input only   |
