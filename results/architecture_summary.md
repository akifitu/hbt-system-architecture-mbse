# Tactical Communications Node — Architecture Summary
## Model-Based Systems Engineering (MBSE) Report

**System:** Tactical Communications Node (TCN)  
**Version:** 1.0  
**Status:** Baselined  
**Classification:** UNCLASSIFIED // FOR OFFICIAL USE ONLY  
**Standard:** IEEE 15288, MIL-STD-498


## 1. Executive Summary

The Tactical Communications Node (TCN) is a ruggedised, man-portable
communications platform providing encrypted voice, data, and network
management for tactical military operations. The system integrates a
frequency-hopping UHF radio, IP routing, VoIP gateway, hardware
cryptography, and power management into a single 12 kg unit.

### Model Statistics

| Artifact | Count |
|----------|-------|
| Stakeholder Needs | 8 |
| System Requirements | 15 |
| Subsystem Requirements | 12 |
| Use Cases | 5 |
| Interfaces | 5 |
| Test Cases | 15 |
| Traceability Entries | 27 |

## 2. Stakeholder Needs

**Total:** 8 stakeholder needs

| ID | Title | Stakeholder | Priority | Allocated To |
|----|-------|-------------|----------|--------------|
| SN-001 | Secure Voice Communications | Ground Force Commander | **Critical** | SR-001, SR-002, SR-007 |
| SN-002 | Jam-Resistant Data Links | Signal Corps Officer | **Critical** | SR-003, SR-004, SR-008 |
| SN-003 | Rapid Field Deployment | Logistics Officer | **High** | SR-005, SR-006 |
| SN-004 | Crypto Key Management | Signals Security Officer (SIGSO) | **Critical** | SR-007, SR-009 |
| SN-005 | Interoperability with Legacy Systems | Joint Interoperability Test Command (JITC) | **High** | SR-010, SR-011 |
| SN-006 | Continuous Power Operation | Maintenance Officer | **High** | SR-012, SR-013 |
| SN-007 | Self-Healing Network Topology | Network Operations Officer | **High** | SR-004, SR-014 |
| SN-008 | Position and Timing Synchronisation | Fire Support Officer | **Medium** | SR-015 |

### Stakeholder Need Details

#### SN-001 — Secure Voice Communications
**Stakeholder:** Ground Force Commander  
**Priority:** Critical  
**Source:** Operational Requirements Document v2.3, Section 3.1  

> The Forward Operating Base (FOB) operator shall be able to establish encrypted voice communications with Battalion HQ and adjacent units without risk of interception by adversary electronic intelligence assets.

**Rationale:** Voice communications are the primary command-and-control channel. Loss of voice security directly compromises operational security and mission execution.

#### SN-002 — Jam-Resistant Data Links
**Stakeholder:** Signal Corps Officer  
**Priority:** Critical  
**Source:** Electronic Warfare Threat Assessment Report, Section 4.2  

> The communications node shall maintain data connectivity to HQ under contested electromagnetic environments, including broadband jamming and directed electronic attack, with no more than 15 seconds of link interruption before automatic re-routing.

**Rationale:** Adversary electronic warfare is a primary threat to tactical networks. Frequency-agile and spread-spectrum operation are required to sustain the data link under jamming.

#### SN-003 — Rapid Field Deployment
**Stakeholder:** Logistics Officer  
**Priority:** High  
**Source:** Tactical SOP Rev 4, Para 6.3  

> The communications node shall be deployable and fully operational by a two-person team within 10 minutes of arrival at a site, including antenna erection, power-up, and network synchronisation.

**Rationale:** Tactical mobility requires frequent displacement. Long setup times expose the unit to detection and attack. The 10-minute threshold aligns with standard move-shoot-communicate doctrine.

#### SN-004 — Crypto Key Management
**Stakeholder:** Signals Security Officer (SIGSO)  
**Priority:** Critical  
**Source:** COMSEC Policy Directive 7, Section 2  

> All cryptographic keys shall be loaded, verified, and zeroised using a standardised fill device interface. Key changeover shall occur without voice service interruption exceeding 2 seconds.

**Rationale:** COMSEC compliance requires controlled key management. Operational continuity demands that rekeying does not break active voice calls.

