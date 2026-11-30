# Cidade: guia para expandir (replanejamento de 2026-11-28)

Tudo o que foi decidido, aprendido e catalogado no replanejamento da cidade, para continuar a cena sem repetir erros.
Páginas originais (abrem no navegador, com imagens) em `docs/town/`:
- `1_mapa_cidade.html`: a cidade inteira (~230 × 250 m, 6 áreas, 4 saídas da livraria, vai e vem).
- `2_inventario/index.html`: os pacotes da biblioteca da Fab com galeria e veredito.
- `3_moodboard/index.html`: como cada área deve parecer e **onde cada objeto fica** (as regras).
- `4_lotes/index.html`: lotes do trecho da demo com coordenadas (a parte dos prédios ficou desatualizada: ver "Estado atual").
- `fotos/`: fotos do estado atual. `fab_biblioteca_416.txt`: lista completa da biblioteca. `mbs_dims.txt`: medidas das peças do Modular Building Set.

## Regras do usuário (valem para tudo)
1. **Planejar antes de montar**, com fotos; o usuário aprova pelo que vê.
2. **Prédios: usar os prontos, inteiros**, montados pelo artista. Montar peça por peça (`Tools/town_block.py`) e copiar fatias de prédio foram **reprovados** (emendas, janelas cortadas, quinas abertas, "fachada falsa").
3. **A livraria não muda de tamanho nem de janelas**: só se decora em cima (memória `library-facade-keep-original`).
4. **Cada objeto tem lugar e motivo**; nada espalhado por sorteio. Cano, ar-condicionado e caixa de luz só onde existem de verdade (beco, lateral, telhado), nunca na frente de vidro.
5. **Toda luz com luminária visível.** Nada de texto sem sentido; nomes de lugar trocáveis.
6. **Conferir de perto** cada encaixe (quina, cornija, toldo, junção com o vizinho) antes de mostrar.

## Estado atual da Main Street (trecho da demo, entre a Elm e a Church St)
- **Oeste (frente +X em X 1050):** Building_02_B (esquina da Elm, 4–5 andares, Y 900–3300); passagem de 1,5 m; **livraria** (Y −450…450 + pilastras até ±474; laterais em Y ±450); Building_05_A (3 andares, Y −560…−2980); **terreno baldio** (Y −2985…−4225); Building_04_B (esquina da Church St, 8 andares, Y −4230…−6650).
- **Leste (frente −X em X 2480):** King Wash (subnível `L_Town_StripMall` em (4083, 2302) yaw 90, estacionamento na frente); **diner Double Triangle** (Y −575…565, frente de vidro para a porta da livraria, salão até X ~4920); conjunto Building_07_A (Y −650…−5456).
- **Ruas:** calçadas de Y −6700 a 3300, Church St criada; barreiras de concreto e cones fecham a Main e as transversais (também limitam o jogador). Névoa e limites (`BP_OutsideFog`) cobrem o trecho.

## Noite de 2026-11-29: quadra refeita com validador (estado atual; substitui o "Estado atual" acima)
- **Plano macro para o jogo:** [TOWN_MACRO.md](TOWN_MACRO.md) (interiores possíveis por pacote, anéis de fuga, esconderijos, puzzles, limites).
- **Só prédios baixos (cidade pequena):** oeste W1 `Building_02_B` (esquina da Elm) · beco de ~4 m · livraria · W4 `Building_05_A` **encostado na pilastra sul** · terreno baldio · W6 `Building_01_A` (5 andares, esquina da Church St). Leste: King Wash (subnível) · E2 `Building_05_B` (em frente à porta, encosta no King Wash) · E3 estacionamento vazio (deixa ver a igreja) · E4 `Building_05_C` (esquina). Os de 8–10 andares (04_B, 07_A) e as caixas do diner saíram.
- **Subníveis:** igreja em (8500, −2400) (estava atravessando o prédio do leste); casas C e D na Elm a leste da Main (3900/5900, 5750); trailer na ponta sul (−600, −9400).
- **Materiais:** asfalto e terra escurecidos e com textura mais fina (`MI_Town_Road`/`MI_Town_Ground`, tint 0,34/0,38, `Texture Coord` 5/10); calçadas com cópias nossas mais escuras (`MI_Town_Sidewalk_a/_c`, tint 0,66; **os `ST_` foram trocados na cena: se rodar `town_street.py` de novo, troque também lá**); livraria em **tijolo pintado** (`MI_Town_LibBrick`, filho do `MI_MS_Brick_PaintCream`, tint 0,93/0,89/0,80) na frente (`LD_Wall_*`) e nas laterais (`Tools/town_libside.py`, rótulos `LS_`).
- **City Sample descartado:** os "Ref" são caixas de rascunho e os "Hero" saem vermelhos e são de metrópole (medidas em `Saved/TownCatalog/citysample_bounds.json`).
- **Névoa:** o visual de verdade é o do jogo (o `BP_GameClock` aplica luz e névoa em tempo de execução): **fotografe com o Simulate ligado**, não com a cena parada. De dia ela é cinza fria; a da noite (ardósia) é a aprovada pelo usuário.

