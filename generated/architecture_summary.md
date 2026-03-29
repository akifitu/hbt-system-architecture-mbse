# System Architecture Summary

**System:** Tactical Communications System (TCS)

---

## 1. Operational Scenarios


### OPS-01: Forward Operating Base (FOB) Voice & Data

Provide secure voice and IP data connectivity between a FOB command post and 4-6 dismounted patrols within a 10 km radius.


**Actors:** FOB Command Post, Patrol Leader (x4-6), Battalion TOC (remote)
**Context:** Semi-urban, moderate terrain obstruction

| Exchange | From | To | Type | Requirement |
|----------|------|----|------|-------------|

| Voice Push-to-Talk | Patrol Leader | FOB Command Post | encrypted_voice | Latency ≤ 150 ms |

| Blue Force Tracking | Patrol Leader | Battalion TOC | position_report | Update rate: 1 Hz |

| Mission Data Downlink | FOB Command Post | Patrol Leader | map_overlay | BW: 256 kbps |



### OPS-02: Convoy Movement with Mesh Relay

Maintain communications during a 50 km convoy movement using vehicle-mounted radios forming an ad-hoc mesh network.


**Actors:** Lead Vehicle, Convoy Vehicles (x8-12), Route Clearance Team, Battalion TOC (remote via SATCOM)
**Context:** Rural, highway, convoy spacing 100-500 m

| Exchange | From | To | Type | Requirement |
|----------|------|----|------|-------------|

| Convoy Voice Net | Lead Vehicle | Convoy Vehicles | encrypted_voice | Latency ≤ 200 ms |

| Vehicle Status Telemetry | Convoy Vehicles | Lead Vehicle | vehicle_status | Update rate: 0.5 Hz |

| SATCOM Relay to TOC | Lead Vehicle | Battalion TOC | situation_report | BW: 64 kbps |



### OPS-03: Urban Operations – Multi-Floor Building Clearance

Provide squad-level communications inside buildings with severe RF propagation challenges. Requires body-worn radios with relay capability.


**Actors:** Squad Leader, Fire Team Members (x8), Platoon Command Post (200 m away)
**Context:** Dense urban, reinforced concrete structures

| Exchange | From | To | Type | Requirement |
|----------|------|----|------|-------------|

| Intra-Squad Voice | Fire Team Members | Squad Leader | encrypted_voice | Latency ≤ 100 ms |

| Video Feed | Squad Leader | Platoon Command Post | video_stream | BW: 512 kbps |

| Relay Uplink | Squad Leader | Platoon Command Post | aggregated_data | BW: 1024 kbps |



### OPS-04: Cross-Domain Gateway – Coalition Interoperability

Enable data exchange between national SECRET network and a coalition MISSION SECRET network through a cross-domain solution with content filtering and audit logging.


**Actors:** National Network Operator, Coalition Partner Node, Security Officer
**Context:** Fixed site or mobile TOC

| Exchange | From | To | Type | Requirement |
|----------|------|----|------|-------------|

| Filtered Data Transfer | National Network Operator | Coalition Partner Node | filtered_messages | BW: 128 kbps |

| Audit Log | Security Officer | National Network Operator | audit_trail | Update rate: 0.1 Hz |




---

## 2. Stakeholder Needs


### SH-01: Tactical Commander (End user at battalion/company level)

| ID | Need | Priority |
|----|------|----------|

| SN-01 | Reliable voice communications under all weather and terrain conditions | CRITICAL |

| SN-02 | Real-time blue force tracking of all subordinate units | CRITICAL |

| SN-03 | Ability to send/receive map overlays and operational graphics | HIGH |



### SH-02: Signal Officer (Communications planner and manager)

| ID | Need | Priority |
|----|------|----------|

| SN-04 | Automated frequency management and deconfliction | HIGH |

| SN-05 | Network health monitoring and fault isolation | HIGH |

| SN-06 | Rapid reconfiguration for changing mission profiles | MEDIUM |



### SH-03: Dismounted Soldier (Individual end user carrying body-worn radio)

| ID | Need | Priority |
|----|------|----------|

| SN-07 | Lightweight, ergonomic form factor (< 1.5 kg) | CRITICAL |

| SN-08 | Minimum 12-hour battery life under operational use | CRITICAL |

| SN-09 | Single-button push-to-talk with minimal training | HIGH |



### SH-04: Maintenance Technician (Field-level maintenance and repair)