#### SN-005 — Interoperability with Legacy Systems
**Stakeholder:** Joint Interoperability Test Command (JITC)  
**Priority:** High  
**Source:** Joint Interoperability Requirement JIR-2024-042  

> The node shall interoperate with existing in-service radios (SINCGARS, PRC-152) and IP-based command systems (TACLAN) without gateway hardware modifications.

**Rationale:** Coalition and multi-echelon operations require backward compatibility with fielded equipment to avoid logistics burden and operational gaps.

#### SN-006 — Continuous Power Operation
**Stakeholder:** Maintenance Officer  
**Priority:** High  
**Source:** Platform Power Budget Analysis, Rev 1.1  

> The node shall operate continuously for a minimum of 72 hours on a single battery charge or vehicle power supply without degraded performance, and shall support hot-swap of battery modules without shutdown.

**Rationale:** Extended operations require autonomous power management. Hot-swap capability prevents communication blackout during battery replacement.

#### SN-007 — Self-Healing Network Topology
**Stakeholder:** Network Operations Officer  
**Priority:** High  
**Source:** Network Resilience Study, TRADOC Pamphlet 525-7-8  

> The tactical network formed by multiple nodes shall automatically re-route traffic around a failed or destroyed node within 30 seconds, without operator intervention.

**Rationale:** Combat attrition will remove nodes from the network. Manual re-routing is too slow and places cognitive burden on operators during contact.

#### SN-008 — Position and Timing Synchronisation
**Stakeholder:** Fire Support Officer  
**Priority:** Medium  
**Source:** Fire Support Integration Requirement FSI-2024-018  

> The node shall maintain GPS-derived position accuracy to within 10 metres CEP and time synchronisation to within 1 microsecond of UTC for network timing and blue force tracking integration.

**Rationale:** Precision timing is required for TDMA channel scheduling and blue force tracking accuracy. Position data supports situational awareness overlays.


## 3. System Requirements

**Total:** 15 system requirements  
**Status:** All Approved

| ID | Title | Verification | Allocated To | Test Ref |
|----|-------|--------------|--------------|----------|
| SR-001 | Encrypted Voice Transmission | Test | Crypto Module | TC-001 |
| SR-002 | Voice Call Setup Time | Test | VoIP Gateway | TC-002 |
| SR-003 | Frequency Hopping Spread Spectrum | Test | Radio Subsystem | TC-003 |
| SR-004 | Link Failover and Re-routing | Test | Routing Subsystem | TC-004 |
| SR-005 | System Power-Up Time | Test | Power Management | TC-005 |
| SR-006 | Physical Setup Ergonomics | Inspection | System (Physical) | TC-006 |
| SR-007 | Crypto Key Loading Interface | Test | Crypto Module | TC-007 |
| SR-008 | Anti-Jamming Performance | Test | Radio Subsystem | TC-008 |
| SR-009 | Rekeying Without Service Interruption | Test | Crypto Module | TC-009 |
| SR-010 | SINCGARS Waveform Compatibility | Test | Radio Subsystem | TC-010 |
| SR-011 | IP Network Interoperability | Test | Routing Subsystem | TC-011 |
| SR-012 | Battery Endurance | Test | Power Management | TC-012 |
| SR-013 | Hot-Swap Battery Module | Test | Power Management | TC-013 |
| SR-014 | Mesh Network Self-Healing | Test | Routing Subsystem | TC-014 |
| SR-015 | GPS Positioning and Time Synchronisation | Test | Routing Subsystem | TC-015 |

### System Requirement Details

#### SR-001 — Encrypted Voice Transmission
**Allocated to:** Crypto Module  
**Verification Method:** Test (TC-001)  
**Derived from:** SN-001  
**Status:** Approved  

> The Tactical Communications Node (TCN) shall encrypt all voice traffic using AES-256 in counter mode (AES-256-CTR) prior to transmission over any RF or IP interface, with end-to-end encryption maintained for the full duration of each call.

**Rationale:** AES-256 meets NSA Suite B cryptographic standards for SECRET-level communications. End-to-end encryption prevents interception at relay nodes.

