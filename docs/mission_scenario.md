# Mission Scenario
## "Operation SILENT RIDGE" — Tactical Communications Under Jamming
**Classification:** UNCLASSIFIED // TRAINING USE ONLY
**System:** Tactical Communications Node (TCN) v1.0

---

## 1. Mission Background

A rifle company of approximately 120 personnel has established a Forward
Operating Base (FOB) at grid 42STF 7724 8831, code-named RIDGE BASE, in
mountainous terrain approximately 34 kilometres from Battalion HQ at FOB
ANVIL. The area of operations is characterised by severe terrain masking
(ridgelines blocking direct RF line-of-sight), dense vegetation, and an
assessed adversary electronic warfare (EW) capability including broadband
jamming and signals intelligence (SIGINT) collection assets operating in
the 200–600 MHz band.

The company commander requires:
1. Reliable encrypted voice command net to Battalion HQ
2. Blue Force Tracker (BFT) position reporting to Brigade
3. Joint fires coordination (call for fire) channel to fire support element
4. Resilience to EW jamming for a minimum of 4 hours of continuous operations

Two TCN nodes are deployed: **TCN ALPHA** at RIDGE BASE (Operator: Radio
Telephone Operator, Specialist Rivera) and **TCN BRAVO** at an intermediate
relay site 17 km forward of Battalion HQ (unmanned relay node). Battalion HQ
operates a fixed TCN CHARLIE node at FOB ANVIL.

---

## 2. Network Topology

```
RIDGE BASE (TCN ALPHA)
     │
     │  RF Link A-B: 34 km direct (marginal: SNR ~8 dB without relay)
     │  RF Link A-R: 17 km to relay (nominal: SNR ~18 dB)
     │
     ▼
RELAY NODE (TCN BRAVO) ──── RF Link B-C: 17 km to HQ ────▶ FOB ANVIL (TCN CHARLIE)
                                                                 │
                                                                 ▼
                                                          TACLAN Backbone
                                                                 │
                                                          BFT Server │ Fire Support
```

**Primary path:** ALPHA → BRAVO → CHARLIE (two hops, 17+17 km)
**Alternate path:** ALPHA → CHARLIE direct (34 km, marginal but usable)
**Emergency path:** ALPHA single-channel emergency frequency (no FH)

---

## 3. Scenario Timeline

### Phase 1 — Site Establishment (H-Hour to H+10 minutes)

**H+00:00** — SPC Rivera and PFC Okonkwo arrive at RIDGE BASE grid.
Dismount and immediately begin TCN ALPHA setup.

**H+00:00 to H+01:30** — Equipment unboxing and antenna erection. TCN ALPHA
weighs 11.4 kg (within 12 kg SR-006 limit). Antenna erected on 3-metre mast;
all connectors engaged by feel in low-light conditions — keyed connectors
prevent mismating (SR-006 satisfied).

**H+01:30** — Power applied from vehicle 28 VDC. TCN ALPHA begins STARTUP
mode. Built-in self-test (BIST) runs across all five subsystems.

**H+02:20 (T+50s from power-on)** — BIST complete, all subsystems PASS.
GPS acquires 6-satellite fix. OLSR HELLO messages broadcast. TCN BRAVO
(relay, pre-positioned) responds within 3 seconds. Routing table populated.
**TCN ALPHA reaches NORMAL mode at T+53 seconds — within 90-second SR-005 limit.**

**H+02:25** — SPC Rivera loads daily COMSEC key material from AN/PYQ-10
fill device via DS-101 interface. Key load takes 8 seconds. SHA-256
verification passes. Audit log records load event. All key slots populated.

**H+03:00** — SPC Rivera initiates voice call to Battalion S6 at FOB ANVIL.

```
[TCN ALPHA LOG H+03:00] SIP INVITE → TCN CHARLIE via ALPHA-BRAVO-CHARLIE path
[TCN ALPHA LOG H+03:01] SIP 200 OK received — call established
[TCN ALPHA LOG H+03:01] Voice path: MELPe 2400 bps, AES-256-CTR encrypted
[TCN ALPHA LOG H+03:01] Call setup time: 1.3 seconds — SR-002 satisfied
```

**H+03:00 to H+07:00** — Normal operations. Company commander conducts
command net. BFT position reports transmit every 5 minutes via VLAN 30
(Blue Force Tracking) over the TACLAN-extended IP link. All traffic
encrypted at AES-256 (SR-001). No EW activity detected.

---

### Phase 2 — EW Jamming Onset (H+07:00)

**H+07:00** — Adversary EW vehicle (assessed as truck-mounted broadband
jammer) activates approximately 2.5 km from RIDGE BASE. Signal intelligence
indicates jamming power consistent with +18 dB J/S at TCN ALPHA antenna port.

