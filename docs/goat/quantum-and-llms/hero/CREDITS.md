# Hero collage: image credits

`hero.jpg`, `thumb.jpg` and the two alternatives in this folder (`variant-b.jpg`, `variant-c.jpg`) are a
collage cut from the photographs below by `collage.py`. Every cut-out is a real photograph; nothing in a
cut-out is generated. The script draws only the paper board, the tape, the typed paper labels, the inked
dotted lines and the pencil limbs, eyes and mouths on the two machines.

Because several sources are CC BY-SA, the collage is shared under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

| Element | Title | Author | Licence | Source |
|---|---|---|---|---|
| Whitfield Diffie | Whitfield Diffie Royal Society | Duncan.Hull | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Whitfield_Diffie_Royal_Society.jpg) |
| Martin Hellman | Martin-Hellman | .:Ajvol:. (English Wikipedia) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Martin-Hellman.jpg) |
| The Earth | The Earth seen from Apollo 17 (The Blue Marble) | NASA, Apollo 17 crew | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg) |
| Quantum computer | IBM Quantum System One | OJB Quantum | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:IBM_Quantum_System_One.jpg) |
| AI data center rack | Nvidia DGX GB200 | Pokiiri | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Nvidia_DGX_GB200.jpg) |
| Laptop | PowerBook G4 12 white | grmwnr (homewiki) | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:PowerBook_G4_12_white.jpg) |
| Laptop | IBM Thinkpad R51 | André Karwath (Aka) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:IBM_Thinkpad_R51.jpg) |
| Phone | Microsoft-Sharp-Kin-Two-Phone | Evan-Amos | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Microsoft-Sharp-Kin-Two-Phone.jpg) |
| Phone | IPhone 4 - noscreen | Yutaka Tsutano (screen removed by Kyro) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [Commons](https://commons.wikimedia.org/wiki/File:IPhone_4_-_noscreen.jpg) |
| Server | Dell PowerEdge 2950 | Inspiredbymetal | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Dell_PowerEdge_2950.jpg) |
| Server | HP Proliant ML350T G4 | Guam | [CC BY 2.5](https://creativecommons.org/licenses/by/2.5/) | [Commons](https://commons.wikimedia.org/wiki/File:HP_Proliant_ML350T_G4.jpg) |
| Padlocks | Three padlocks | Mx. Granger | CC0 | [Commons](https://commons.wikimedia.org/wiki/File:Three_padlocks.jpg) |

To rebuild, from this folder: `python3 collage.py --cache <dir> --out .. --variant a` writes `../hero.jpg`
and `../thumb.jpg`; `python3 collage.py --cache <dir> --out . --variant b --name variant-b` (and `c`) writes
the alternatives. It needs Pillow and numpy; the sources download once into `<dir>`.
