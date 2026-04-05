# TCN System Modes and State Machine
## Tactical Communications Node — Operational Mode Definitions
**Version:** 1.0 | **Status:** Baselined

---

## 1. Overview

The Tactical Communications Node operates in four primary modes: STARTUP,
NORMAL, DEGRADED, and EMERGENCY. A SHUTDOWN mode handles controlled
power-down. Mode transitions are governed by link quality, operator commands,
and system health status. All transitions are deterministic and logged.

---

## 2. System Mode State Machine (Mermaid)

```mermaid
stateDiagram-v2
    [*] --> STARTUP : Power applied

    STARTUP --> NORMAL : All subsystems PASS\nGPS acquired\nKeys loaded\nNetwork joined

    STARTUP --> FAULT : BIST failure\nor key load failure

    NORMAL --> DEGRADED : Link SNR < 6 dB\nor Packet Loss > 15%\nor One subsystem FAULT

    NORMAL --> EMERGENCY : Operator presses\nEMERGENCY button

    NORMAL --> SHUTDOWN : Operator initiates\nshutdown sequence

    DEGRADED --> NORMAL : Link recovers\n(SNR > 10 dB for 30s)\nand subsystems healthy

    DEGRADED --> EMERGENCY : All RF links FAIL\nor Operator command\nor Voice BER > 10⁻²

    DEGRADED --> SHUTDOWN : Operator initiates\nshutdown sequence

    EMERGENCY --> NORMAL : Operator cancels\nemergency\nand links restored

    EMERGENCY --> SHUTDOWN : Operator initiates\nshutdown sequence

    FAULT --> STARTUP : Operator resets\n(power cycle)

    SHUTDOWN --> [*] : Power removed
```

---

## 3. Mode Descriptions

### 3.1 STARTUP Mode

**Entry Condition:** Power applied to TCN
**Exit Conditions:** All BIST tests pass → NORMAL; Any BIST failure → FAULT
**Duration:** ≤90 seconds (SR-005)

**Activities performed during STARTUP:**
1. Hardware Built-In Self-Test (BIST) — all subsystems test internal memory, logic, and I/O
2. Crypto Module integrity verification — checks key storage hash; requires valid key load
3. GPS acquisition — attempts to acquire ≥4 satellite fix within 60 seconds
4. Network join — sends OLSR HELLO; builds initial topology table
5. Self-test report generation — logs pass/fail per subsystem to management interface
6. Operator panel ready — illuminates READY indicator on completion

**Operator interface:** STARTUP LED active; "INITIALISING" displayed on status screen
**Communications:** None (all RF inhibited during STARTUP)

---

### 3.2 NORMAL Mode

**Entry Conditions:**
- All BIST pass
- ≥1 COMSEC key loaded and verified
- GPS fix acquired (or holdover active)
- ≥1 peer node discovered in routing table

**Exit Conditions:**
- Link degradation → DEGRADED
- Operator EMERGENCY button → EMERGENCY
- Operator shutdown → SHUTDOWN

**Capabilities in NORMAL mode:**
- Full-rate voice (MELPe 2400 bps or G.729A)
- Full-rate data (64 kbps nominal)
- FHSS at full hop rate (100 hops/s)
- All subsystems operating at rated performance
- Mesh network active with full routing table
- Management interface (SNMP/SSH) accessible

**Performance thresholds maintained:**
- RF link SNR: ≥12 dB
- Voice BER: ≤1×10⁻⁴
- Data throughput: ≥64 kbps
- GPS timing: ≤1 µs UTC offset
- Packet loss: ≤5%

**Operator interface:** GREEN "NORMAL" indicator; full status display active

---

### 3.3 DEGRADED Mode

**Entry Conditions (any one triggers transition):**
- RF link SNR falls below 6 dB for >5 consecutive seconds
- Packet loss exceeds 15% over a 10-second measurement window
- One (non-critical) subsystem reports FAULT (e.g., GPS loss)
- Routing table convergence fails (no path to HQ for >5 s)

**Exit Conditions:**
- Link recovery (SNR >10 dB sustained for 30 s) → NORMAL
- All RF paths fail → EMERGENCY
- Operator EMERGENCY button → EMERGENCY
- Operator shutdown → SHUTDOWN

**Autonomous actions on DEGRADED entry:**
1. VoIP Gateway: Switches to MELPe 600 bps codec to reduce bandwidth
2. Radio Subsystem: Increases Tx power to maximum 50 W
3. Routing Subsystem: Activates secondary path; suspends non-voice traffic
4. Power Management: Activates power-saving mode for non-essential functions
5. Operator panel: Illuminates AMBER "DEGRADED" indicator; sounds alert tone

**Reduced capabilities:**
- Voice at reduced quality (MELPe 600 bps or lower MOS)
- Data throughput reduced to ≥9.6 kbps
- Non-essential services suspended (OAM traffic, BFT updates)

**Monitoring thresholds:**
- Recovery trigger: SNR >10 dB sustained ≥30 s + packet loss <5%
- Emergency trigger: All known routes fail + voice BER >1×10⁻²

**Operator interface:** AMBER "DEGRADED" indicator; degraded services listed on status display

---

### 3.4 EMERGENCY Mode

