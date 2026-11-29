# Plano da cidade (aprovado em 2026-11-27)

## A ideia do jogo completo (do usuário)
- O jogador resolve puzzles da livraria para conseguir sair dela. Lá fora há uma cidadezinha para explorar (escala pequena; o foco do jogo continua sendo os ambientes internos).
- Na cidade ele resolve puzzles fixos, escapa ou luta com os monstros e descobre a história.
- **Não linear:** ele escolhe em que casa entrar e por qual caminho ir.
- **Morreu → volta preso na livraria.** Cada forma de sair da livraria funciona **uma vez só**, e as formas são limitadas. Gastou todas → pior final.
- O que ele abriu e liberou na cidade **continua aberto** nas próximas saídas (progresso no mundo, poucos upgrades). Tipo um roguelike de terror.

## Como a geografia serve a isso
1. **Cada saída da livraria leva a uma parte diferente da cidade** (é o que dá a não linearidade):
   - porta da frente → Main Street;
   - porta dos fundos → viela atrás dos prédios (os becos ao lado da livraria);
   - janela do mezanino → escada de incêndio e telhados, descendo perto da Elm Street;
   - porão / bueiro → esgoto que sai perto do lago, ao sul.
2. **4 áreas pequenas em volta da livraria, ligadas em anel** (sempre mais de um caminho entre duas áreas):
   - **Main Street** (centro): livraria, King Wash, lojas fechadas. Rua norte–sul (Y).
   - **Elm Street** (residencial, norte): a rua transversal do cruzamento (Y 3300–4100), casas com quintais e cercas. Portões entre quintais que o jogador destrava e que ficam abertos.
   - **Igreja Sacred Pines** (leste, atrás do King Wash): a torre aparece de qualquer lugar e serve de bússola na névoa; cemitério depois.
   - **Sul:** a Main Street desce até um lago na névoa (Moose's Dock House); a escola Cedar Point fica como área futura.
3. **Limites com motivo:** água, mata fechada, rua bloqueada (cavalete, árvore caída), névoa densa. Nunca parede invisível sem justificativa.
4. **Desempenho:** cada área é um subnível próprio, carregado por distância; a livraria é o nível base. Por dentro, só o que tiver puzzle.

## Recorte da demo (o que se vê saindo pela porta da frente)
Só o lado de fora, já no lugar definitivo: cruzamento com semáforos, casas da Elm Street depois dele, torre da igreja por cima do King Wash, a Main Street descendo para o sul na névoa, a boca da viela dos fundos, cercas, árvores secas e placa de STOP. Nenhum interior.

Pacotes da Fab usados (todos da biblioteca do usuário): Meridian 1988 (King Wash, 55 Elm Street, 14 Widow Street, Sacred Pines Church; depois Moose's Dock House e Cedar Point School), Fences VOL.4, Foliage VOL.26 (bétulas secas), Signage VOL.4, Lighting VOL.5, Buildings VOL.13, Realistic Materials VOL.6.

## Estado do recorte (2026-11-27, tarde)
Feito: cruzamento da Elm Street com semáforos, 3 casas (2 na Elm Street, 1 na Main Street), trailer ao sul, cercas, névoa cinza do SH2, asfalto molhado. Falta: torre da igreja (o download da Sacred Pines foi cancelado pelo editor 2×), bétulas secas (idem), boca da viela dos fundos aberta para uma rua de trás, carregamento por distância das áreas. Medidas no SCENE_MAP ("Bairro").


## Replanejamento do zero (2026-11-28, etapas 1–4 aprovadas; etapa 5 = montar)
Depois da 5ª tentativa reprovada, a cidade foi replanejada inteira antes de tocar na cena. Páginas (privadas do usuário) e cópia local em `Saved/TownPlans/redo_2026-11-28/`:
1. **Mapa da cidade** (https://claude.ai/artifact/RuMDqkp9TvDvNwLTXEbYk2): ~230 × 250 m, 6 áreas (Main Street, beco Lantern + Widow St, Elm St + norte com hotel/cinema/posto/ferrovia, igreja e cemitério, sul com escola/bicicletaria/trailers + lago/doca, galeria pluvial). Hospital e mansão saíram (a escola é o prédio grande do fim). 4 saídas da livraria: frente → Main St, fundos → beco, janela sul do mezanino → escada de incêndio do Hawthorne, porão → galeria pluvial. Nome da cidade provisório (Cedar Point); todos os nomes de placa ficam trocáveis.
2. **Inventário** (https://claude.ai/artifact/LpKUz8BU86YfXAWSRmAd8e): a fachada de tijolo da Main Street sai do **Modular Building Set** (instalado; grade 150 cm, andar 350, térreo 394; medidas em `mbs_dims.txt`). **Brooke Industrial Town** (instalado, `IndustrialPark_Meshingun`) para ferrovia e beco. City Sample Buildings para 1–2 prédios imponentes (download em andamento). Interiores modernos ficam de fora (multiplex, hotel de luxo, pizzaria, borracharia).
3. **Moodboard** (https://claude.ai/artifact/YEJWdZTR4u3VMYEzvrzhMF): regras de "onde cada coisa fica" por área; **névoa fria** (cinza-lilás de dia, ardósia à noite) no lugar da bege.
4. **Lotes** (https://claude.ai/artifact/3qkF79651RBNxB2gNJ879A): trecho da demo entre a Elm e a Church St, 11 lotes (W1 correio, W2 loja vazia, livraria, W4 Hawthorne 4 andares, W5 barbearia, W6 delegacia; E1 King Wash recuado, E2 diner em frente à porta, E3 locadora, E4 gazeta, E5 farmácia), 25 objetos com coordenada e motivo, e a ficha da fachada da livraria (andar de cima em tijolo com 3 peças `upper_brick_wndw_a_l_2x2`, térreo da Stationer mantido).

### Etapa 5: montagem (2026-11-28)
- **Prédios montados peça por peça (`Tools/town_block.py`, rótulos `BK_`) foram REPROVADOS pelo usuário:** emendas, janelas cortadas, cornija sem quina, toldo fora da vitrine. O kit tem grade de 150 cm e peças próprias de quina; dividir a largura do lote pelas peças e esticar a sobra não funciona. O script ficou só como registro; não use.
- **Método aprovado: prédios prontos do demo, inteiros.** `Tools/demo_export.py` (com o `/Game/ModularBuildingSet/Demo_Scene` aberto) grava os 22 prédios do demo em `Saved/DemoBuildings/*.json` (sem as placas com letreiro chinês). `Tools/demo_place.py` coloca cada um num lote da `L_Library_Street` (rótulos `DB_<lote>_`), girando e encostando pela **linha das vitrines** (não pela caixa total, que inclui entulho e calçada do demo). Tira o entulho (tem neve) e troca os vidros (`Glass_Opaque`, `Glass`) pelo nosso `M_Town_WindowDark` (os do pacote ficam brancos na névoa).
- **Main Street hoje:** oeste: Building_02_B (esquina da Elm, 4–5 andares, passagem de 2,6 m até a livraria), livraria, Building_05_A (3 andares), terreno baldio de 12 m (a fazer: cerca e mato), Building_04_B (esquina da Church St, 8 andares). Leste: King Wash (subnível `L_Town_StripMall` em (4083, 2302) yaw 90, frente para a Main, estacionamento na frente), lote do diner vazio (Y −600…600), conjunto Building_07_A (fileira baixa + bloco alto) de Y −650 a −5456.
- **Fachada da livraria: voltou à ORIGINAL** (cornija, pilastras e toldo verde do Blender, letreiro LANTERN & LETTERS; `Tools/town_libfacade.py`). Duas trocas foram reprovadas: tijolo do kit montado à mão (`LF_`) e um trecho de 2 vãos do Building_05 (`DB_LIB_`, "ficou horrível"). **Regra do usuário:** a livraria fica do tamanho e com as janelas que tem; só se decora em cima disso, com plano aprovado antes. A caixa de devolução azul saiu (o usuário achou feia).
- **Main Street depois disso:** Building_02_B foi 1 m para o norte (passagem de 1,5 m até a livraria).
- **Rua:** calçadas de Y −6700 a 3300 e a Church St (`town_street.py`); névoa e limites do jogador cobrem o trecho (`town_fog.py`: cúpula em (1500, −1700) com 75 m; blocos em Y 4160 e −7560).
- **Falta:** interior do diner (Double Triangle) num prédio pronto, terreno baldio, objetos da tabela, beco e fundos, névoa fria, noite e desempenho.

### Decoração da livraria (2026-11-28, `Tools/town_libdecor.py`, rótulos `LD_`)
Sem mudar o prédio (tamanho e janelas originais). Feito: parede com cópia fina das paredes da Stationer 3,5 cm à frente em reboco creme acinzentado (`MI_Town_LibPlaster`; o interior não muda); letreiro dourado nas vitrines ("USED & RARE BOOKS", "EST. 1952"; `M_Town_GoldLeaf`); placa pendurada de lado no pilar norte (tábua + braço de ferro, textura `T_Lib_BladeSign`); toldo com a lona do Modular Building Set (`MI_Town_AwningCanvas`); lanternas de carruagem do Lighting VOL.5 no lugar das arandelas da porta (só troca a malha de `PR_DoorLantern_01/03`); placa "214" e cartão de horário no vidro ao lado da porta; calhas de descida nas paredes laterais, logo atrás das quinas (a frente só vai até as pilastras, Y ±474; as laterais ficam em Y ±450; Buildings VOL.9); escorridos, sujeira e remendo (Decals VOL.4/5, cópias com `Opacity Multi` reduzido); dois caixotes de livros com "$1 each" no banco da frente. Texturas geradas em `Saved/TownTex` (nomes trocáveis). Floreiras: sem peça (o VOL.16 só tem canteiros de chão). A caixa de devolução azul saiu.
- Armadilhas: `DecalComponent.decal_size` só muda por `set_editor_property`; planos com texto: use `MathLibrary.make_rot_from_xz(eixo_do_texto, normal)`; o Plane do motor tem X = largura do texto.

### Terreno baldio e ruas fechadas (2026-11-28, `Tools/town_streetprops.py`, rótulos `SX_`)
- Terreno baldio (Y −4225…−2985): cerca de painéis de arame (FENCES VOL.4 `SM_Fence_Metal_NN_14`) na linha da calçada, mato seco e lixo do Brooke, cerca de madeira velha no fundo.
- Ruas fechadas: barreiras de concreto (`SM_Jersey_01a`, Brooke) e cones na Main Street ao norte da Elm e ao sul da Church St, e na Elm e na Church St dos dois lados do cruzamento. Elas também impedem o jogador de sair do trecho pelas transversais (antes só havia os blocos invisíveis da Main).
- Falta: diner, objetos da tabela (caixa de correio, jornaleiras, carros), beco, névoa fria, desempenho.
