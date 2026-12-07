# Hero collage: image credits

`hero.jpg`, `thumb.jpg` and the two alternatives in this folder (`variant-b.jpg`, `variant-c.jpg`) are a
collage cut from the photographs below by `collage.py`. Every cut-out is a real photograph or a scanned
printed advertisement; nothing in a cut-out is generated. The script draws only the board, the tape and
the typed paper labels.

Because several sources are CC BY-SA, the collage is shared under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

| Element | Title | Author | Licence | Source |
|---|---|---|---|---|
| Whitfield Diffie | Whitfield Diffie Royal Society | Duncan.Hull | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Whitfield_Diffie_Royal_Society.jpg) |
| Martin Hellman | Martin-Hellman | .:Ajvol:. (English Wikipedia) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Martin-Hellman.jpg) |
| The Earth | The Earth seen from Apollo 17 (The Blue Marble) | NASA, Apollo 17 crew | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg) |
| Quantum computer | IBM Quantum System One | OJB Quantum | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:IBM_Quantum_System_One.jpg) |
| Server rack | Server Rack | Tony Webster | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Server_Rack_(54126210834).jpg) |
| Dark brown shoes | Dark brown Loake Aldwych oxfords | Nick-D | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Dark_brown_Loake_Aldwych_oxfords.jpg) |
| Tan shoes | Acorn captoes side | ASuitableWardrobe | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Acorn_captoes_side.JPG) |
| Yellow shoelace | Knoten 001 2024 02 20 | Friedrich Haag | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Knoten_001_2024_02_20.jpg) |
| Padlock | Three padlocks | Mx. Granger | CC0 | [Commons](https://commons.wikimedia.org/wiki/File:Three_padlocks.jpg) |
| Typewriter | Underwood Standard Typewriter No. 5 (colored) | Unknown (Shipman-Ward advertisement) | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Underwood_Standard_Typewriter_No._5_(colored).jpg) |

To rebuild, from this folder: `python3 collage.py --cache <dir> --out .. --variant a` writes `../hero.jpg`
and `../thumb.jpg`; `python3 collage.py --cache <dir> --out . --variant b --name variant-b` (and `c`) writes
the alternatives. It needs Pillow and numpy; the sources download once into `<dir>`.