### Fluxo obrigatório para mexer na cidade (aprendido nesta noite)
1. Mudar dados (lotes em `demo_place.py`, subníveis em `town_sublevels.py`).
2. `Tools/town_validate.py` → **0 interseções** e **0 objetos soltos dentro de prédios** (`FIX=True` empurra para fora pelo menor eixo). Vãos de 5–120 cm entre vizinhos são suspeitos: ou encosta, ou vira passagem.
3. `Tools/town_export_boxes.py` + `Tools/town_plan_draw.py` → planta desenhada pelas medidas reais.
4. Fotos no Simulate (`Tools/town_shot.py`) e crítica de um agente sem contexto (Sonnet) com a folha de contato.
5. `Tools/town_save.py` (salva só `/Game/Library` e **força o subnível da rua**: edições por Python às vezes não o marcam como alterado).
- ⚠️ Spawnar prédios do City Sample dispara minutos de build de Nanite/texturas no editor: não use para catálogo.
- ⚠️ Scripts que mexem em atores não funcionam com o Simulate ligado (a lista de atores volta vazia): pare antes.

## Scripts (todos idempotentes; rodar pelo vigia `Tools/ed_watch.py`)
| Script | Faz | Rótulos |
|---|---|---|
| `Tools/demo_export.py` | Com o `/Game/ModularBuildingSet/Demo_Scene` aberto, grava os 22 prédios prontos em `Saved/DemoBuildings/*.json` (sem placas com letreiro chinês) | — |
| `Tools/demo_export_map.py` | Exporta o mapa aberto inteiro (malhas, decalques, luzes); usado no diner | — |
| `Tools/demo_place.py` | Coloca prédios prontos inteiros num lote, girando e encostando pela **linha das vitrines**; tira o entulho (tem neve) e troca os vidros do kit pelo `M_Town_WindowDark` | `DB_<lote>_` |
| `Tools/town_diner.py` | Acabamento de fora do diner: tijolo alinhado ao mundo (`M_Town_WorldBrick`), marquise, vidro `M_Town_GlassClear` | (atua em `DB_E2_`) |
| `Tools/town_libfacade.py` | Restaura a fachada original da livraria (cornija, pilastras, toldo) | `FC_` |
| `Tools/town_libdecor.py` | Decoração da livraria (reboco, letreiro dourado, placa pendurada, toldo de lona, lanternas, 214, horário, calhas, desgaste, caixotes "$1 each") | `LD_` |
| `Tools/town_streetprops.py` | Terreno baldio (cerca, mato, lixo) e ruas fechadas (barreiras, cones) | `SX_` |
| `Tools/town_street.py` / `town_fog.py` / `town_sublevels.py` | Calçadas e ruas / névoa e limites / posição dos subníveis | `ST_` |
| `Tools/fab_gallery.py` | Baixa a galeria pública de listagens da Fab (`/i/listings/<id>`) e monta folhas de contato | — |
| `Tools/town_block.py` | **Reprovado** (montagem peça por peça); só registro | `BK_` |