#### SR-002 — Voice Call Setup Time
**Allocated to:** VoIP Gateway  
**Verification Method:** Test (TC-002)  
**Derived from:** SN-001  
**Status:** Approved  

> The TCN shall establish an encrypted voice call with a peer node within 3 seconds of operator initiation, including key exchange handshake and codec negotiation, under nominal signal conditions (SNR >= 12 dB).

**Rationale:** Rapid call setup reduces time-to-communicate during contact situations. The 3-second threshold reflects operational urgency requirements.

#### SR-003 — Frequency Hopping Spread Spectrum
**Allocated to:** Radio Subsystem  
**Verification Method:** Test (TC-003)  
**Derived from:** SN-002  
**Status:** Approved  

> The TCN radio subsystem shall implement Frequency Hopping Spread Spectrum (FHSS) with a minimum hop rate of 100 hops per second across a minimum bandwidth of 30 MHz within the 225–512 MHz UHF band, with all networked nodes synchronised to a common COMSEC-derived hop pattern.

**Rationale:** FHSS with >=100 hops/s provides resistance to narrowband jamming and direction-finding. The 30 MHz spread reduces the probability of intercept below adversary EW threshold.

#### SR-004 — Link Failover and Re-routing
**Allocated to:** Routing Subsystem  
**Verification Method:** Test (TC-004)  
**Derived from:** SN-002, SN-007  
**Status:** Approved  

> The TCN shall detect loss of the primary RF link within 5 seconds and automatically initiate failover to an alternate route (secondary RF link, satellite link, or wired backbone) within 15 seconds of link loss detection, without operator intervention.

**Rationale:** 15-second failover satisfies SN-002 requirement and prevents voice and data service interruption during link outage caused by terrain masking, jamming, or node failure.

#### SR-005 — System Power-Up Time
**Allocated to:** Power Management  
**Verification Method:** Test (TC-005)  
**Derived from:** SN-003  
**Status:** Approved  

> The TCN shall complete full system initialisation, including self-test, network join, and readiness to pass voice and data traffic, within 90 seconds of power application from a cold start.

**Rationale:** 90-second power-up supports the 10-minute site occupation requirement (SN-003), allowing time for antenna erection and cable connections.

#### SR-006 — Physical Setup Ergonomics
**Allocated to:** System (Physical)  
**Verification Method:** Inspection (TC-006)  
**Derived from:** SN-003  
**Status:** Approved  

> The TCN main unit shall not exceed 12 kg gross weight including battery, all connectors and controls shall be accessible without tools, and all cable connections shall use keyed military-standard connectors to prevent incorrect mating.

**Rationale:** Weight and ergonomic constraints enable two-person setup within the 10-minute deployment window specified in SN-003.

#### SR-007 — Crypto Key Loading Interface
**Allocated to:** Crypto Module  
**Verification Method:** Test (TC-007)  
**Derived from:** SN-001, SN-004  
**Status:** Approved  

> The TCN shall provide a KFD-compatible (Key Fill Device) serial interface conforming to DS-101 standard for loading and verifying COMSEC key material, and shall support zeroisation of all key material within 500 milliseconds of a ZEROIZE command.

**Rationale:** DS-101 interface ensures compatibility with AN/PYQ-10 and similar standard fill devices. 500 ms zeroisation prevents key compromise in emergency sanitisation scenarios.

#### SR-008 — Anti-Jamming Performance
**Allocated to:** Radio Subsystem  
**Verification Method:** Test (TC-008)  
**Derived from:** SN-002  
**Status:** Approved  

> The TCN shall maintain a minimum data throughput of 9.6 kbps under broadband noise jamming with a jamming-to-signal ratio (J/S) of up to +20 dB, as measured at the antenna port, using FHSS and direct sequence spread spectrum (DSSS) combined waveform.

**Rationale:** A +20 dB J/S represents the design threat from manpack and vehicle-mounted jammers at tactically relevant ranges. 9.6 kbps sustains voice (4.8 kbps) plus overhead traffic.

#### SR-009 — Rekeying Without Service Interruption
**Allocated to:** Crypto Module  
**Verification Method:** Test (TC-009)  
**Derived from:** SN-004  
**Status:** Approved  

