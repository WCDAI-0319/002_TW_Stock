---
name: release
description: Use only after explicit user approval of a validated Run Two candidate for authorized canonical promotion.
---

# Release

Release requires explicit user approval, frozen candidate identity, PIT/regression checks, source manifests/hashes, comparison basis, known limitations, and a rollback record. Only an authorized release may update canonical `MODEL/` authority, then records the version, decision, result, commit, and tag.

Never release from a diagnostic result, mutate Run One, cross a Job gate, or use 2026 outcomes before Job 5. A failed gate remains a documented failed release; it is not hidden or repaired in place.