Prédios prontos disponíveis (`Saved/DemoBuildings`, medidas na linha das vitrines): Building_01 A/B (5 andares), 02_B (4–5, com uma loja por dentro), 03 A/B/C (8), 04 A/B/C (8,5, vitrines nos 4 lados), 05 A/B/C (3), 06 A/B (10–17), 07 A/B (10, a 07_A com fileira baixa na frente). Para medir a frente: ver as peças `Store_fronts` no JSON (posição e yaw).

## Como expandir
1. Escolher o lote e o prédio pronto que cabe (largura da linha das vitrines); preferir 2–4 andares no meio e altos nas esquinas.
2. Acrescentar a entrada em `PLACES` do `Tools/demo_place.py` com o canto da linha das vitrines e o destino; rodar com `ONLY = ['<lote>']`.
3. Fotografar de perto as junções e as quinas (`Tools/town_shot.py`); conferir com raios (`SceneTools.trace_world`) onde ficam as paredes de verdade.
4. Interiores visitáveis: pacote próprio exportado com `demo_export_map.py` e colocado como o diner.
5. Objetos: seguir o moodboard (`3_moodboard`) e registrar cada um com motivo.

## Aprendizados técnicos
- Alinhar prédio pronto pela **linha das vitrines**, não pela caixa total (inclui entulho e calçada do demo).
- Vidros do kit: o opaco reflete a névoa e o translúcido fica branco dentro do `LocalFog`. Use `M_Town_WindowDark` nos prédios fechados e `M_Town_GlassClear` onde precisa ver o interior.
- Paredes da Stationer têm o mesmo material dos dois lados: para mudar só o lado de fora, ponha uma cópia fina da mesma peça 3,5 cm à frente (`town_libdecor.wall`).
- Planos com texto: `MathLibrary.make_rot_from_xz(eixo_do_texto, normal)`; no Plane do motor o X é a largura do texto.
- `DecalComponent.decal_size` só muda por `set_editor_property`. Decalques da Dekogon: cópia com `Opacity Multi` reduzido.
- Peças com nome genérico: enfileirar num ponto vazio e fotografar antes de escolher (de frente para a luz).
- O demo do diner tem paredes de uma face só; o "lado de fora" são cubos de bloqueio: trocar o material deles, não as paredes.
- ⚠️ `reload_packages` no mapa aberto derruba o editor. ⚠️ Não rodar scripts de cena com o PIE ligado (o usuário pode estar jogando: conferir `get_game_world`).
- Pacotes enxugados no passado (ex.: Lighting VOL.5 com 3 malhas) se recuperam reinstalando pela Fab (`InstallFabListing`).

## Pendências
- Objetos da tabela que faltam: caixa de correio, jornaleiras junto do diner, carros estacionados (vêm em partes: rodas no asfalto, a 20–30 cm da guia).
- Letreiro do diner na marquise; mezanino da livraria mais aceso à noite (com luminária visível).
- **Névoa fria** (aprovada no moodboard, ainda bege), beco e fundos, desempenho (limite ~17,5 ms na vista do balcão).
- Fora do recorte: Elm residencial (casas prontas inteiras), igreja/cemitério, sul e lago (mapa em `1_mapa_cidade.html`).

## Catálogo dos pacotes da biblioteca (veredito da etapa 2)
| Pacote | Veredito | Onde entra | Notas |
|---|---|---|---|
| Modular Building Set (PurePolygons) | usar | Main Street: prédios de tijolo e fachada da livraria | O tipo certo: prédio comercial de tijolo com vitrine, escada de incêndio, cornija, toldo e ar-condicionado. Peças em grade de 1,5 m, andar de 3,5 m. É de 2015, mas na nossa névoa segura bem (fotos abaixo). Instalado. |
| City Sample Buildings (Epic) | usar em parte | Main Street: hotel, banco e esquinas mais altas | A melhor qualidade da biblioteca, mas é centro de cidade grande (pedra, arranha-céu). Serve para 1 ou 2 prédios mais imponentes (hotel, banco) e para cornijas e portais. Está baixando; as fotos no editor entram na próxima versão desta página. |
| Brooke Industrial Town (Meshingun) | usar | Ferrovia: depósito, galpões; beco: paredes de serviço; postes e fios | Tijolo industrial com chaminés, tanques e um gerador de fiação de postes. Bom para o depósito da ferrovia e os fundos do beco. Tirar as placas com nome (BROOKE, VERTEX CHEMICALS). Instalado. |
| Railway Street Environment | fica de fora | — | Arquitetura e placas chinesas: não combina com uma cidade americana. Talvez só trilhos e pallets. |
| Modular Amsterdam City Street (Barrel & Bark) | fica de fora | — | Muito bonito e do mesmo autor da livraria, mas são casas holandesas com frontão. Não passa por cidade americana. |

