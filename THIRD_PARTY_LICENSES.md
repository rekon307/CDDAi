# Third-Party Licenses

This document lists third-party software and content used by CDDAi along with their respective licenses.

---

## Cataclysm: Dark Days Ahead (CDDA)

**Project:** Cataclysm: Dark Days Ahead
**Website:** https://cataclysmdda.org/
**Repository:** https://github.com/CleverRaven/Cataclysm-DDA
**License:** Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)

### License Summary

Cataclysm: Dark Days Ahead is licensed under CC BY-SA 3.0, which permits:
- **Sharing** — copy and redistribute the material in any medium or format
- **Adaptation** — remix, transform, and build upon the material for any purpose, even commercially

Under the following terms:
- **Attribution** — You must give appropriate credit, provide a link to the license, and indicate if changes were made
- **ShareAlike** — If you remix, transform, or build upon the material, you must distribute your contributions under the same license

### Full License Text

**Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)**

This is a human-readable summary of (and not a substitute for) the license. [Full legal text available at](https://creativecommons.org/licenses/by-sa/3.0/legalcode).

**You are free to:**
- **Share** — copy and redistribute the material in any medium or format
- **Adapt** — remix, transform, and build upon the material for any purpose, even commercially

**Under the following terms:**
- **Attribution** — You must give appropriate credit, provide a link to the license, and indicate if changes were made. You may do so in any reasonable manner, but not in any way that suggests the licensor endorses you or your use.
- **ShareAlike** — If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original.
- **No additional restrictions** — You may not apply legal terms or technological measures that legally restrict others from doing anything the license permits.

**Notices:**
- You do not have to comply with the license for elements of the material in the public domain or where your use is permitted by an applicable exception or limitation.
- No warranties are given. The license may not give you all of the permissions necessary for your intended use. For example, other rights such as publicity, privacy, or moral rights may limit how you use the material.

### Attribution for CDDAi

CDDAi uses Cataclysm: Dark Days Ahead as a bundled dependency for autonomous gameplay demonstration. The CDDAi project:
- Does not modify CDDA source code or game content
- Provides automation and AI-assisted gameplay on top of the unmodified CDDA game
- Distributes CDDA via automated setup scripts that download official releases
- Maintains this attribution file and README credits as required by CC BY-SA 3.0

**CDDA Version Used:** 0.H (Herbert) or latest stable release
**Attribution Statement:** Cataclysm: Dark Days Ahead © CleverRaven and contributors, licensed under CC BY-SA 3.0

---

## Python Dependencies

CDDAi also uses the following Python packages, each with their own licenses:

### pexpect 4.9.0
**License:** ISC License
**Repository:** https://github.com/pexpect/pexpect
**Purpose:** Terminal automation for controlling CDDA process

### pytest 7.4.3+
**License:** MIT License
**Repository:** https://github.com/pytest-dev/pytest
**Purpose:** Testing framework (development dependency)

### mypy 1.7.1+
**License:** MIT License
**Repository:** https://github.com/python/mypy
**Purpose:** Static type checking (development dependency)

### black 23.12.1+
**License:** MIT License
**Repository:** https://github.com/psf/black
**Purpose:** Code formatting (development dependency)

---

## License Compliance

For detailed licensing information on Python dependencies, please refer to their respective repositories or run:
```bash
pip show <package-name>
```

Last Updated: 2025-10-12
