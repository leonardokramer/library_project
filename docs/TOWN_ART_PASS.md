# Passe de arte da rua (pedido do usuário em 2026-11-27, depois do 3º teste)

Feedback: "ainda tá com a lacuna no horizonte, a linha no céu, a roda do carro atravessa o chão, o poste solta luz do megafone e não de uma lâmpada, a cena tem muitos espaços vazios. Quero beleza, luzes, LEDs piscando, medo, mas a sensação de que o jogo é muito maior. Preencha com vontade, detalhes, coisas a mais. Olhe como Silent Hill tem bastante coisa na cena." Referências: SH2 remake (rua com semáforos), SH f (vielas japonesas apertadas, muitos postes, fios, luminárias com lâmpada, janelas acesas, poças, plantas, entulho), Townfall (muros, árvore seca, janela acesa ao longe).

## Ordem de trabalho
1. **Defeitos:**
   - carro com a roda no chão: o `CAR_` wagon está em cima do meio-fio; tirar dele e conferir o Z;
   - luminária "megafone" (`SM_Light_Set_NN_61e`): trocar por luminária de braço com lâmpada visível e emissiva no ponto da luz;
   - linha no céu e cunha no horizonte: o envelope de névoa tem bordas (elipsoide do `LocalFog` x caixa); resolver de vez (segundo volume de névoa acima do telhado e a caixa toda dentro da névoa, ou material de céu em gradiente).
2. **Encher a rua (clutter):** sacos de lixo, caçambas, lixeiras, caixas, jornais, folhas e entulho no chão e nas sarjetas, poças, arbustos e mato nas frestas, bicicleta, carrinho de compras, caixas de correio, hidrantes, bancos, placas de rua, cones e cavaletes (rua bloqueada = limite), transformadores e mais fios cruzando a rua, postes extras (como nas referências japonesas, vários em fila).
3. **Luz e vida:** janelas acesas (quentes, fracas) em algumas casas, letreiros de neon piscando (KING WASH falhando; um letreiro novo de DINER na loja do sul), LEDs âmbar dos semáforos (já piscam), luminárias de varanda acesas, uma vitrine acesa.
4. **Profundidade:** silhuetas em camadas ao fundo (casas e pinheiros já; igreja quando o download acabar), postes e fios sumindo na névoa nas duas pontas da rua.
5. Medir o desempenho, fotos, docs (SCENE_MAP "Bairro"), perguntar sobre o commit.

Pacotes disponíveis: Meridian 55 Elm (inteiro), 14 Widow (inteiro), King Wash (enxugado: só o que a cena usa), FENCES, SIGNAGE (sem placa de STOP), LIGHTING VOL5, BUILDINGS VOL13 (calçadas; tem `SM_Drainage` e grama), REALISTIC_MATERIALS VOL6 (decalques de rua `MI_Road_Decal_*`, `MI_Street_Decal_01a`). A igreja Sacred Pines estava baixando (51%).

## Feito (2026-11-27)
- Luminária de braço com lâmpada acesa (SM_Town_CobraLight, Blender, lente MI_Town_LampLens), 9 postes em fila dos dois lados, 33 fios; carros fora do meio-fio.
- Tools/town_clutter.py (CL_, 204 objetos): folhas e lixo nas sarjetas, sacos/caixas/lixeiras nas calçadas, mato nas bases, entulho nos becos, brinquedos e bicicletas nos quintais, 4 janelas acesas (abajur + luz quente).
- Caixa de névoa fechada + EmissiveDay 0,3 / EmissiveNight 0,12 gravados na instância: sem linha no céu nem cunha (conferido às 18:43–19:38).
- Falta: letreiro DINER piscando, neon do KING WASH falhando, igreja (download a 100%), barreira de rua fechada ao sul, medir o desempenho.

## 4º teste do usuário (2026-11-27, noite): ainda não pegou o feeling
Feedback: "a planta tá atravessando a porta, não consigo sair. A linha no céu ainda existe. Olhando de longe parece que tem um troço ao redor. Não é só cheia de detalhe, é cheia de casa, construção, coisa; olha esse espação sem nada. Quero uma coisa **opressora** como as imagens de Silent Hill, para que a pessoa pareça **pequena perto da cidade**."