> The TCN shall complete a COMSEC rekey operation, including old key retirement, new key activation, and peer re-synchronisation, within 2 seconds, with active voice calls experiencing no more than 200 ms of audio dropout.

**Rationale:** Scheduled rekeying (e.g., daily SOI change) must not disrupt active command traffic. 200 ms dropout is below the perceptible threshold for most operators and within ITU-T G.114 allowance.

#### SR-010 — SINCGARS Waveform Compatibility
**Allocated to:** Radio Subsystem  
**Verification Method:** Test (TC-010)  
**Derived from:** SN-005  
**Status:** Approved  

> The TCN shall support the SINCGARS Single-Channel Ground and Airborne Radio System waveform including FH and SC modes, enabling direct interoperability with AN/PRC-119 and AN/VRC-90 radios without external gateways.

**Rationale:** SINCGARS is the primary legacy tactical radio in US Army and allied inventories. Native waveform support eliminates inter-operability gaps.

#### SR-011 — IP Network Interoperability
**Allocated to:** Routing Subsystem  
**Verification Method:** Test (TC-011)  
**Derived from:** SN-005  
**Status:** Approved  

> The TCN routing subsystem shall support IPv4 and IPv6 dual-stack operation, OSPF routing protocol, and VLAN tagging (IEEE 802.1Q) to enable seamless integration with TACLAN and similar military IP networks.

**Rationale:** TACLAN and next-generation command systems require IP connectivity. OSPF provides dynamic routing convergence. VLAN support enables traffic segmentation for different classification levels.

#### SR-012 — Battery Endurance
**Allocated to:** Power Management  
**Verification Method:** Test (TC-012)  
**Derived from:** SN-006  
**Status:** Approved  

> The TCN shall operate for a minimum of 72 hours on internal battery power alone (BA-5590 or equivalent) at the nominal operating duty cycle of 20% transmit, 30% receive, 50% idle, without reduction in transmit power or throughput performance.

**Rationale:** 72-hour endurance covers a standard operational period between resupply cycles. The duty cycle reflects typical tactical communications patterns.

#### SR-013 — Hot-Swap Battery Module
**Allocated to:** Power Management  
**Verification Method:** Test (TC-013)  
**Derived from:** SN-006  
**Status:** Approved  

> The TCN shall support replacement of the primary battery module while operating on a secondary battery or vehicle power, with no interruption to voice or data services during the swap, and automatic switchover within 50 milliseconds of primary battery removal.

**Rationale:** Hot-swap capability prevents communication blackout when battery is depleted during active operations, satisfying SN-006 requirement.

#### SR-014 — Mesh Network Self-Healing
**Allocated to:** Routing Subsystem  
**Verification Method:** Test (TC-014)  
**Derived from:** SN-007  
**Status:** Approved  

> The TCN shall participate in a self-healing mesh network topology using MANET routing protocols (OLSR or AODV), detecting and routing around a failed peer node within 30 seconds of node failure, sustaining end-to-end traffic with no operator intervention.

**Rationale:** MANET protocols provide topology-agnostic routing in degraded networks. 30-second convergence satisfies SN-007 and the tactical doctrine for network continuity under attrition.

#### SR-015 — GPS Positioning and Time Synchronisation
**Allocated to:** Routing Subsystem  
**Verification Method:** Test (TC-015)  
**Derived from:** SN-008  
**Status:** Approved  

> The TCN shall acquire and maintain GPS-derived position to within 10 metres CEP (2DRMS) and UTC time synchronisation to within 1 microsecond under open-sky conditions, providing both outputs via an internal API to the network timing and situational awareness subsystems.

**Rationale:** Precise time is required for TDMA slot scheduling and network synchronisation. Position accuracy satisfies fire support and blue force tracking integration per SN-008.


## 4. Subsystem Requirements

**Total:** 12 subsystem requirements across 4 subsystems

### 4.1 Radio Subsystem

| ID | Title | Verification | Test Ref |
|----|-------|--------------|----------|
| SUB-001 | RF Frequency Range and Power | Test | TC-003 |
| SUB-002 | FHSS Hop Rate and Pattern Generation | Test | TC-003 |
| SUB-003 | Anti-Jam Waveform Processing | Test | TC-008 |