| ID | Need | Priority |
|----|------|----------|

| SN-10 | Built-in test (BIT) and fault reporting to LRU level | HIGH |

| SN-11 | Hot-swappable modules without full system restart | MEDIUM |



### SH-05: Program Manager (Acquisition and lifecycle management)

| ID | Need | Priority |
|----|------|----------|

| SN-12 | Modular open systems approach for technology insertion | HIGH |

| SN-13 | Compliance with MIL-STD-810H environmental requirements | CRITICAL |

| SN-14 | Interoperability with NATO STANAG 4691 waveforms | HIGH |




---

## 3. System Context

### External Actors

| ID | Actor | Type | Interface |
|----|-------|------|-----------|

| EA-01 | Dismounted User | human | Handheld/Body-worn Radio |

| EA-02 | Vehicle Platform | system | Vehicular Radio Mount & Power Interface |

| EA-03 | Command Post Network | system | Ethernet / IP Gateway |

| EA-04 | SATCOM Terminal | system | IF / Baseband Interface |

| EA-05 | Coalition Partner Network | system | Cross-Domain Gateway |

| EA-06 | GPS Constellation | external_service | RF L1/L2 Signal |

| EA-07 | Network Management System | system | SNMP / REST API |

| EA-08 | Crypto Key Management | system | DS-102 / Key Fill Interface |


### Boundary Interfaces

| ID | Interface | Direction | Protocol |
|----|-----------|-----------|----------|

| BI-01 | RF Air Interface | bidirectional | Proprietary waveform / STANAG 4691 |

| BI-02 | IP Network Interface | bidirectional | Ethernet 802.3, IPv4/IPv6 |

| BI-03 | SATCOM IF Interface | bidirectional | L-Band IF, DVB-S2X |

| BI-04 | Cross-Domain Interface | bidirectional | Filtered IP with guard |

| BI-05 | PNT Interface | input | GPS L1 C/A, L2C, M-code |

| BI-06 | Management Interface | bidirectional | SNMPv3, REST/JSON |

| BI-07 | Key Fill Interface | input | DS-102 / SDS |


---

## 4. Logical Architecture

### Functional Blocks


#### LB-01: Waveform Processing Engine

Software-defined modem that implements multiple waveforms (proprietary, STANAG 4691, mesh). Handles modulation/demod, channel coding, and waveform scheduling.


**Allocated Functions:**

- Modulation / Demodulation

- Forward Error Correction

- Waveform Scheduling & MAC

- Adaptive Data Rate Selection



#### LB-02: RF Transceiver Subsystem

Multi-band RF front-end covering UHF through C-band. Provides transmit power amplification and low-noise receive.


**Allocated Functions:**

- RF Transmit Chain (PA, filtering)

- RF Receive Chain (LNA, down-conversion)

- Frequency Synthesis

- Antenna Interface & Switching



#### LB-03: Network & Routing Engine

IP routing, mesh networking, QoS, and traffic management. Implements MANET routing protocols and gateway functions.


**Allocated Functions:**

- IP Routing (OSPF, MANET OLSR)

- Quality of Service (DiffServ)

- NAT / Gateway Functions

- Mesh Topology Management



#### LB-04: Crypto & Key Management Module

Type-1 or equivalent encryption engine with embedded key management. Handles COMSEC and TRANSEC.


**Allocated Functions:**

- Bulk Encryption / Decryption

- Key Storage & Zeroization

- Over-the-Air Rekeying (OTAR)

- TRANSEC Hopping Control



#### LB-05: Voice Codec & Services

Voice processing including codec (MELPe), PTT signaling, conferencing, and priority preemption.


**Allocated Functions:**

- Voice Encoding / Decoding (MELPe 2400/1200)

- Push-to-Talk Signaling

- Talk Group Management

- Priority & Preemption



#### LB-06: Position, Navigation & Timing (PNT)

GPS receiver with anti-jam capability. Provides time sync for TDMA waveforms and position for blue force tracking.


**Allocated Functions:**

- GPS Signal Acquisition & Tracking

- Anti-Jam / Anti-Spoof Processing

- Time Distribution (1PPS, NTP)

- Position Reporting



#### LB-07: System Management & BITE

Built-in test, configuration management, firmware update, and SNMP agent for external NMS integration.


**Allocated Functions:**

- Built-In Test & Fault Reporting

- Configuration Management

- Firmware / Waveform Update

- SNMP Agent & REST API