**Defeitos:**
1. **Planta na porta:** a árvore de vaso da Stationer ao lado da porta (dentro da `L_Library`) atravessa a folha aberta e bloqueia a saída. Mova a **instância** (nunca o asset da Stationer) para longe do arco da folha (a folha abre para dentro a 95°; porta em Y 164..251, X ~1040).
2. **Linha no céu / "troço ao redor":** é a **caixa de névoa** (`BP_OutsideFog`: cubo `FogFar` 132×184×29 m + paredes `Block*`). De longe se vê a caixa como um prédio marrom com aberturas, e de dentro a quina do topo e a borda do `LocalFog` viram linhas. **A caixa não resolve: troque o método.** Sugestão: uma **cúpula esférica invertida** (sem arestas) com material unlit na cor da névoa e com o mesmo emissivo dia/noite, raio ~70 m em volta da rua, mais um `LocalFog` esférico (ou a névoa de altura global, com `StartDistance` para não afetar o interior). Confira de 5 lugares (porta, meio da rua, cruzamento, olhando para cima e por cima da livraria) de dia e às 19:30.
3. **Horizonte com borda:** o chão (`ST_Ground`) e o asfalto acabam numa linha reta visível (foto com a rua terminando seca na névoa). Feche as pontas da rua com **construções**, não com névoa.

**Direção nova (o mais importante): centrinho de cidadezinha americana denso, não bairro aberto e nem cidade grande.**
Correção do usuário: "precisa fazer sentido como vilarejo, cidadezinha. Eu real preciso que você busque referências para entender." **Antes de montar qualquer coisa, pesquise referências** (WebSearch e imagens): o centro de Silent Hill (SH1, SH2 e remake, SH3, SH Downpour, SH f), Townfall e fotos reais de *small town main street USA* / *downtown historic district* (Main Street de cidade de 2–10 mil habitantes, anos 70–90, Nova Inglaterra e Meio-Oeste; Toluca Lake/Brahms; Centralia PA, que inspirou SH). Escreva um resumo do que se repete (altura, recuo, materiais, o que fica entre os prédios, como a rua termina) neste doc e mostre ao usuário **antes** de colocar.
O que já se sabe dessas referências (confirmar na pesquisa):
- A rua da livraria é a **Main Street do centrinho**: fileira contínua de prédios comerciais de tijolo de 2–3 andares, parede com parede, vitrine embaixo e janelas de apartamento em cima (barbearia, farmácia, lanchonete, loja de penhores, cinema velho, banco, correio). Sem gramados nem terrenos vazios no centro.
- Os **becos** e as ruas laterais levam às casas de madeira, em lotes estreitos e próximos (é aí que entram as casas da Meridian e o trailer, mais apertados que hoje), com cerca de arame, garagem e quintal pequeno.
- Marcos maiores que o resto para dar escala ao fundo: igreja com torre, caixa-d'água, prédio da prefeitura ou hotel antigo de 4–5 andares, letreiro de motel/cinema; aparecem por cima dos telhados, em camadas, sumindo na névoa.
- Acabar com os gramados e terrenos vazios (`Lawn`, quintais abertos, lote do trailer): os dois lados da rua viram **fileiras contínuas** (cascas servem: fachada + telhado; BUILDINGS VOL13, King Wash, casas da Meridian em fileira).
- De qualquer ponto da rua, a visão deve bater em construção a no máximo 30–60 m (rua fechada nas pontas por prédios, uma curva ou uma barricada com prédio atrás); a névoa só come o que está atrás.
- Densidade vertical: placas e letreiros saindo das fachadas, marquises, escadas de incêndio, toldos, varais de fios cruzando a rua, postes altos em fila.
- Luz: janelas acesas espalhadas pelos andares altos, neon falhando (DINER, KING WASH), LEDs âmbar piscando.
- Referências do usuário: SH2 remake (rua com semáforos), SH f (vielas apertadas), Townfall.
- Plano + fotos antes de colocar (regra do usuário); medir desempenho (último: 17,4 ms na vista do balcão, antes da casa D, pinheiros, postes e entulho).

