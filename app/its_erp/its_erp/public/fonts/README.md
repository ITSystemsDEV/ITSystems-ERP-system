# Fonts

The same faces as the ITSystems website (ADR-008), self-hosted so the ERP never loads fonts from a CDN.
The files are the website's Latin, Latin-extended and Arabic subsets, taken from its build output.

| File | Family | Weights | Licence |
| --- | --- | --- | --- |
| `manrope-latin.woff2`, `manrope-latin-ext.woff2` | Manrope | 200–800 (variable) | SIL Open Font License 1.1 |
| `cairo-latin.woff2`, `cairo-arabic.woff2` | Cairo | 200–1000 (variable) | SIL Open Font License 1.1 |
| `plex-mono-400-latin.woff2`, `plex-mono-500-latin.woff2` | IBM Plex Mono | 400, 500 | SIL Open Font License 1.1 |

Licence text: https://openfontlicense.org. The `@font-face` rules are in `../css/its_brand.css`.
