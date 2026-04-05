# Interface Control Document Summary
## Tactical Communications Node (TCN)
**Version:** 1.0 | **Status:** Baselined | **Classification:** UNCLASSIFIED // FOR OFFICIAL USE ONLY

---

## 1. Overview

This document summarises the external and internal interfaces of the Tactical
Communications Node (TCN). Five interfaces are defined, spanning RF, IP network,
audio, cryptographic key management, and power. Each interface is fully specified
in `interface_definitions.yaml`; this document provides a concise reference for
system architects and integration engineers.

---

## 2. Interface Summary Table

| ID      | Name                    | Type            | Provider              | Consumer                        | Data Rate / Capacity         |
|---------|-------------------------|-----------------|-----------------------|---------------------------------|------------------------------|
| ICD-001 | RF Air Interface        | RF Physical     | Radio Subsystem       | Remote TCN / SINCGARS / Relay   | 64 kbps nom / 9.6 kbps AJ   |
| ICD-002 | IP Network Interface    | Ethernet/IP     | Routing Subsystem     | TACLAN / Command Terminals      | 1 Gbps physical / OSPF routed|
| ICD-003 | Voice Handset Interface | Audio Physical  | VoIP Gateway          | Operator Handset/Headset        | MELPe 2400 bps / G.729A      |
| ICD-004 | Crypto Key Fill         | DS-101 Serial   | Crypto Module         | AN/PYQ-10 SKL Fill Device       | 4800 baud / 16 key sets      |
| ICD-005 | Power Interface         | DC Electrical   | Power Management      | All Subsystems (internal)       | 20–32 VDC in / 12 VDC bus    |

---

## 3. Interface Descriptions

### 3.1 ICD-001 — RF Air Interface

**Purpose:** Primary tactical radio link for encrypted voice, data, and network management between TCN nodes and legacy radio systems.

**Protocol Stack:**

```
┌────────────────────────────────┐
│   Application (Voice / Data)   │  Layer 7
├────────────────────────────────┤
│   IP (IPv4 / IPv6)             │  Layer 3
├────────────────────────────────┤
│   TDMA MAC + ARQ               │  Layer 2
├────────────────────────────────┤
│   FHSS/DSSS Physical Waveform  │  Layer 1
└────────────────────────────────┘
```

**Key Parameters:**
- Frequency Band: 225–512 MHz UHF
- Channel Spacing: 25 kHz (narrow) / 100 kHz (wide)
- Hop Rate: ≥100 hops/second, COMSEC-derived pattern
- Transmit Power: 5–50 W (software selectable)
- Receive Sensitivity: −110 dBm at BER 1×10⁻⁵
- Net Data Rate (nominal): 64 kbps
- Net Data Rate (anti-jam): 9.6 kbps at J/S = +20 dB
- Frame Structure: 20 ms TDMA frame, 8 time slots
- FEC: Rate-½ convolutional (K=7) + Reed-Solomon (255,239)
- Encryption: AES-256-CTR applied by Crypto Module
- Authentication: HMAC-SHA-256 per frame

**TDMA Frame Structure:**

```
|<────────────── 20 ms TDMA Frame ──────────────>|
| Slot 0 | Slot 1 | Slot 2 | ... | Slot 6 | Slot 7 |
|  2.5ms  |  2.5ms |  2.5ms |     |  2.5ms |  2.5ms |
| SYNC+HDR| Voice  | Data   |     | Data   | Mgmt   |
```

**Message Format (Data Frame Header):**

| Field          | Size (bits) | Description                             |
|----------------|-------------|-----------------------------------------|
| Frame Sync     | 32          | Known bit sequence for frame alignment  |
| Node ID        | 16          | Source node identifier                  |
| Sequence Num   | 16          | Frame sequence counter (wraps at 65535) |
| Slot Bitmap    | 8           | Active slot assignments                 |
| HMAC Tag       | 64          | Truncated HMAC-SHA-256                  |
| Payload Length | 16          | Bytes in payload field                  |
| Payload        | Variable    | Encrypted application data              |

---

### 3.2 ICD-002 — IP Network Interface

**Purpose:** Tactical LAN connectivity to command systems, terminals, and sensors.

**Protocol Stack:**

```
┌─────────────────────────────────────┐
│  Application (SIP / RTP / SNMP)     │  Layer 7
├─────────────────────────────────────┤
│  TCP / UDP                          │  Layer 4
├─────────────────────────────────────┤
│  IPv4 / IPv6 (dual-stack)           │  Layer 3
├─────────────────────────────────────┤
│  IEEE 802.1Q VLAN + MACsec (802.1AE)│  Layer 2
├─────────────────────────────────────┤
│  1000BASE-T Ethernet (IEEE 802.3ab) │  Layer 1
└─────────────────────────────────────┘
```

**VLAN Allocation:**

