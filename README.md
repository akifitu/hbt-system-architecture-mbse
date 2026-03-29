# HBT System Architecture — MBSE Repository

Model-Based Systems Engineering (MBSE) repository for a tactical communications system. The architecture is captured as structured YAML models with automated generation of SVG diagrams, markdown documentation, and traceability matrices.

## What This Demonstrates

- **Operational Analysis** — mission scenarios, stakeholder needs, and operational exchanges
- **System Context** — external actors, boundary interfaces, and system scope definition
- **Logical Architecture** — functional block decomposition with allocated functions
- **Interface Management** — complete internal/external interface catalog with verification methods
- **Model-to-Artifact Pipeline** — automated generation of diagrams and documents from the model

## Repository Structure

```
├── model/
│   ├── operational/
│   │   ├── operational_scenarios.yaml    # 4 mission scenarios
│   │   └── stakeholder_needs.yaml        # 5 stakeholders, 14 needs
│   ├── system_context/
│   │   └── system_context.yaml           # 8 external actors, 7 boundary interfaces
│   ├── logical/
│   │   └── logical_architecture.yaml     # 9 functional blocks, 11 interfaces
│   └── interfaces/
│       └── interface_catalog.yaml        # 9 external + 5 internal interfaces
├── scripts/
│   ├── model_loader.py                   # YAML model parser
│   ├── generate_diagrams.py              # SVG diagram generator
│   ├── generate_docs.py                  # Markdown documentation generator
│   └── generate_all.py                   # Master pipeline runner
├── exports/                              # Generated SVG diagrams
│   ├── system_context.svg
│   ├── logical_architecture.svg
│   └── interface_matrix.svg
├── generated/                            # Generated documentation
│   ├── architecture_summary.md
│   └── traceability_matrix.md
├── tests/
│   └── test_model.py                     # Model validation tests (20 tests)
└── requirements.txt
```

## Quick Start

```bash
pip install -r requirements.txt

# Validate the model
pytest tests/ -v

# Generate all artifacts (diagrams + docs)
python scripts/generate_all.py
```

## Generated Artifacts

### SVG Diagrams
- **System Context Diagram** — shows TCS boundary with all external actors
- **Logical Architecture** — functional block decomposition with allocated functions
- **Interface Matrix (N²)** — block-to-block interface connectivity

### Markdown Documents
- **Architecture Summary** — complete system description with all model views
- **Traceability Matrix** — maps stakeholder needs → scenarios → blocks → interfaces

## System Under Study

**Tactical Communications System (TCS)** — an integrated, software-defined tactical communications system providing secure voice, data, and video services for dismounted, mounted, and command-post echelons.

### Key Capabilities
- Multi-band RF (UHF, L-Band, C-Band)
- Software-defined waveforms (STANAG 4691)
- MANET mesh networking
- Type-1 encryption with OTAR
- Blue force tracking
- Coalition interoperability via cross-domain gateway

### Operational Scenarios
1. **FOB Voice & Data** — command post to dismounted patrols
2. **Convoy Mesh Relay** — ad-hoc mesh during movement
3. **Urban Building Clearance** — squad-level comms in RF-challenged environments
4. **Coalition Interoperability** — cross-domain data exchange

## Testing

```bash
pytest tests/ -v
```

20 tests validate model completeness, field presence, ID uniqueness, and structural integrity.

## License

MIT
