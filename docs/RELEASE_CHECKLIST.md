# SatyArt v0.1.0 Release Checklist

> **Current Status:** Ready for private verification and repository maintenance. **Not published to PyPI or TestPyPI; repository remains private.**

## Code & API Readiness
- [x] Exactly two public functional APIs exported (`satyart.beautify`, `satyart.export`) plus `satyart.__version__ == "0.1.0"`.
- [x] Strictly two built-in free styles (`"normal"` Botanical Terracotta default, `"premium"` Premium Editorial).
- [x] Zero heavy dependencies required at `import satyart` time; lazy imports across all 7 adapters and optional export engines.
- [x] Offline bundled OFL-1.1 fonts (`DM Sans`, `Lora`, `Inter`) packaged under `src/satyart/fonts/` with license texts (`OFL-*.txt`) and `THIRD_PARTY_NOTICES.md`.
- [x] Idempotent beautification, clean `normal <-> premium` switching, data/scale/semantic-color preservation, and `rcParams` neutrality.
- [x] Atomic staging writes (`os.replace`) and cleanup guarantees for `satyart.export()`.

## Quality, Packaging & Verification
- [x] Full automated test suite (`tests/test_*.py`) verified on Python `3.12.16` and Python `3.14.10`.
- [x] Representative beautification and export showcases generated and visually inspected (`examples/output/`).
- [x] Performance benchmarks and repeated-export memory checks completed cleanly.
- [x] `pyproject.toml` migrated to PEP 639 (`setuptools>=77.0.3`, `license = "MIT"`, `license-files = ["LICENSE", "THIRD_PARTY_NOTICES.md", "src/satyart/fonts/OFL-*.txt"]`), `urls`, `optional-dependencies`, `package-data`, classifiers, Python `>=3.9`.
- [x] `pip check` and `pip-audit` (`pypi` + `osv`) verified clean across Python `3.12.16` (`116` dists) and Python `3.14.10` (`115` dists): `0` broken requirements, `0` known vulnerabilities.
- [x] `python -m build` produces clean `.whl` and `.tar.gz` under `dist/`, verified by `python -m twine check dist/*`.
- [x] Clean zero-dependency `venv` install + clean Matplotlib wheel install tested end-to-end (`beautify` + `export`).

## Security & Legal Audit
- [x] Full repository and Git history scanned for API tokens, credentials, secrets, emails, machine paths, and unsafe network calls.
- [x] MIT `LICENSE`, font `OFL-1.1` licenses, and `THIRD_PARTY_NOTICES.md` audited.
- [x] `.gitignore` excludes virtual environments, caches, `.env`, IDE state, and build outputs (`dist/`, `build/`, `*.egg-info/`).

## Remaining Steps Before Public Release (Do Not Run Unless Explicitly Instructed)
1. When ready to publish publicly:
   - Flip GitHub repository visibility from private to public (if intended open-source).
   - Tag release cleanly (`git tag v0.1.0 && git push origin v0.1.0`).
   - Optionally smoke-test upload on **TestPyPI** (`twine upload --repository testpypi dist/*`) and verify install.
   - Publish to **PyPI** (`twine upload dist/*`).
