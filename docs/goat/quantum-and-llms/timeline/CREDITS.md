# Timeline collages: image credits

`01.jpg` to `13.jpg` are small collages, one per event in the page's AI-models timeline, cut from the photographs
below by `collage.py` (which uses the hero's cut-paper code in `../hero/collage.py`). Every cut-out is a real
photograph; nothing in a cut-out is generated. The script draws only the board, the typed labels, the rubber
stamps, the redaction bars and the pencil marks.

Because several sources are CC BY-SA, the collages are shared under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

| Collage | Title | Author | Licence | Source |
|---|---|---|---|---|
| 1 | Samsung-1GB-DDR2-Laptop-RAM | Evan-Amos | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Samsung-1GB-DDR2-Laptop-RAM.jpg) |
| 2 | Red-tailed hawk | U.S. Fish and Wildlife Service, Midwest Region | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Red-tailed_hawk_(51062809222).jpg) |
| 2, 6 | Three padlocks | Mx. Granger | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Three_padlocks.jpg) |
| 3 | Nvidia DGX B200 8-way GPU board (HGX) | Pokiiri | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Nvidia_DGX-B200-HGX.jpg) |
| 3 | Sieve pasta | GRAN | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Sieve_pasta.jpg) |
| 4 | Beige Power Macintosh G3 Minitower | Unknown (Wikimedia Commons) | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Beige_Power_Macintosh_G3_Minitower.jpg) |
| 4 | Cauliflower seed packet and seeds | Forest and Kim Starr | [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/) | [Commons](https://commons.wikimedia.org/wiki/File:Starr-080815-9799-Brassica_oleracea_var_botrytis-Cauliflower_seed_packet_and_seeds-Makawao-Maui_(24557708839).jpg) |
| 5 | Stack of Copy Paper | Jonathan Joseph Bondhus | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Stack_of_Copy_Paper.jpg) |
| 5 | Stoppuhr hanhart | Stefan (de.wikipedia) | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Stoppuhr_hanhart.jpg) |
| 6 | Padlock Valimokatu Oulu | Estormiz | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Padlock_Valimokatu_Oulu_20250307_01.jpg) |
| 7 | Sycamore Quantum Chip | Coldupnorth | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Sycamore_Quantum_Chip.jpg) |
| 7 | Small pair of blue scissors | ZooFari | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Small_pair_of_blue_scissors.jpg) |
| 8 | Bernhard Riemann 2 | Unknown (19th century) | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Bernhard_Riemann_2.jpg) |
| 8 | PowerBook G4 12 white | grmwnr | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:PowerBook_G4_12_white.jpg) |
| 9 | Hourglass with sand | John Morgan | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Hourglass_with_sand.jpg) |
| 9 | UGC 1810 and UGC 1813 in Arp 273 | NASA, ESA and the Hubble Heritage Team | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:UGC_1810_and_UGC_1813_in_Arp_273_(captured_by_the_Hubble_Space_Telescope).jpg) |
| 10 | Capitol Building Full View | Noclip | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Capitol_Building_Full_View.jpg) |
| 11 | Ruhr-Universität Bochum (IA und weitere I-Gebäude) | Tionran | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Commons](https://commons.wikimedia.org/wiki/File:Ruhr-Universit%C3%A4t_Bochum_(IA_und_weitere_I-Geb%C3%A4ude).jpg) |
| 12 | Baltimore and Ohio Railroad stock certificate | Baltimore and Ohio Railroad | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Baltimore_and_Ohio_Railroad_stock_certificate.jpg) |
| 13 | Russia 1887-10-21 cover | Russian Post | Public domain | [Commons](https://commons.wikimedia.org/wiki/File:Russia_1887-10-21_cover.jpg) |

To rebuild, from this folder: `python3 collage.py --cache <dir>` writes `01.jpg` to `13.jpg` here (600x450).
It needs Pillow and numpy; the sources download once into `<dir>`.
