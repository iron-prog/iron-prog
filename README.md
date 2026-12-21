# Hi, I'm Deepak Tiwari.

I contribute to open-source software, with a focus on reliability, backend systems, and software supply-chain security. I enjoy investigating bugs, understanding how systems fit together, and turning reproducible failures into maintainable fixes.

[LinkedIn](https://www.linkedin.com/in/deepak-tiwari-dev/) · [Email](mailto:dt915725.email@gmail.com) · 
[Portfolio](https://iron-prog.github.io/)

## Open-source contributions

- **[MusicBrainz Picard](https://github.com/metabrainz/picard)** — metadata correctness, synchronized lyrics, file handling, plugin translation tooling, regression tests and cross-platform reviews.
- **[Hiero Analytics](https://github.com/hiero-hackers/analytics)** — dependency landscape analysis, historical contributor roles and analytics pipelines.
- **[Hiero Python SDK](https://github.com/hiero-ledger/hiero-sdk-python)** — contributions to the Python SDK.

### Selected work

<!-- FEATURED:START -->
| Contribution | Engineering focus | Status |
| --- | --- | --- |
| [Picard #3710](https://github.com/metabrainz/picard/pull/3710) | Prevent loss of synchronized lyric text and save failures caused by duplicate timestamps | Merged |
| [Picard #3719](https://github.com/metabrainz/picard/pull/3719) | Preserve WavPack audio and correction-file associations during rename and move | Open |
| [Picard #3702](https://github.com/metabrainz/picard/pull/3702) | Reduce false-positive plugin translation extraction warnings | Merged |
| [Hiero Analytics #736](https://github.com/hiero-hackers/analytics/pull/736) | Resolve historical contributor roles from governance Git history | Merged |
<!-- FEATURED:END -->

### Selected code reviews

- [Picard #3715](https://github.com/metabrainz/picard/pull/3715) — reproduced issues involving session cancellation, autosave and view-update suspension.
- [Picard #3711](https://github.com/metabrainz/picard/pull/3711) — tested native macOS shortcuts and reported a regression that offscreen tests did not catch.

## Independent research

**[Software supply-chain research](https://github.com/iron-prog/bear-supply-chain-research)**

An exploratory project for analyzing open-source supply-chain evidence using CycloneDX SBOMs, OpenSSF Scorecard, OSV and normalized package identities. The prototype includes reproducible reports, provenance verification and offline validation.

I am also contributing to [Hiero's SBOM dependency landscape work](https://github.com/hiero-hackers/analytics/issues/672), exploring repository adoption, dependency versions and shared package identities.

## Recent activity

The following lists are updated automatically from public GitHub activity.

### Recently merged pull requests

<!-- MERGED:START -->
- [PICARD-3633: Fix duplicate synchronized lyrics timestamp handling](https://github.com/metabrainz/picard/pull/3710) — metabrainz/picard #3710
- [PICARD-3626: Reduce false-positive translation extraction warnings](https://github.com/metabrainz/picard/pull/3702) — metabrainz/picard #3702
- [Resolve historical contributor roles from governance Git history](https://github.com/hiero-hackers/analytics/pull/736) — hiero-hackers/analytics #736
- [PICARD-3500: implement picard-cli plugins translations commands](https://github.com/metabrainz/picard/pull/3659) — metabrainz/picard #3659
- [feat: add PR responsiveness metrics](https://github.com/hiero-hackers/analytics/pull/745) — hiero-hackers/analytics #745
- [fix: calculate section freshness from source data](https://github.com/hiero-hackers/analytics/pull/613) — hiero-hackers/analytics #613
<!-- MERGED:END -->

### Recently updated pull requests I've reviewed

<!-- REVIEWS:START -->
- [PICARD-3460: Improve session save/load performance and add progress dialog with cancellation](https://github.com/metabrainz/picard/pull/3715) — metabrainz/picard #3715
- [chore: remove leftover PR-DRAFT-clpr.md from main](https://github.com/hiero-hackers/analytics/pull/747) — hiero-hackers/analytics #747
- [PICARD-2536: Show the Delete shortcut for the Remove action](https://github.com/metabrainz/picard/pull/3711) — metabrainz/picard #3711
- [PICARD-3091: Handle FIFO created by a concurrent instance on startup](https://github.com/metabrainz/picard/pull/3699) — metabrainz/picard #3699
<!-- REVIEWS:END -->

## Currently exploring

- Lyrics and associated-file architecture in MusicBrainz Picard.
- Dependency identity, SBOM quality and software supply-chain risk.
- Reliable Python systems, testing and software architecture.