| VLAN ID | Purpose              | Classification | QoS (DSCP) |
|---------|----------------------|----------------|------------|
| 10      | Voice (VoIP)         | SECRET         | EF (46)    |
| 20      | Command Data         | SECRET         | AF41 (34)  |
| 30      | Blue Force Tracking  | SECRET         | AF31 (26)  |
| 40      | Management / OAM     | UNCLASSIFIED   | CS2 (16)   |
| 50      | Guest / Liaison      | UNCLASSIFIED   | DF (0)     |

**Port Assignments:**

| Port | Protocol | Purpose                    |
|------|----------|----------------------------|
| 22   | SSH      | Remote management CLI      |
| 161  | SNMP/UDP | Network management (SNMPv3)|
| 443  | HTTPS    | Web management interface   |
| 5060 | SIP/UDP  | VoIP call signalling       |
| 5004 | RTP/UDP  | Voice media stream         |
| 179  | BGP/TCP  | Reserved (not used v1.0)   |
| 520  | RIPv2    | Reserved (disabled)        |
| 89   | OSPF/IP  | Dynamic routing            |

---

### 3.3 ICD-003 — Voice Handset Interface

**Purpose:** Operator audio interface for push-to-talk voice communications.

**MELPe Codec Frame Structure:**

```
|<── 22.5 ms speech frame ──>|
| 54 bits payload            |
| Rate: 2400 bps             |
| G.711 PCM input (8 kHz/8-bit) → MELPe encoder → 2400 bps bitstream
```

**Audio Path:**

```
Handset Mic → Pre-amp → ADC (8 kHz, 16-bit) → MELPe Encoder →
AES-256-CTR Encrypt → RTP Packetize → IP/UDP → RF Tx

RF Rx → IP/UDP → RTP Depacketize → AES-256-CTR Decrypt →
MELPe Decoder → DAC → Post-amp → Handset Earpiece
```

---

### 3.4 ICD-004 — Crypto Key Fill Interface

**Purpose:** Secure loading of COMSEC key material from approved fill devices.

**DS-101 Transaction Sequence:**

```
Fill Device                    Crypto Module
    │                               │
    │── CONNECT request ──────────> │
    │                               │── Verify key-switch position
    │ <── CHALLENGE (32-byte nonce) │
    │── RESPONSE (HMAC token) ────> │
    │                               │── Authenticate fill device
    │ <── READY ──────────────────  │
    │── KEY_MATERIAL (encrypted) ─> │
    │                               │── Decrypt, verify SHA-256
    │ <── ACK / NACK ─────────────  │
    │── DISCONNECT ───────────────> │
    │                               │── Log operation
```

**Key Storage Layout:**

| Slot | Key Type | Purpose                    | Max Size |
|------|----------|----------------------------|----------|
| 0–3  | TEK      | Traffic encryption (4 nets)| 256 bits |
| 4–7  | KEK      | Key encryption (hierarchy) | 256 bits |
| 8–11 | TRANSEC  | FHSS hop pattern seed      | 128 bits |
| 12–15| Reserve  | Future use                 | 256 bits |

---

### 3.5 ICD-005 — Power Interface

**Purpose:** Multi-source power input with hot-swap capability and telemetry.

**Power Budget:**

| Subsystem          | Peak Power | Idle Power | Notes                     |
|--------------------|------------|------------|---------------------------|
| Radio Subsystem    | 120 W      | 8 W        | 50 W Tx + 15 W Rx + DSP  |
| Routing Subsystem  | 18 W       | 12 W       | CPU + switch fabric       |
| VoIP Gateway       | 6 W        | 3 W        | DSP codec engine          |
| Crypto Module      | 8 W        | 4 W        | AES hardware engine       |
| Power Management   | 4 W        | 2 W        | DC-DC converters + mgmt   |
| **Total (peak)**   | **156 W**  |            | At 50 W Tx power          |
| **Total (idle)**   |            | **29 W**   | Network standby mode      |

**Hot-Swap Timing:**

```
t=0 ms     : Battery removal detected (voltage drop)
t=0–10 ms  : Holdup capacitors maintain bus voltage
t=10–50 ms : Secondary source (vehicle/internal) takes over
t=50 ms    : Switchover complete; all subsystems uninterrupted
```

---

## 4. Interface Dependency Matrix

|              | ICD-001 RF | ICD-002 IP | ICD-003 Voice | ICD-004 Crypto KF | ICD-005 Power |
|--------------|:----------:|:----------:|:-------------:|:-----------------:|:-------------:|
| Radio Sub.   | **Primary**|            |               |                   | Consumer      |
| Routing Sub. | Consumer   | **Primary**|               |                   | Consumer      |
| VoIP Gateway |            | Consumer   | **Primary**   |                   | Consumer      |
| Crypto Module|            |            |               | **Primary**       | Consumer      |
| Power Mgmt   |            |            |               |                   | **Primary**   |

---

## 5. Change History

| Version | Date       | Author             | Description           |
|---------|------------|--------------------|-----------------------|
| 0.1     | 2024-01-15 | SE Team            | Initial draft         |
| 0.5     | 2024-03-01 | SE Team            | ICD-001 TDMA structure added |
| 1.0     | 2024-06-01 | SE Team            | Baselined after PDR   |