### 4.2 Routing Subsystem

| ID | Title | Verification | Test Ref |
|----|-------|--------------|----------|
| SUB-004 | MANET Routing Protocol Implementation | Test | TC-014 |
| SUB-005 | Link Failure Detection Timing | Test | TC-004 |
| SUB-006 | IPv4/IPv6 Dual-Stack and VLAN Support | Test | TC-011 |
| SUB-007 | GPS Receiver Interface | Test | TC-015 |

### 4.3 VoIP Gateway

| ID | Title | Verification | Test Ref |
|----|-------|--------------|----------|
| SUB-008 | Voice Codec and Quality | Test | TC-002 |
| SUB-009 | SIP Signalling and Call Control | Test | TC-002 |

### 4.4 Crypto Module

| ID | Title | Verification | Test Ref |
|----|-------|--------------|----------|
| SUB-010 | AES-256 Encryption Engine | Test | TC-001 |
| SUB-011 | DS-101 Key Fill Device Interface | Test | TC-007 |
| SUB-012 | Zeroisation Circuit | Test | TC-007 |


## 5. Use Cases

**Total:** 5 use cases

| ID | Name | Primary Actor | Steps |
|----|------|---------------|-------|
| UC-001 | Normal Operation — Secure Voice and Data Link | Operator | 9 |
| UC-002 | Degraded Mode Operation | Routing Subsystem (autonomous) | 6 |
| UC-003 | Emergency Communications | Operator | 7 |
| UC-004 | Crypto Key Update (Rekey) | Signals Security Officer (SIGSO) | 8 |
| UC-005 | Link Failover to Alternate Route | Routing Subsystem (autonomous) | 7 |

### Use Case Summaries

#### UC-001 — Normal Operation — Secure Voice and Data Link
**Primary Actor:** Operator  
**Level:** System  
**Related Requirements:** SR-001, SR-002, SR-003, SR-015  

**Goal:** Operator establishes and maintains encrypted voice and data communications with HQ and adjacent units under nominal electromagnetic conditions.

**Preconditions:**
- TCN is powered and has completed initialisation (SR-005)
- Valid COMSEC key material is loaded (SR-007)
- GPS fix acquired; network time synchronised (SR-015)
- At least one peer TCN node is within RF range

**Main Flow:**
1. **Operator** — Powers on TCN; inserts loaded key fill device and initiates key load
2. **Crypto Module** — Verifies key material integrity via SHA-256 hash; activates TEK, KEK, and TRANSEC keys; confirms readiness to Radio Subsystem
3. **Radio Subsystem** — Executes built-in self-test (BIST); tunes to assigned frequency; begins FHSS synchronisation using TRANSEC key-derived hop pattern
4. **Routing Subsystem** — Acquires GPS fix; synchronises network time; sends OLSR HELLO messages to discover peer TCN nodes; builds routing table
5. **Operator** — Selects target station (HQ) on operator panel; keys PTT
6. **VoIP Gateway** — Sends SIP INVITE to HQ node via IP-over-RF path; negotiates MELPe 2400 codec; establishes RTP voice stream
7. **Crypto Module** — Applies AES-256-CTR encryption to RTP stream before RF transmission
8. **HQ Communications Node** — Decrypts received stream; delivers audio to HQ operator handset; bidirectional call is active
9. **Routing Subsystem** — Continuously monitors link quality; updates routing table

**Success End Condition:** Encrypted voice call is active, data link carries IP traffic at ≥64 kbps, all subsystems report OPERATIONAL status on the management interface.

#### UC-002 — Degraded Mode Operation
**Primary Actor:** Routing Subsystem (autonomous)  
**Level:** System  
**Related Requirements:** SR-004, SR-008, SR-014  

**Goal:** TCN automatically transitions to degraded mode when primary link quality falls below threshold, reducing throughput to maintain voice connectivity.

**Preconditions:**
- TCN is in NORMAL mode
- Primary RF link SNR drops below 6 dB or packet loss exceeds 15%