**Prédios e interiores**

| Pacote | Veredito | Onde entra | Notas |
|---|---|---|---|
| Jobsite VOL.6: Movies & Rental (Dekogon) | usar | Locadora e o cinema antigo | Bilheteria de madeira, projetor, pipoca, fitas VHS e letras de marquise "NOW SHOWING". É o cinema de cidade pequena e a locadora de 1996. |
| Bicycle Repair Shop (Barrel & Bark) | usar | Bicicletaria (Church St) | Oficina rústica com bancada, ferramentas e neon. Vem como projeto completo: migro as peças de um projeto separado, como fizemos com o Lyra. |
| Meridian 1988: Moose's Dockhouse | usar | Doca do lago | Galpão de madeira sobre a água, barcos e escadas. Mesmo estilo da Meridian que já usamos. |
| DOCKS VOL.1 e Seaside Docks VOL.1 | usar | Lago: píer e casa do pescador | Píer modular, casa do pescador e caixotes, redes e escadas. |
| Modular Sewers & Tunnels (Hivemind) | usar | Galeria pluvial (saída 4) | Túneis de tijolo em arco, caixas elétricas e sacos de lixo realistas. |
| Cemetery VOL.1 e VOL.3 (Dekogon) | usar | Cemitério da igreja | Lápides, portão de pedra e mausoléus. |
| Anemoia Manor (Dekogon) | usar em parte | Interior do hotel antigo (ideia) | Interiores vitorianos lindos: escadaria, papel de parede, abajures. Em vez de mansão, podem ser o saguão e os quartos do hotel da Elm. |
| Abandoned Gas Station | usar em parte | Posto junto à ferrovia | Bombas, cobertura e loja. Está tomado de mato; dá para limpar. A placa "STONE" precisa trocar. |
| Pharmacy / Drugstore (Mineart) | usar em parte | Farmácia: só prateleiras e balcão | O salão é moderno (azul, luminárias hexagonais). As prateleiras e produtos servem. |
| American Suburban House (Barrel & Bark) | usar em parte | Elm St: só a casca de fora | A casa é americana, mas o interior é de hoje (TV de tela plana). Projeto completo: migrar só o exterior, se valer. |
| Movie Theater Scene with Foyer (Barrel & Bark) | fica de fora | — | Multiplex moderno. O cinema da cidade usa o Jobsite VOL.6. |
| Hotel Lobby Environment (Tennur) | fica de fora | — | Saguão de luxo moderno. O hotel fica só com fachada, ou com o interior da Anemoia. |
| Pizza Restaurant (Barrel & Bark) | fica de fora | — | Pizzaria de estilo loft moderno. |
| Tire Repair Shop (Barrel & Bark) | fica de fora | — | Oficina e carros modernos. |

**Detalhes, placas e materiais**

