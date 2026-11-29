# Inventário da rua com medidas (6ª tentativa, 2026-11-28)

Medidas tiradas por script no editor (bounds das paredes, não do terreno). Fotos em `Saved/TownPlans/`. Plano aprovado: proposta **B2** (centrinho denso), página de propostas em `Saved/TownPlans/index.html`.

## Construções prontas (Dekogon, Meridian 1988)
| Construção | Paredes (L × P × A) | Observação |
|---|---|---|
| King Wash (VOL55, `L_Town_StripMall`) | 26,7 × 14,5 × 5,3 m | 2 lojas (Lincoln Appliances + King Wash), toldo contínuo, 1 andar. Com estacionamento: 40 × 27 m. |
| Casa 55 Elm (VOL21, `L_Town_House_A/B`) | 9,8 × 15,5 × 9,5 m | madeira, 2 andares, varanda; lote original 17 × 27,6 m, frente para −Y. |
| Igreja Sacred Pines (VOL12, `L_Town_Church`) | 11 × 31 m + torre | capela de madeira; com muros/cerca 20 × 43 m, 11 m de altura. |
| Escola Cedar Point (VOL57, `L_Town_School`, fora do mapa) | 63 × 40 × 16,5 m | 19 m de gramado na frente. |
| Diner Double Triangle (`/Game/DoubleTriangle`, instalado em 2026-11-28) | 10 × 25 × 3,5 m | **Só interior**: por fora são as costas lisas das paredes, sem textura. 9 luzes, 101 malhas (balcão, cabines, cardápio luminoso). Para usar na rua, precisa de casca externa (kit `LM_` do King Wash). |

## Kit de loja do King Wash (`SM_LM_*`)
Paredes de 100/150/200/300/400/500/550 cm com 360 cm de altura; variantes `_02` são as partes baixas (106 e 170 cm, sob vitrine e de platibanda); `_03`/`_04` com 114–132 cm de profundidade são cantos. Telhado `LM_Roof_100/400` (980 cm de profundidade), colunas `LM_Column`, pilar de toldo `LM_Roof_Pole` (338 cm), porta `LM_Door`, vitrine com tapume `Grocery_Store_Plywood_Window`, letras `Letters_NN_*` (~53 cm), neon. Pivô das paredes no canto (min X = 0).

## Carros (Vehicles VOL.4 e VOL.7, instalados em 2026-11-28)
Vêm **em partes**: carroceria (`_a`/`_b`), portas, rodas e acessórios separados; a montagem segue os mapas `Demonstration`.
| Malha | Comprimento × largura × altura |
|---|---|
| `SM_Car_22` | 5,34 × 2,09 × 1,49 m |
| `SM_Car_23` | 4,13 × 1,80 × 1,24 m |
| `SM_Car_24` | 5,03 × 1,95 × 1,37 m |
| `SM_Wagon_01` (perua) | 4,89 × 2,06 × 1,60 m |
| `SM_Van_01` / `SM_Van_02` | 4,87 × 2,31 × 2,20 m / 4,23 × 1,88 × 1,71 m |
| `SM_Suv_01` | 4,86 × 2,06 × 2,09 m |
| `SM_Truck_02` / `SM_Truck_06` | 6,46 × 2,93 × 3,74 m / 5,52 × 2,07 × 1,77 m |
| `SM_Tow_Truck_01` (guincho) | 7,09 × 2,41 × 2,97 m |

## Árvores secas (Foliage VOL.26)
12 bétulas secas `SM_Dead_Tree_01a…l` (e versões `_NN`), de 1,8 a 7,6 m de altura e 2,5 a 4,2 m de copa.

## Armadilhas desta rodada
- O mapa `Demonstration` de um pacote pode ser aberto como subnível temporário (`add_level_to_world_with_transform`, longe da cidade) para medir e fotografar; tire com `remove_level_from_world` e não salve. Logo depois da instalação, os shaders ainda estão compilando e as fotos saem escuras.
- `CaptureViewport` precisa do parâmetro `annotations` completo (mesmo zerado) e devolve PNG em base64 grande demais: salve pelo arquivo de resultado (`save_capture.py` no scratchpad da sessão).