**Main Flow:**
1. **Routing Subsystem** — Detects link quality degradation; triggers DEGRADED mode transition
2. **VoIP Gateway** — Switches codec from MELPe 2400 to MELPe 600 bps to reduce bandwidth demand; notifies operator of voice quality reduction
3. **Radio Subsystem** — Reduces hop rate to 50 hops/second; increases transmit power to maximum 50 W to compensate for link margin loss
4. **Routing Subsystem** — Activates secondary routing path via alternate node; suspends non-essential data traffic; prioritises voice QoS queue
5. **Operator** — Receives DEGRADED mode alert on operator panel; acknowledges; may manually invoke emergency comms if needed
6. **Routing Subsystem** — Continuously polls primary link; if SNR recovers above 10 dB for 30 consecutive seconds, automatically transitions back to NORMAL mode

**Success End Condition:** Voice service is maintained (possibly at reduced codec rate); operator is notified of degraded status; system monitors for recovery.

#### UC-003 — Emergency Communications
**Primary Actor:** Operator  
**Level:** System  
**Related Requirements:** SR-001, SR-003, SR-007  

**Goal:** When all normal and degraded paths fail, operator initiates emergency communications on pre-designated emergency frequency with minimal setup.

**Preconditions:**
- TCN is in DEGRADED or EMERGENCY mode
- Normal and secondary RF paths are unavailable
- Emergency SOI (Signal Operating Instructions) is loaded

**Main Flow:**
1. **Operator** — Presses EMERGENCY button on operator panel
2. **TCN System** — Loads pre-stored emergency SOI; switches to designated emergency frequency (single-channel, non-FH); sets maximum transmit power
3. **Crypto Module** — Switches to emergency TEK loaded in key slot 3; all other keys remain in standby (not zeroised)
4. **VoIP Gateway** — Switches to SC (single-channel) analogue voice mode for maximum compatibility
5. **Radio Net** — HQ monitors emergency frequency; detects incoming call; responds
6. **Operator** — Conducts emergency comms; passes essential traffic to HQ
7. **Operator** — When situation resolves, initiates return to NORMAL mode; TCN reloads standard SOI and resumes FH operation

**Success End Condition:** Voice communication established on emergency frequency with HQ or adjacent unit within 60 seconds of operator initiation.

#### UC-004 — Crypto Key Update (Rekey)
**Primary Actor:** Signals Security Officer (SIGSO)  
**Level:** System  
**Related Requirements:** SR-007, SR-009, SUB-011, SUB-012  

**Goal:** SIGSO performs daily COMSEC rekey, loading new Traffic Encryption Keys and TRANSEC keys, without interrupting active voice calls.

**Preconditions:**
- TCN is in NORMAL or DEGRADED mode
- SIGSO has new key material loaded on AN/PYQ-10 SKL
- Physical key-switch on Crypto Module is accessible

**Main Flow:**
1. **SIGSO** — Turns key-switch to LOAD position; connects AN/PYQ-10 to DS-101 port
2. **Crypto Module** — Initiates DS-101 challenge/response handshake to authenticate fill device
3. **AN/PYQ-10 Fill Device** — Transmits new key material (TEK, KEK, TRANSEC) encrypted under KEK
4. **Crypto Module** — Decrypts received key material using existing KEK; verifies SHA-256 hash; stores new keys in shadow registers (not yet active)
5. **Crypto Module** — Coordinates with VoIP Gateway to schedule 200 ms mute window during next voice frame boundary; activates new TEK atomically
6. **VoIP Gateway** — Acknowledges rekey; inserts 200 ms comfort noise during transition; resumes voice with new key; operators experience brief audio gap
7. **Crypto Module** — Retires old TEK (overwrites with zeros); updates audit log with timestamp, key ID, and operator ID; signals REKEY COMPLETE
8. **SIGSO** — Verifies REKEY COMPLETE indicator; disconnects fill device; turns key-switch to OPERATE

**Success End Condition:** New keys are active; old keys are retired; any active voice calls experience no more than 200 ms audio dropout; audit log updated.

#### UC-005 — Link Failover to Alternate Route
**Primary Actor:** Routing Subsystem (autonomous)  
**Level:** System  
**Related Requirements:** SR-004, SR-014, SUB-004, SUB-005  

**Goal:** When the primary RF link to HQ is lost (jamming, terrain masking, node failure), the routing subsystem automatically finds an alternate path within 15 seconds without operator intervention.

