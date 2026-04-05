# TCN Logical Architecture
## Tactical Communications Node — Block Diagram and Data Flows
**Version:** 1.0 | **Status:** Baselined

---

## 1. Overview

This document defines the logical architecture of the Tactical Communications
Node (TCN) as a hierarchical block diagram. It shows the five principal
subsystems, their internal interfaces, and data flow paths for voice, data,
crypto, and power.

---

## 2. Top-Level Block Diagram (Mermaid)

```mermaid
block-beta
  columns 5

  %% ── Row 1: External Interfaces ────────────────────────────
  EXT_RF(["🔊 RF\nAntenna\n(ICD-001)"])
  space
  EXT_IP(["🖥️ TACLAN\nEthernet\n(ICD-002)"])
  space
  EXT_GPS(["🛰️ GPS\nAntenna"])

  %% ── Row 2: Primary Subsystems ─────────────────────────────
  RADIO["📻 Radio Subsystem\n───────────────\n• FHSS/DSSS Modem\n• 225–512 MHz PA\n• SINCGARS Waveform\n• TDMA MAC"]
  CRYPTO["🔒 Crypto Module\n───────────────\n• AES-256 HW Engine\n• DS-101 KF Interface\n• Key Storage (16 sets)\n• Zeroisation Circuit"]
  ROUTER["🔀 Routing Subsystem\n───────────────\n• OLSR/AODV MANET\n• IPv4/IPv6 Dual-Stack\n• OSPF Routing\n• GPS/NMEA Parser"]
  VOIP["🎙️ VoIP Gateway\n───────────────\n• MELPe 2400 Codec\n• SIP (RFC 3261)\n• RTP/RTCP\n• Echo Cancellation"]
  PWR["🔋 Power Management\n───────────────\n• DC-DC Converters\n• Hot-Swap Control\n• Battery Monitor\n• Telemetry Bus"]

  %% ── Row 3: Internal Buses ──────────────────────────────────
  space
  BUS_CRYPTO["← Encrypted Frames →\n(Internal AES Bus)"]
  BUS_IP["← IP Backplane →\n(Internal GbE Switch)"]
  BUS_AUDIO["← Voice Frames →\n(PCM / RTP Internal)"]
  BUS_PWR["← 12 VDC Bus →\n(Power Distribution)"]

  %% ── Row 4: Lower-Level Operator/External Interfaces ────────
  space
  EXT_KFD(["🔑 AN/PYQ-10\nFill Device\n(ICD-004)"])
  EXT_PANEL(["🎛️ Operator\nPanel"])
  EXT_AUDIO(["🎧 Operator\nHandset\n(ICD-003)"])
  EXT_PWR(["⚡ Power Source\n28 VDC / BA-5590\n(ICD-005)"])

  %% ── Connections ──────────────────────────────────────────────
  EXT_RF    --> RADIO
  RADIO     --> BUS_CRYPTO
  BUS_CRYPTO --> CRYPTO
  CRYPTO    --> BUS_IP
  EXT_GPS   --> ROUTER
  ROUTER    --> BUS_IP
  BUS_IP    --> VOIP
  BUS_IP    --> EXT_IP
  VOIP      --> BUS_AUDIO
  BUS_AUDIO --> EXT_AUDIO
  EXT_KFD   --> CRYPTO
  EXT_PANEL --> ROUTER
  EXT_PWR   --> PWR
  PWR       --> BUS_PWR
  BUS_PWR   --> RADIO
  BUS_PWR   --> CRYPTO
  BUS_PWR   --> ROUTER
  BUS_PWR   --> VOIP
```

---

## 3. Detailed Subsystem Descriptions

### 3.1 Radio Subsystem

```mermaid
graph LR
    subgraph RADIO_SS ["Radio Subsystem"]
        direction TB
        ANT["Antenna\nTuner"]
        PA["Power Amplifier\n5–50W"]
        DUPLEXER["Tx/Rx\nDuplexer"]
        LNA["Low Noise\nAmplifier"]
        MODEM["FHSS/DSSS\nModem"]
        MAC["TDMA\nMAC Controller"]
        SYNTH["Frequency\nSynthesiser"]

        ANT --- DUPLEXER
        DUPLEXER --> PA
        DUPLEXER --> LNA
        PA --> MODEM
        LNA --> MODEM
        MODEM --> MAC
        SYNTH --> MODEM
    end

    CRYPTO_IN["← Encrypted\nIP frames"] --> MAC
    MAC --> CRYPTO_OUT["→ Decrypted\nIP frames"]
    HOP_SEED["← TRANSEC\nhop seed"] --> SYNTH
```

