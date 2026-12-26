# ARQO Licensing Policy

**Status:** Initial policy for the early-stage repository.  
**Maintainer:** Zeyad Bakr.

ARQO is intended to use a split licensing model: an open-source Core Engine and a proprietary commercial product.

## 1. Open-source Core Engine

Only files located under `core/` and explicitly marked as part of the Core Engine are licensed under the Apache License, Version 2.0.

The authoritative license text is [core/LICENSE](../core/LICENSE). The Core Engine is intended to contain reusable, independently useful data-quality and metric-impact functionality.

At this early stage, `core/` is a licensing boundary and project scaffold. It does not yet contain a completed or production-ready engine.

## 2. Proprietary commercial product

Unless a file is explicitly included in the Core Engine scope above or separately licensed in writing, all other repository content is proprietary and all rights are reserved by the copyright holder.

This includes, where applicable:

- Commercial application UI and user experience.
- Hosted services, infrastructure, and deployment configuration.
- Paid features, account and billing systems.
- Proprietary integrations, workflows, and product-specific assets.
- Product branding, names, logos, and trademarks.
- Documentation outside the explicitly licensed Core Engine scope.

Public visibility on GitHub does not itself grant a license to reuse proprietary material.

## 3. Third-party materials

Third-party dependencies, assets, datasets, and contributions retain their own applicable licenses and notices. Do not assume they are covered by ARQO's Apache-2.0 license.

## 4. Contributions

Contributions intended for `core/` are submitted under Apache-2.0, unless a separate written agreement says otherwise. Contributions to proprietary product components are not accepted through this public repository under this policy.

See [CONTRIBUTING.md](../CONTRIBUTING.md).

## 5. Scope changes

The maintainer must update this policy whenever files move into or out of the Core Engine. Each Core Engine source file should carry an Apache-2.0 SPDX identifier and copyright notice where practical.

## Important

This document describes the intended licensing boundary; it is not a substitute for legal advice. Before distributing a mixed open-source/proprietary product, review the repository structure, contribution terms, third-party notices, and applicable law with qualified counsel.