**Preconditions:**
- TCN is in NORMAL mode with active link to HQ
- At least one alternate relay node is within RF range
- OLSR routing table contains at least one alternate path to HQ

**Main Flow:**
1. **Routing Subsystem** — Detects 3 consecutive missed OLSR HELLO messages from HQ node (5-second detection window)
2. **Routing Subsystem** — Marks HQ link as FAILED in routing table; begins OLSR topology recalculation using Dijkstra algorithm on retained topology database
3. **Routing Subsystem** — Selects best alternate path (e.g., via Relay Node A → HQ); updates forwarding table; installs new route within 7 seconds
4. **VoIP Gateway** — Detects routing change notification; sends SIP re-INVITE to re-anchor media path via new route; RTP stream re-established
5. **Radio Subsystem** — Begins transmitting to alternate relay node on new link
6. **Routing Subsystem** — Continues monitoring failed HQ link; if link recovers (HELLO received), evaluates whether to switch back based on link quality metrics
7. **Operator** — Receives PATH CHANGED alert on operator panel; acknowledges

**Success End Condition:** Traffic is re-routed via alternate path within 15 seconds; voice call is re-established (may experience brief interruption); operator receives PATH CHANGED notification.


## 6. Interface Definitions

**Total:** 5 interfaces

| ID | Name | Type | Provider | Consumer |
|----|------|------|----------|----------|
| ICD-001 | RF Air Interface | Physical / Radio Frequency | Radio Subsystem (TCN) | Remote TCN node / SINCGARS radio / airborne relay |
| ICD-002 | IP Network Interface | Logical / Network | Routing Subsystem (TCN) | TACLAN switch, command terminals, Blue Force Tracker |
| ICD-003 | Voice Handset Interface | Physical / Audio | VoIP Gateway (TCN) | Operator handset / headset / vehicle intercom |
| ICD-004 | Crypto Key Fill Interface | Physical / Serial | Crypto Module (TCN) | AN/PYQ-10 Simple Key Loader (SKL) / DS-101 fill device |
| ICD-005 | Power Interface | Physical / Electrical | Power Management Subsystem (TCN) | All subsystems (Radio, Routing, VoIP, Crypto) |

### Interface Descriptions

#### ICD-001 — RF Air Interface
**Type:** Physical / Radio Frequency  
**Provider:** Radio Subsystem (TCN)  
**Consumer:** Remote TCN node / SINCGARS radio / airborne relay  

> The primary over-the-air interface between TCN nodes and between the TCN and legacy radio systems (SINCGARS, PRC-152). Carries encrypted voice, data, and network management traffic using FHSS/DSSS waveform.

**Key Data Characteristics:**
- net_data_rate_nominal: 64 kbps
- net_data_rate_anti_jam: 9.6 kbps minimum at J/S +20 dB
- frame_structure: TDMA, 20 ms frame, 8 slots
- error_correction: Rate-1/2 convolutional, K=7 + Reed-Solomon (255,239)

#### ICD-002 — IP Network Interface
**Type:** Logical / Network  
**Provider:** Routing Subsystem (TCN)  
**Consumer:** TACLAN switch, command terminals, Blue Force Tracker  

> Ethernet-based IP interface connecting the TCN to the TACLAN tactical local area network and providing connectivity to command systems, sensors, and remote operator terminals.

**Key Data Characteristics:**
- protocols: IPv4 (RFC 791), IPv6 (RFC 8200), OSPF v2 (RFC 2328) / OSPFv3 (RFC 5340), IEEE 802.1Q VLAN tagging
- max_vlans: 16
- mtu: 1500 bytes (standard) / 9000 bytes (jumbo frames optional)
- qos: DiffServ DSCP marking; EF queue for voice (DSCP 46)

#### ICD-003 — Voice Handset Interface
**Type:** Physical / Audio  
**Provider:** VoIP Gateway (TCN)  
**Consumer:** Operator handset / headset / vehicle intercom  

> Operator-facing audio interface for handset, headset, and speaker-microphone attachment. Provides push-to-talk (PTT) control and sidetone monitoring.