**Key Functions:**
- FHSS frequency synthesis from COMSEC-derived TRANSEC key
- GMSK modulation/demodulation on each hop
- DSSS spreading for additional anti-jam margin
- TDMA MAC arbitration (8 slots × 20 ms frame)
- SINCGARS waveform compatibility layer
- Forward Error Correction (Rate-½ convolutional + RS)

**Performance:**
- Nominal throughput: 64 kbps
- Anti-jam throughput: 9.6 kbps at J/S +20 dB
- Latency (baseband to RF): <2 ms

---

### 3.2 Crypto Module

```mermaid
graph LR
    subgraph CRYPTO_SS ["Crypto Module"]
        direction TB
        KS["Key Store\n16 × 256-bit slots"]
        KFD_IF["DS-101 KF\nInterface"]
        AES_ENC["AES-256-CTR\nEncrypt Engine\n(HW)"]
        AES_DEC["AES-256-CTR\nDecrypt Engine\n(HW)"]
        HMAC["HMAC-SHA-256\nAuth Engine"]
        ZERO["Zeroisation\nCircuit (HW)"]
        AUDIT["Audit Log\n(Flash)"]
        KEY_SW["Key Switch\n(Physical)"]
    end

    KFD_IF <--> KS
    KS --> AES_ENC
    KS --> AES_DEC
    KS --> HMAC
    ZERO --> KS
    KEY_SW --> KFD_IF
    KFD_IF --> AUDIT
    ZERO --> AUDIT

    PLAIN_IN["← Plaintext\nframes (IP)"] --> AES_ENC
    AES_ENC --> CIPH_OUT["→ Ciphertext\n(to Radio)"]
    CIPH_IN["← Ciphertext\n(from Radio)"] --> AES_DEC
    AES_DEC --> PLAIN_OUT["→ Plaintext\n(to Router)"]
```

**Key Functions:**
- Hardware AES-256-CTR encryption/decryption (≤500 µs latency)
- HMAC-SHA-256 frame authentication
- DS-101 key fill interface (4800 baud, galvanically isolated)
- 16-slot key storage (TEK×4, KEK×4, TRANSEC×4, Reserve×4)
- Hardware zeroisation (500 ms, all key registers)
- Tamper-evident audit log in flash memory

---

### 3.3 Routing Subsystem

```mermaid
graph LR
    subgraph ROUTER_SS ["Routing Subsystem"]
        direction TB
        GPS_RX["GPS Receiver\nNMEA 0183"]
        TIME_SYNC["Network Time\nSynchroniser"]
        OLSR["OLSR Daemon\n(RFC 3626)"]
        AODV["AODV Daemon\n(RFC 3561)"]
        ROUTE_SEL["Protocol\nSelector"]
        FWD["IP Forwarding\nEngine"]
        SW["Internal GbE\nSwitch (5-port)"]
        VLAN_ENG["VLAN Engine\n(802.1Q)"]
        OSPF["OSPF Daemon\n(RFC 2328/5340)"]
    end

    GPS_RX --> TIME_SYNC
    TIME_SYNC --> OLSR
    OLSR --> ROUTE_SEL
    AODV --> ROUTE_SEL
    ROUTE_SEL --> FWD
    OSPF --> FWD
    FWD --> SW
    SW --> VLAN_ENG

    RF_IN["← IP from\nCrypto"] --> FWD
    TACLAN_IN["← TACLAN\nEthernet"] --> VLAN_ENG
```

**Key Functions:**
- OLSR proactive MANET routing (>4 nodes) / AODV reactive (<= 4 nodes)
- OSPF for TACLAN integration and wired backbone routing
- IPv4/IPv6 dual-stack forwarding
- 16-VLAN support with traffic classification
- GPS-disciplined network time server (NTPv4)
- 5-second link failure detection (OLSR HELLO)
- Topology-aware failover within 15 seconds

---

### 3.4 VoIP Gateway

```mermaid
graph LR
    subgraph VOIP_SS ["VoIP Gateway"]
        direction TB
        SIP["SIP Stack\n(RFC 3261)"]
        RTP["RTP/RTCP\n(RFC 3550)"]
        MELPE["MELPe 2400\nCodec Engine"]
        G729["G.729A\nCodec Engine"]
        JITTER["Jitter Buffer\n(adaptive 0–200ms)"]
        ECHO["Echo Canceller\n(G.168, 64ms tail)"]
        CODEC_SEL["Codec\nSelector"]
        AUDIO_IO["Audio I/O\n(ADC/DAC 8kHz)"]
    end

    SIP --> RTP
    RTP --> JITTER
    JITTER --> CODEC_SEL
    CODEC_SEL --> MELPE
    CODEC_SEL --> G729
    MELPE --> AUDIO_IO
    G729 --> AUDIO_IO
    AUDIO_IO --> ECHO
    ECHO --> AUDIO_IO

    IP_IN["← IP from\nRouter"] --> SIP
    HANDSET["← Operator\nHandset"] --> AUDIO_IO
```