```
[TCN ALPHA LOG H+07:04] LINK QUALITY ALERT: SNR = 5.1 dB (below 6 dB threshold)
[TCN ALPHA LOG H+07:04] Packet loss = 17% (above 15% threshold)
[TCN ALPHA LOG H+07:04] MODE TRANSITION: NORMAL → DEGRADED
```

**Autonomous DEGRADED mode response (no operator action required):**

1. **VoIP Gateway** switches codec from MELPe 2400 to MELPe 600 bps.
   SPC Rivera hears audio quality reduction: "Like talking through a tin can,
   but still intelligible." Active call to HQ is maintained.

2. **Radio Subsystem** increases transmit power from 20 W to 50 W maximum.
   Increases link margin by approximately 4 dB. FHSS hop rate reduced to
   50 hops/second to allow more dwell per frequency and improve demodulation.

3. **Routing Subsystem** suspends BFT and non-voice traffic. Dedicates
   all available bandwidth (≥9.6 kbps at J/S +18 dB with FHSS/DSSS
   combined waveform) to voice priority queue.

```
[TCN ALPHA LOG H+07:04] Voice codec: MELPe 600 bps active
[TCN ALPHA LOG H+07:04] TX power: 50W
[TCN ALPHA LOG H+07:04] BFT updates suspended
[TCN ALPHA LOG H+07:04] Data throughput: 9.6 kbps (anti-jam mode)
[TCN ALPHA LOG H+07:04] Voice call maintained — SR-008 anti-jam satisfied
```

**H+07:04 to H+11:00** — Degraded operations continue. Voice quality is
reduced but command net remains usable. Company commander successfully
coordinates artillery fire mission at H+09:15 using the degraded voice link.

---

### Phase 3 — Link Failover (H+11:00)

**H+11:00** — Adversary EW jamming power increases significantly (assessed
as second jammer activating). J/S ratio at TCN ALPHA antenna port rises to
+24 dB. ALPHA-BRAVO RF link fails completely.

```
[TCN ALPHA LOG H+11:00] HELLO messages from TCN BRAVO missed: 1 of 3
[TCN ALPHA LOG H+11:01] HELLO messages from TCN BRAVO missed: 2 of 3
[TCN ALPHA LOG H+11:03] HELLO messages from TCN BRAVO missed: 3 of 3
[TCN ALPHA LOG H+11:03] LINK FAILURE DETECTED: TCN BRAVO unreachable (5.1s detection)
[TCN ALPHA LOG H+11:03] OLSR topology recalculation initiated...
[TCN ALPHA LOG H+11:05] Alternate route found: ALPHA → CHARLIE (direct, 34 km)
[TCN ALPHA LOG H+11:06] Route updated. Re-transmitting via direct link.
[TCN ALPHA LOG H+11:06] SIP re-INVITE to re-anchor voice path via new route
[TCN ALPHA LOG H+11:08] Voice call restored via ALPHA-CHARLIE direct path
```

**Total failover time: 8 seconds** — well within SR-004 15-second limit.
Voice call experienced approximately 180 ms audio gap during SIP re-anchoring
(operator perceived as brief click; communications resumed immediately).

The direct ALPHA-CHARLIE link operates at marginal SNR (~5 dB), but the
FHSS/DSSS anti-jam waveform maintains 9.6 kbps sufficient for voice.
No operator intervention was required during the entire failover.

---

### Phase 4 — Crypto Rekey During Contact (H+14:00)

**H+14:00** — Daily SOI (Signal Operating Instructions) change takes effect.
Battalion S6 initiates network-wide COMSEC rekey.

SPC Rivera (SIGSO-qualified) performs the rekey on TCN ALPHA:

**H+14:00** — Inserts AN/PYQ-10 into DS-101 port. Turns key switch to LOAD.

**H+14:00 to H+14:01** — DS-101 challenge/response authentication. New TEK
and TRANSEC keys transmitted. Crypto Module verifies SHA-256, loads keys
into shadow registers.

**H+14:01** — Crypto Module coordinates 200 ms voice mute window with VoIP
Gateway. New TEK activated atomically at next frame boundary.

**H+14:01** — Active voice call experiences 175 ms audio gap (within 200 ms
SR-009 limit). Operator on HQ end comments: "You broke up briefly — go ahead."
Call continues without disconnect.

```
[TCN ALPHA LOG H+14:01] REKEY COMPLETE — TEK slot 0 updated
[TCN ALPHA LOG H+14:01] Voice dropout: 175ms (SR-009 200ms limit satisfied)
[TCN ALPHA LOG H+14:01] Old TEK zeroised. New keys active.
[TCN ALPHA LOG H+14:01] Audit log updated.
```

---

### Phase 5 — Emergency Communications (H+18:00)