| Pacote | Veredito | Onde entra | Notas |
|---|---|---|---|
| Buildings VOL.12: Town Doors | usar | Todas as portas de rua e de serviço | Portas de madeira, de metal e duplas, com vidro aramado e persiana. Exatamente as de uma cidade pequena. |
| Decals VOL.1: Town Signs | usar | Vitrines e paredes das lojas | "USED BOOKS", "HARDWARE", "LUNCH SPECIALS", horários e telefones pintados no vidro. Algumas citam "Meridian": troco. |
| Signage VOL.3: Small Town | usar | Placas de loja, banco, prefeitura, boas-vindas | Placas de madeira e luminosas: "Bookstore", "National Bank", "Town Hall", "Welcome to our town". As que citam nomes de lugar viram as nossas. |
| Signage VOL.5: Letters | usar | Letreiro da livraria, marquise, nome da cidade | Letras soltas de metal enferrujado. Com elas, qualquer nome é montável, inclusive o da cidade quando você escolher. |
| Post Apocalyptic Signs VOL.1 | usar em parte | Letreiros apagados e caídos | Letreiros velhos e quebrados. Usar poucos, os que fazem sentido (sem "NORTHLAKE MALL"). |
| Buildings VOL.2: Electric & Air | usar | Telhados e paredes de serviço | Condensadoras, medidores e caixas de luz. Só em telhado, beco e parede lateral. |
| Buildings VOL.3: Attachments | usar | Fachadas: números, grades, saídas de ar | Números de casa, grades de ventilação, placas EXIT, extintores. |
| Buildings VOL.9: Pipes & Gutters | usar | Calhas e tubos de descida | Calhas e descidas modulares, do telhado ao chão, só nos cantos. |
| Buildings VOL.10: Air Pipes & Vents | usar em parte | Beco e telhados | Dutos de ar grandes; usar com moderação, só no beco. |
| Decals VOL.4: Decay | usar | Paredes: reboco caído, rachaduras | Manchas de reboco caído e tijolo aparecendo. |
| Decals VOL.5: Grunge | usar | Paredes e chão: escorridos, sujeira | Escorridos sob janelas e calhas, sujeira no pé das paredes. |
| Horror and Decay VOL.2: Urban Debris | usar | Chão de beco e terreno baldio | Materiais de entulho, cacos e tijolo quebrado. |
| Horror and Decay VOL.5: Urban Surfaces | usar | Asfalto e calçada gastos | Asfalto rachado, faixas apagadas, chão molhado. |
| Realistic Materials VOL.2 e VOL.3 | usar | Casas: tábuas e revestimento | Madeira gasta para casas, varandas e cercas. |
| Realistic Materials VOL.9: Town Surfaces | usar | Pisos de loja e azulejo | Azulejos e pisos de comércio. |
| Fences and Gates VOL.3 | usar | Quintais e portões que abrem | Cercas e portões de madeira: os portões entre quintais do vai e vem. |
| Suburbs VOL.22: Shed & Garden | usar | Quintais e garagens do beco | Prateleiras de galpão, ferramentas, carrinho de mão. |
| Suburbs VOL.27: Outdoor & Yard | usar | Quintais e praça | Bancos, mesas de jardim, cobertura, enfeites. |
| Lighting VOL.3: Industrial | usar | Luminárias de beco e de fachada | Arandelas, luminárias de galpão e de porta de serviço: luz sempre com luminária visível. |
| Stores VOL.1: Shop Displays | usar | Interiores vistos pela vitrine | Prateleiras e balcões de loja e mercado. |
| Foliage VOL.23: Ivy | usar | Fachadas e muros abandonados | Hera subindo parede: dá o "abandonado" sem sujar demais. |
| Foliage VOL.19: Scraggly Bushes | usar | Frestas, terrenos e quintais | Mato ralo e arbustos secos. |
| Foliage VOL.28: Ash Trees | usar em parte | Quintais (poucas) | Árvores verdes, de julho. Misturar com as bétulas secas que já estão no projeto. |
| Train pack | usar em parte | Ferrovia | Vagões-tanque e trilhos. A locomotiva é moderna; usar só vagões parados. |
- **Folhas de acabamento (trim sheets) não se trocam entre si (2026-11-30):** no Modular Building Set, `tile_trim_*`, `concrete_trim` e `metal_trim_*` são texturas com várias faixas, e cada malha usa a faixa certa pelo UV. Trocar `tile_trim` por `concrete_trim` misturou grega, moldura e listras na base das vitrines. Para variar, use as **variantes de cor da mesma folha** (`tile_trim_color_black/green/...`).
