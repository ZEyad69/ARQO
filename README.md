# ARQO

**An independent project by Zeyad Bakr**

ARQO is an early-stage project exploring how data analysts can understand the effect of data-quality issues on reported metrics before changing their data.

The intended workflow is:

1. Import tabular data from CSV or Excel.
2. Inspect data-quality findings with row-level evidence.
3. Select a metric and understand how identified issues affect it.
4. Review proposed cleaning operations and approve or reject them.
5. Export the resulting data and an auditable report.

> **Project status:** ARQO is in the design and early development stage. The repository currently contains product, requirements, architecture, database, and environment documentation. The product features described above are goals, not implemented capabilities. Do not use ARQO for production data or business decisions.

## Design principles

- Evidence-based data-quality findings.
- Transparent calculations and stated assumptions.
- Human approval before changing committed data.
- Reproducible results and an auditable operation history.
- Clear distinction between exact calculations, scenario-based ranges, and unknowns.

## Documentation

- [Development environment](docs/environment.md)
- [Product discovery](docs/product-discovery.md)
- [MVP-1 requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Database design](docs/database.md)

## Getting involved

ARQO is not yet ready for external code contributions because its application skeleton and reproducible development setup are still being built. At this stage, feedback on the documentation and product direction is welcome.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request. See the [Code of Conduct](CODE_OF_CONDUCT.md) and [Security Policy](SECURITY.md).

## Open-source core and commercial product

ARQO is planned as a source-available repository containing a separately licensed open-source core and proprietary commercial components.

- **Core Engine:** the files placed under [`core/`](core/README.md) are licensed under [Apache License 2.0](core/LICENSE).
- **Commercial product:** application UI, hosted services, paid features, deployment assets, and any other files not explicitly included in the Core Engine remain proprietary and are not licensed for reuse by this repository.
- **Scope matters:** the Apache license applies only to the Core Engine files identified by the licensing policy. It does not grant rights to the ARQO name, logos, trademarks, or proprietary product components.

Read the [licensing policy](docs/licensing.md) before using or contributing to the repository. The Core Engine is currently a scaffold/documentation boundary; no production-ready engine implementation is available yet.

## Creator

**Zeyad Bakr**  
[GitHub Profile](https://github.com/ZEyad69)