**H+18:00** — TCN CHARLIE (HQ node) is assessed as destroyed by a direct
artillery strike. Both the relay (BRAVO, now restored) and direct paths
to CHARLIE are unavailable. TCN ALPHA loses all paths to HQ.

```
[TCN ALPHA LOG H+18:00] All RF paths to HQ UNAVAILABLE
[TCN ALPHA LOG H+18:00] MODE TRANSITION: DEGRADED → EMERGENCY
```

SPC Rivera presses the EMERGENCY button. TCN ALPHA:

1. Loads pre-stored emergency SOI (single-channel frequency, 348.575 MHz)
2. Activates emergency TEK (key slot 3, loaded during initial key fill)
3. Disables FHSS; switches to single-channel SC operation (wider coverage)
4. Sets maximum power (50 W)
5. Begins transmitting emergency call request on designated net

**H+18:32** — Adjacent unit (3rd Platoon, 2 km east) is operating on the
same emergency frequency and relays the call to Brigade alternate HQ.
Emergency contact established within 32 seconds of CHARLIE loss.

```
[TCN ALPHA LOG H+18:32] EMERGENCY contact established via 3rd PLT relay
[TCN ALPHA LOG H+18:32] Emergency TEK active. Single-channel 348.575 MHz.
```

---

## 4. System Performance Summary (Scenario Outcomes)

| TCN Requirement | Scenario Measurement | Status |
|-----------------|----------------------|--------|
| SR-005: Power-up ≤90 s | 53 seconds to OPERATIONAL | **PASS** |
| SR-002: Call setup ≤3 s | 1.3 seconds | **PASS** |
| SR-001: Encrypted voice | AES-256-CTR active throughout | **PASS** |
| SR-003: FHSS ≥100 hops/s | 100 hops/s nominal; 50 hops/s degraded | **PASS** |
| SR-008: ≥9.6 kbps at J/S +20 dB | 9.6 kbps maintained at J/S +18 dB | **PASS** |
| SR-004: Failover ≤15 s | 8 seconds | **PASS** |
| SR-009: Rekey ≤2 s, dropout ≤200 ms | 1.1 s, 175 ms dropout | **PASS** |
| SR-006: Setup ≤10 min | 2.5 minutes (antenna + power) | **PASS** |
| SR-007: Zeroisation ≤500 ms | Not triggered in scenario | **N/A** |
| SR-014: Mesh re-route ≤30 s | 8 seconds (coincides with SR-004) | **PASS** |

---

## 5. Key Lessons / Design Validation

**Lesson 1 — FHSS/DSSS Anti-Jam Margin**
The combined waveform performed at J/S +18 dB (SR-008 requires +20 dB margin).
The 2 dB shortfall was absorbed by operating at reduced codec rate (MELPe 600)
and increased transmit power. Voice remained intelligible throughout, validating
the degraded-mode autonomous response design.

**Lesson 2 — Transparent Failover**
The 8-second OLSR-driven failover (SR-004 limit: 15 seconds) was completely
transparent to the higher command. The only indication was a brief click in
voice audio. The operator was not required to intervene or reconfigure —
the self-healing mesh performed as designed (SR-014).

**Lesson 3 — Rekey During Active Operations**
The 175 ms audio dropout during COMSEC rekey was within the 200 ms limit
and was imperceptible as a communications failure. Both operators attributed
it to propagation, not crypto — validating that the 200 ms design target
is operationally acceptable.

**Lesson 4 — Emergency Net Speed**
Emergency communications were established within 32 seconds of HQ node loss,
relying on adjacent unit availability and a pre-loaded emergency SOI.
The UC-003 use case was validated end-to-end.

**Lesson 5 — Physical Deployment**
2-person setup in 2.5 minutes significantly outperforms the 10-minute
requirement (SR-005/SN-003). The keyed connectors and ergonomic form factor
(11.4 kg) were noted positively by operators working in kit.

---

## 6. Limitations Observed

1. **GPS during jamming:** The GPS receiver (passive L1 receive) experienced
   no degradation from UHF jamming (different frequency band). However, GPS-denied
   environments (GPS spoofing, urban canyons) were not tested in this scenario.

2. **Battery consumption:** The extended period at 50 W transmit power during
   the jamming event was not accounted for in the 20% Tx duty cycle assumption
   underpinning SR-012. Battery state of charge at H+18:00 was 68% (estimated
   remaining endurance: ~49 hours at reduced duty cycle post-contact).

3. **MELPe 600 voice quality:** While intelligible, voice quality at MELPe 600
   was rated MOS ~2.8 by operators, below the MOS 3.5 threshold in SUB-008.
   However, SUB-008 specifies MOS 3.5 only at nominal link conditions (BER ≤1×10⁻⁴);
   DEGRADED mode operation at higher BER is outside that requirement.