#### LB-08: User Interface

Physical and software interface to the operator. Includes display, keypad, audio I/O, and remote control capability.


**Allocated Functions:**

- Display & Keypad Control

- Audio Input / Output

- Preset & Channel Selection

- Remote Control Interface



#### LB-09: Power Management

Power conditioning, battery management, and power distribution. Supports both battery and vehicle power sources.


**Allocated Functions:**

- DC-DC Conversion

- Battery Charge Management

- Power Sequencing & Protection

- Low-Battery Warning




### Internal Logical Interfaces

| ID | Interface | From | To | Data | Rate |
|----|-----------|------|----|------|------|

| LI-01 | Baseband ↔ RF Interface | LB-01 | LB-02 | Digital I/Q samples | 200 Msps |

| LI-02 | Modem ↔ Network Interface | LB-01 | LB-03 | IP packets (encrypted) | Up to 100 Mbps |

| LI-03 | Network ↔ Voice Interface | LB-03 | LB-05 | VoIP RTP streams | 2.4-64 kbps per stream |

| LI-04 | Crypto Key Fill | external | LB-04 | Crypto keys (DS-102) | Event-driven |

| LI-05 | Management Plane | LB-07 | LB-03 | SNMP traps, config, REST | Low bandwidth |

| LI-06 | PNT ↔ RF/Antenna Interface | LB-06 | LB-02 | GPS RF signal | Continuous |

| LI-07 | Crypto ↔ Modem Interface | LB-04 | LB-01 | Encrypted bitstream | Matched to waveform rate |

| LI-08 | Audio ↔ Voice Interface | LB-08 | LB-05 | PCM audio | 8-16 kHz sampling |

| LI-09 | PNT Data Bus | LB-06 | LB-01 | Time sync, position | 1 Hz position, 1PPS |

| LI-10 | UI ↔ Management | LB-08 | LB-07 | User commands, status display | Event-driven |

| LI-11 | Power Distribution | LB-09 | all | Regulated DC power | Continuous |


---

## 5. Interface Catalog

### External Interfaces

| ID | Name | Type | Standard | Verification |
|----|------|------|----------|--------------|

| IF-EXT-01 | RF Air Interface – UHF | RF | MIL-STD-188-141B, STANAG 4691 | RF conducted test per MIL-STD-461G RE102 |

| IF-EXT-02 | RF Air Interface – C-Band | RF | Proprietary wideband waveform | Link budget validation + EMI test |

| IF-EXT-03 | Ethernet LAN Interface | electrical | IEEE 802.3, 100BASE-TX / 1000BASE-T | Bit error rate test, interop with COTS switches |

| IF-EXT-04 | SATCOM IF Interface | RF | DVB-S2X | Loopback test with modem simulator |

| IF-EXT-05 | Key Fill Interface | electrical | DS-102 | Key load and zeroize functional test |

| IF-EXT-06 | GPS Antenna Interface | RF | IS-GPS-200, IS-GPS-705 | Time-to-first-fix test, position accuracy |

| IF-EXT-07 | Power Input – Battery | electrical |  | Voltage range test per MIL-STD-1275E |

| IF-EXT-08 | Power Input – Vehicle | electrical |  | Surge and spike test per MIL-STD-1275E |

| IF-EXT-09 | Audio Interface | electrical | MIL-STD-1379 | Audio quality test (PESQ MOS ≥ 3.0) |


### Internal Interfaces

| ID | Name | Type | Standard | Verification |
|----|------|------|----------|--------------|

| IF-INT-01 | Digital Baseband Bus | digital | JESD204B / LVDS | Eye diagram, BER < 1e-12 |

| IF-INT-02 | Encrypted IP Backplane | digital | Internal Ethernet | Throughput and latency bench test |

| IF-INT-03 | VoIP Stream Bus | digital | RTP/UDP | End-to-end voice delay < 150 ms |

| IF-INT-04 | PNT Timing Bus | digital | 1PPS + NMEA / proprietary | Time accuracy < 100 ns to GPS |

| IF-INT-05 | System Management Bus | digital | I2C / SPI / Internal REST | BITE coverage > 95% of LRUs |


---

## Diagrams

- [System Context Diagram](../exports/system_context.svg)
- [Logical Architecture](../exports/logical_architecture.svg)
- [Interface Matrix (N²)](../exports/interface_matrix.svg)

---

*Auto-generated from YAML model — do not edit manually.*