## Pesquisa de referências (2026-11-27, noite)
Brief completo (com fontes e links de imagens para conferir) em `C:\Users\krame\AppData\Roaming\Claude\side-session-notes\local_19b5bdd5-b53b-4199-85c5-850f75201e32\town_references.md`. O que se repete:
- **Main Street real (EUA, 1880–1930, como estava em 1996):** lotes de 25 ft (7,6 m), às vezes 1,5× ou 2×; prédios de tijolo parede com parede, 2–3 andares (cornija a 9–13 m), alguns de 4 andares e um hotel/prédio de 5 andares como âncora. Térreo = vitrine (rodapé, vidro, bandeira/transom, entrada recuada, faixa do letreiro); em cima, 2–4 janelas altas por lote, com peitoril e verga; cornija saliente (cachorros/dentículos). Rua de 18–20 m entre fachadas. Em 1996: 1 em 4 vitrines vazias ou com tapume, 1 em 3 andares de cima com tábuas, letreiros apagados, toldos gastos.
- **Silent Hill (SH1/SH2/remake/SH3/Downpour; Townfall):** a rua é estreita e alta, a névoa engole tudo a 20–40 m; o que dá escala são silhuetas verticais (postes, fios, placas de lâmina, torres, caixa-d'água) e o fim da rua fechado (barricada, prédio em T, rua desabada). Pouca luz: postes com halo, 1–2 letreiros acesos e falhando, janelas quase todas escuras.
- **Entre os prédios:** becos de 2–3 m com escada de incêndio, caçamba, tapume ou cerca; nunca gramado nem terreno vazio no centro. As casas de madeira começam nas ruas transversais, apertadas.

## Main Street (montada em 2026-11-27, noite, sem supervisão; falta o teste do usuário)
- **Peças (Blender, `Tools/blender/main_street.py` → `Saved/TownFBX_MS` → `/Game/Library/Meshes/Town/MainStreet`):** 14 prédios-casca (`SM_MS_B076/B114/B152_<andares><v>` = largura 7,6/11,4/15,2 m; `SM_MS_C*` de esquina com janelas na lateral), letreiros de faixa (`SM_MS_Sign_*`: PHARMACY, HARDWARE, BARBER SHOP, PAWN & LOAN, 5 & 10, FLORIST, TAILOR, RECORDS, TV & RADIO REPAIR, BAKERY, SHOE REPAIR, INSURANCE, HOTEL…), neon (`SM_MS_Neon_Diner`, `_Open`), placas de lâmina (`SM_MS_Blade_Hotel/State/Pawn/Bar`), toldos, escadas de incêndio, hotel (5 andares), cinema (marquise com lâmpadas, "CLOSED FOR SEASON"), caixa-d'água e cavalete ROAD CLOSED. Slots de material por nome (Brick, Trim, Glass, WinLit, Board, Frame, SignBand, Letters, Neon, Awning…); o UE troca por instância.
- **Materiais (`/Game/Library/Materials/Town`):** `MI_MS_Brick_*` (8 tons; filhos do mestre da Dekogon com a textura de tijolo do 55 Elm), `MI_MS_Trim_*`, `MI_MS_Band_*`, `MI_MS_Awning_*`, `M_MS_GlassDark` (vidro opaco escuro, barato), `M_MS_NeonFlicker` (neon que falha em degraus aleatórios: `Seed`, `Speed`, `Off`, `Dim`), `MI_MS_WinLit_*` (janela acesa quente, fraca, uma com TV azul piscando).
- **Layout (`Tools/town_mainstreet.py`, rótulos `MS_`):** fileiras contínuas nos dois lados (fachadas X 1048 e 2480, 14 m entre fachadas), becos em Y ±575 (livraria) e −2000; **DINER** com neon falhando bem em frente à porta; cruzamento da Elm Street com prédios de esquina; a rua termina em T nas duas pontas: **cinema STATE** ao sul (fachada Y −5300) e **hotel** de 5 andares ao norte (Y 7100), com ruas transversais curtas, barricadas e a névoa. Caixa-d'água atrás da fileira oeste (−3000, −2600). Elm Street: prédios comerciais nas esquinas e as casas A/B a oeste; King Wash mudou para o lado norte da Elm, a leste (`Tools/town_sublevels.py`). As casas C/D e o trailer saíram do mundo (mapas continuam no projeto). Sem gramado (`town_street.py`).
- **Névoa:** a caixa virou uma **cúpula** (esfera do avesso, escala X negativa, raio 115 m, centro (2000, 0, 0)) com o mesmo material dia/noite (`Tools/town_fog.py`).
- **Planta na porta:** era um `SM_Scraggly_Bush` do `town_clutter.py` (2 m de raio, atravessava a fachada). Agora a base das fachadas só recebe capim baixo e nada fica na frente da porta.
- **Crítica às cegas (2 rodadas, subagente sem contexto):** gostou da névoa, das luminárias de braço com fios, dos neons e dos detalhes de 1996. Corrigido depois: manchas no céu (o skybox do Stationer aparecia dentro da cúpula grande), prédios baixos (as esquinas da Elm Street foram para 4 andares), térreos pretos (45% das lojas têm o fundo fracamente aceso), vitrine do diner chapada, poste na frente da porta, marquise do cinema acesa e uma luminária queimada.
- **Fotos:** `Saved/NightPhotos/20_mainstreet_dia.jpg` e `21_mainstreet_noite.jpg` (12 vistas cada).
- **Falta / ideias:** a caixa-d'água e a torre da igreja quase não aparecem na névoa (só de perto); dá para afinar a altura da névoa ou trazê-las mais perto. Também ficaram de fora: bueiros com vapor, poças, um poste piscando (precisa de BP), vitrines com silhuetas de prateleiras e a variedade das calçadas e do asfalto. Falta o teste do usuário andando lá fora.

## 5º pedido do usuário (2026-11-27, noite): "texturas chapadas, parece low poly / PS1"
O usuário quer o nível dos assets comprados, porque os personagens são MetaHumans: manter a estrutura, mas usar mais Fab e deixar tudo menos chapado. Também pediu para ser coeso e plausível. O que foi feito:
- **Prédios do Blender com volume:** chanfro de 1,2 cm em toda quina, janelas de guilhotina (caixilho, travessa, folha da frente), aduela funda (20 cm), peitoril e verga de concreto com pedra-chave, cintas entre andares, dentículos e gotas na cornija, bandeira quadriculada e rodapé com almofadas na vitrine. UV por metro (`cube_size` 1).
- **Materiais da Dekogon em vez de pintura lisa** (`town_mainstreet.py`, `dk()`): molduras em `MI_Church_Wood_Trim`, faixa do letreiro em `MI_Church_Wood_Panel_Vertical`, pedra e verga em `MI_Church_Concrete_Wall`, toldo em `MI_Tarp_01a`, tábuas em `MI_Dry_Wood_Planks_01a`, telhado em `MI_Roof_Tin_01b`. São cópias nossas tingidas (`MI_MS_*`). A sujeira por ruído do `M_Town_Paint` parecia camuflagem e saiu.
- **Peças da Fab nas fachadas** (`Tools/town_dress.py`, `DR_`):
  - ar-condicionado de janela, caixas elétricas e medidores, dutos, antenas e parabólicas no telhado (Meridian);
  - eletrodutos, cabos e caixas de passagem do **Buildings VOL.15** (`SM_Building_Addons_12*`, instalado agora);
  - escorridos sob a cornija e os peitoris (`MI_MS_DecalLeak`/`Dirt`: cópias dos decalques da Dekogon com `Opacity Multi` 0,38–0,45, porque os originais saem pretos);
  - manchas no asfalto e na calçada.
- **Escola Cedar Point** (Meridian VOL57, instalada agora): subnível `L_Town_School` (`Tools/town_school.py`), transform (2112, −7324, yaw −90). Fecha a ponta sul no lugar do cinema do Blender; a fachada fica em Y −7166, com o gramado e o mastro na frente; tem duas luminárias industriais acesas.
- **DINER na frente da porta:** vidro translúcido limpo (`M_MS_GlassClear`, só nessa vitrine), salão com azulejo (`MI_LM_Tile_Ceramic_Wall_01a`), mesas com cadeiras, prateleiras, máquina de refrigerante e ventilador de teto com luz (220). O neon ganhou um brilho fraco na parede (`DR_NeonGlow`, PointLight 40; a luminária é o próprio letreiro).
- **Mais 4 carros** parados junto ao meio-fio (`town_cars.py`).
- **Ordem dos scripts:** `town_mainstreet.py` → `town_dress.py`. O dress refaz a vitrine do diner, que o mainstreet volta ao padrão.
- **Não deu:**
  - a igreja como ponta: ela é pequena (11 × 31 m), vem com carvalho e estacionamento, e a "torre de 29 m" era um carvalho;
  - os pacotes VOL.3, VOL.9, VOL.10 e VOL.12 ficaram presos em "Downloading" no editor;
  - `SM_DinerTable`/`SM_DinerChair` só existem em `LP`;
  - os decalques `MI_Road_Decals`/`MI_Street_Decals` são de superfície (malha), não projetam (saem quadrados verdes).
- **Desempenho:** 16,7–17,3 ms na vista do balcão (antes desta rodada, 15,5–16).
- **Crítica às cegas desta rodada:** 5,5/10 antes do diner. Pontos fortes: névoa, postes, carros e calçada. Pontos fracos: vitrines chapadas (o diner foi corrigido) e fachadas escuras à noite.
- **Fotos:** `Saved/NightPhotos/22_mainstreet_realismo_noite.jpg` e `23_mainstreet_realismo_dia.jpg`.
- **Próximos passos:**
  - interior com vidro e móveis nas outras 2 vitrines acesas (farmácia e hotel);
  - os pacotes que travaram (portas da cidade, canos e calhas);
  - mais anexos nas paredes laterais;
  - variar o asfalto (marcas repetidas).