**Key Data Characteristics:**
- codec_to_rf: MELPe 2400 bps (NATO STANAG 4591)
- codec_to_ip: G.729A or MELPe 2400
- latency_one_way: 150 ms maximum end-to-end
- echo_cancellation: G.168 compliant, 64 ms tail length

#### ICD-004 — Crypto Key Fill Interface
**Type:** Physical / Serial  
**Provider:** Crypto Module (TCN)  
**Consumer:** AN/PYQ-10 Simple Key Loader (SKL) / DS-101 fill device  

> DS-101 compatible serial interface for loading, verifying, and deleting COMSEC key material from approved fill devices (AN/PYQ-10 SKL and compatible). Physically isolated from all other interfaces.

**Key Data Characteristics:**
- key_types_supported: TEK (Traffic Encryption Key), KEK (Key Encryption Key), TRANSEC (Transmission Security Key)
- max_key_storage: 16 key sets simultaneously
- key_integrity_check: SHA-256 hash post-load verification
- zeroisation_time: 500 ms maximum (hardware circuit)

#### ICD-005 — Power Interface
**Type:** Physical / Electrical  
**Provider:** Power Management Subsystem (TCN)  
**Consumer:** All subsystems (Radio, Routing, VoIP, Crypto)  

> Primary and secondary power inputs for vehicle power (28 VDC), external battery (BA-5590), and internal battery module. Includes hot-swap capability and power management telemetry bus.

**Key Data Characteristics:**
- telemetry_bus: I2C, 100 kHz, internal
- monitored_parameters: Input voltage (±0.5% accuracy), Battery state of charge (±2% accuracy), Subsystem current draw (per subsystem, ±5% accuracy), Temperature (NTC thermistor, ±1°C)


## 7. Verification Summary

**Total Test Cases:** 15  
**Total Traceability Entries:** 27  
**Estimated Test Duration:** 122.0 hours

| ID | Title | Type | Requirements | Duration (h) |
|----|-------|------|--------------|--------------|
| TC-001 | AES-256 Encryption Verification | Functional | SR-001, SUB-010 | 4.0 |
| TC-002 | Voice Call Setup Time | Performance | SR-002, SUB-008, SUB-009 | 3.0 |
| TC-003 | FHSS Hop Rate and Synchronisation | Performance | SR-003, SUB-001, SUB-002 | 6.0 |
| TC-004 | Link Failover and Re-routing Time | Functional / Performance | SR-004, SUB-005 | 4.0 |
| TC-005 | System Power-Up Time | Performance | SR-005 | 2.0 |
| TC-006 | Physical Ergonomics Inspection | Inspection | SR-006 | 1.0 |
| TC-007 | Crypto Key Load, Verify, and Zeroisation | Functional | SR-007, SUB-011, SUB-012 | 3.0 |
| TC-008 | Anti-Jam Performance at J/S +20 dB | Performance | SR-008, SUB-003 | 6.0 |
| TC-009 | COMSEC Rekey Without Voice Interruption | Performance | SR-009 | 2.0 |
| TC-010 | SINCGARS Waveform Interoperability | Interoperability | SR-010 | 4.0 |
| TC-011 | IP Network Dual-Stack and OSPF Routing | Functional | SR-011, SUB-006 | 3.0 |
| TC-012 | Battery Endurance — 72-Hour Test | Endurance | SR-012 | 75.0 |
| TC-013 | Hot-Swap Battery Module | Functional / Performance | SR-013 | 2.0 |
| TC-014 | MANET Mesh Self-Healing | Functional / Performance | SR-014, SUB-004 | 4.0 |
| TC-015 | GPS Position Accuracy and Time Synchronisation | Performance | SR-015, SUB-007 | 3.0 |

## 8. Appendix — Requirement Derivation Chain

The full three-level requirements derivation chain is:

```
Stakeholder Needs (SN-001 to SN-008)
    └── System Requirements (SR-001 to SR-015)
            └── Subsystem Requirements (SUB-001 to SUB-012)
                        └── Test Cases (TC-001 to TC-015)
```

All traceability links are validated by `traceability_checker.py`.
See `verification/traceability_matrix.csv` for the authoritative matrix.

---

_Generated by `doc_generator.py` — Tactical Communications Node MBSE Project_