# Third-Party Licenses

This document lists all third-party software components used by CDDAi and their respective licenses.

## Cataclysm: Dark Days Ahead (CDDA)

**License:** Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)

**Project:** Cataclysm: Dark Days Ahead
**Source:** https://github.com/CleverRaven/Cataclysm-DDA
**Website:** https://cataclysmdda.org/

### License Text

```
Creative Commons Attribution-ShareAlike 3.0 Unported License

THE WORK (AS DEFINED BELOW) IS PROVIDED UNDER THE TERMS OF THIS CREATIVE
COMMONS PUBLIC LICENSE ("CCPL" OR "LICENSE"). THE WORK IS PROTECTED BY
COPYRIGHT AND/OR OTHER APPLICABLE LAW. ANY USE OF THE WORK OTHER THAN AS
AUTHORIZED UNDER THIS LICENSE OR COPYRIGHT LAW IS PROHIBITED.

BY EXERCISING ANY RIGHTS TO THE WORK PROVIDED HERE, YOU ACCEPT AND AGREE
TO BE BOUND BY THE TERMS OF THIS LICENSE. TO THE EXTENT THIS LICENSE MAY
BE CONSIDERED TO BE A CONTRACT, THE LICENSOR GRANTS YOU THE RIGHTS
CONTAINED HERE IN CONSIDERATION OF YOUR ACCEPTANCE OF SUCH TERMS AND
CONDITIONS.

Full license text: https://creativecommons.org/licenses/by-sa/3.0/legalcode
```

### Usage in CDDAi

CDDAi uses CDDA's game executable and data files for:
- Automated gameplay testing
- Game state parsing (JSON data files)
- Terminal automation for AI agent development

CDDAi does not modify CDDA's game content or distribute modified versions of CDDA.
CDDAi is a separate project that interacts with CDDA as an external process.

### Attribution

Cataclysm: Dark Days Ahead is developed by:
- CleverRaven and the CDDA community
- Contributors listed at: https://github.com/CleverRaven/Cataclysm-DDA/graphs/contributors

## Python Dependencies

The following Python packages are used by CDDAi (see requirements.txt):

### pexpect

**License:** ISC License
**Version:** 4.9.0
**Source:** https://github.com/pexpect/pexpect

```
ISC LICENSE

This license applies to parts of the code originating from Pexpect
[https://github.com/pexpect/pexpect]

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
```

### pytest

**License:** MIT License
**Version:** 7.4.3
**Source:** https://github.com/pytest-dev/pytest

```
MIT License

Copyright (c) 2004-2024 Holger Krekel and others

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

**Note:** This document is maintained as part of Story 0.1 (CDDA Distribution Management).
For the most up-to-date list of dependencies, refer to `requirements.txt` and `pyproject.toml`.