**Entry Conditions (any one triggers transition):**
- Operator presses EMERGENCY button (any mode)
- All RF link paths fail simultaneously
- Routing Subsystem loses all peer nodes for >30 seconds
- Voice BER exceeds 1×10⁻² (unintelligible audio)

**Exit Conditions:**
- Operator cancels emergency AND at least one link restored → NORMAL
- Operator shutdown → SHUTDOWN

**Autonomous actions on EMERGENCY entry:**
1. System loads pre-stored emergency SOI (single-channel frequency)
2. Crypto Module switches to emergency TEK (key slot 3)
3. Radio Subsystem disables FHSS; switches to single-channel operation
4. VoIP Gateway switches to SC analogue voice mode for maximum compatibility
5. All data services suspended (voice-only emergency net)
6. Operator panel illuminates RED "EMERGENCY" indicator; continuous alert tone

**Emergency net characteristics:**
- Single-channel frequency (from stored emergency SOI)
- Analogue FM or SC digital voice (non-FH)
- Maximum transmit power (50 W)
- Crypto: Emergency TEK active (separate from normal COMSEC)
- No data, no management traffic — voice only

**Operator interface:** RED "EMERGENCY" indicator; alert tone; minimal status display

---

### 3.5 FAULT Mode

**Entry Conditions:**
- BIST failure during STARTUP (any critical subsystem: Radio, Crypto, Routing)
- Hardware fault detected at runtime (watchdog timeout, memory corruption)

**Exit Conditions:**
- Operator power-cycles TCN → STARTUP

**Actions in FAULT mode:**
1. All RF transmission inhibited immediately
2. ZEROISE key material if tamper circuit indicates physical compromise
3. Log fault code and affected subsystem to non-volatile fault log
4. Display fault code on operator panel
5. Illuminate RED "FAULT" indicator; steady alarm

**Operator interface:** RED "FAULT" indicator; fault code displayed; operator must power cycle

---

### 3.6 SHUTDOWN Mode

**Entry Conditions:**
- Operator initiates shutdown from any operational mode (NORMAL, DEGRADED, EMERGENCY)

**Actions during SHUTDOWN:**
1. Announce network departure via OLSR signalling (graceful leave)
2. Complete any in-progress voice calls with 5-second grace period
3. Save current routing table and configuration to non-volatile storage
4. Crypto Module: Retire active TEK to key vault (does NOT zeroise); logs closure
5. Power Management: Sequenced power removal (Crypto last, to ensure key vault write)
6. All RF inhibited after OLSR departure message transmitted

**Duration:** ≤30 seconds from operator initiation to power removal
**Operator interface:** "SHUTTING DOWN" on status display; all LEDs extinguish sequentially

---

## 4. Transition Summary Table

| From \ To      | STARTUP | NORMAL | DEGRADED | EMERGENCY | FAULT | SHUTDOWN |
|----------------|:-------:|:------:|:--------:|:---------:|:-----:|:--------:|
| **STARTUP**    | —       | ✓ (BIST pass) | —   | —         | ✓ (BIST fail) | — |
| **NORMAL**     | —       | —      | ✓ (link degrade) | ✓ (operator/link fail) | — | ✓ (operator) |
| **DEGRADED**   | —       | ✓ (recovery) | —   | ✓ (all paths fail) | — | ✓ (operator) |
| **EMERGENCY**  | —       | ✓ (operator cancel + link) | — | — | — | ✓ (operator) |
| **FAULT**      | ✓ (power cycle) | — | —   | —         | —     | — |
| **SHUTDOWN**   | —       | —      | —        | —         | —     | — (terminal) |

---

## 5. Mode-Dependent Service Matrix

| Service                  | STARTUP | NORMAL | DEGRADED | EMERGENCY |
|--------------------------|:-------:|:------:|:--------:|:---------:|
| Voice (MELPe 2400)       | ✗       | ✓      | Reduced  | ✓ (SC)    |
| Data (64 kbps)           | ✗       | ✓      | ✗        | ✗         |
| Data (9.6 kbps)          | ✗       | ✓      | ✓        | ✗         |
| FHSS Operation           | ✗       | ✓      | Reduced  | ✗         |
| MANET Routing (OLSR)     | ✗       | ✓      | ✓        | ✗         |
| GPS / NTP                | ✓ (acquiring) | ✓ | ✓ (holdover) | ✓ (holdover) |
| Management (SNMP/SSH)    | ✗       | ✓      | Limited  | ✗         |
| Blue Force Tracking      | ✗       | ✓      | ✗        | ✗         |
| Key Fill (DS-101)        | ✓       | ✓      | ✓        | ✗ (locked)|
| Zeroisation              | ✗       | ✓      | ✓        | ✓         |

---

## 6. Related Requirements

| Requirement | Mode Addressed          |
|-------------|-------------------------|
| SR-004      | DEGRADED → failover     |
| SR-005      | STARTUP ≤90 seconds     |
| SR-007      | Key fill / zeroisation  |
| SR-009      | Rekey during NORMAL     |
| SR-014      | DEGRADED self-healing   |
| UC-001      | NORMAL mode operation   |
| UC-002      | DEGRADED mode operation |
| UC-003      | EMERGENCY mode operation|
| UC-005      | NORMAL → DEGRADED failover |