**Key Functions:**
- SIP call signalling (INVITE/BYE/REGISTER/OPTIONS)
- MELPe 2400 bps narrowband military codec (primary for RF)
- G.729A 8 kbps codec (fallback for IP-only paths)
- Adaptive jitter buffer (0–200 ms)
- G.168 echo cancellation (64 ms tail)
- QoS marking (DSCP EF/46 for voice RTP)
- Seamless codec switching during mode transitions

---

### 3.5 Power Management

```mermaid
graph LR
    subgraph PWR_SS ["Power Management"]
        direction TB
        VHCL["Vehicle Input\n20–32 VDC"]
        BAT_PRI["Primary Battery\nBA-5590 (15V)"]
        BAT_SEC["Secondary Battery\n(Internal 15V)"]
        HOLDUP["Holdup\nCapacitors"]
        SWITCH["Hot-Swap\nController"]
        DCDC["DC-DC Converters\n12V / 5V / 3.3V"]
        MON["Battery Monitor\nI2C telemetry"]
        ALARM["Low Battery\nAlarm"]
    end

    VHCL --> SWITCH
    BAT_PRI --> SWITCH
    BAT_SEC --> SWITCH
    SWITCH --> HOLDUP
    HOLDUP --> DCDC
    DCDC --> MON
    MON --> ALARM

    DCDC --> RADIO_OUT["→ 12VDC\nRadio Sub"]
    DCDC --> CRYPTO_OUT["→ 12VDC\nCrypto Module"]
    DCDC --> ROUTER_OUT["→ 12VDC\nRouting Sub"]
    DCDC --> VOIP_OUT["→ 12VDC\nVoIP Gateway"]
```

**Key Functions:**
- Triple-input power arbitration (vehicle, primary battery, secondary battery)
- 50 ms hot-swap with holdup capacitor bridge
- Regulated 12 VDC / 5 VDC / 3.3 VDC rails for all subsystems
- Per-subsystem current monitoring (I2C, ±5% accuracy)
- Low battery alarm at 11.5 V; cutoff at 10.5 V
- 72-hour endurance on BA-5590 at nominal duty cycle (20% Tx / 30% Rx / 50% idle)

---

## 4. Internal Data Flow Summary

| Flow           | Source           | Destination      | Protocol          | Capacity     |
|----------------|------------------|------------------|-------------------|--------------|
| Voice (Tx)     | VoIP Gateway     | Crypto Module    | RTP/UDP (2400 bps)| 2.4 kbps     |
| Voice (Rx)     | Crypto Module    | VoIP Gateway     | RTP/UDP           | 2.4 kbps     |
| Data (Tx)      | Routing Subsystem| Crypto Module    | IP frames         | 64 kbps      |
| Data (Rx)      | Crypto Module    | Routing Subsystem| IP frames         | 64 kbps      |
| Crypto (Tx)    | Crypto Module    | Radio Subsystem  | Ciphertext frames | 64 kbps      |
| Crypto (Rx)    | Radio Subsystem  | Crypto Module    | Ciphertext frames | 64 kbps      |
| TACLAN         | Routing Subsystem| TACLAN           | GbE / IP          | 1 Gbps       |
| Hop Seed       | Crypto Module    | Radio Subsystem  | TRANSEC key bytes | <1 kbps      |
| GPS/Timing     | Routing Subsystem| All (NTP)        | NTPv4             | <1 kbps      |
| Power Telemetry| Power Management | Routing Subsystem| I2C (100 kHz)     | <1 kbps      |

---

## 5. Allocation of Requirements to Subsystems

| Subsystem          | System Requirements               | Subsystem Requirements          |
|--------------------|-----------------------------------|---------------------------------|
| Radio Subsystem    | SR-003, SR-008, SR-010            | SUB-001, SUB-002, SUB-003       |
| Routing Subsystem  | SR-004, SR-011, SR-014, SR-015    | SUB-004, SUB-005, SUB-006, SUB-007 |
| VoIP Gateway       | SR-002                            | SUB-008, SUB-009                |
| Crypto Module      | SR-001, SR-007, SR-009            | SUB-010, SUB-011, SUB-012       |
| Power Management   | SR-005, SR-012, SR-013            | (none at subsystem level v1.0)  |
| System (Physical)  | SR-006                            | (none at subsystem level v1.0)  |
