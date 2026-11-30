# Plano das lojas da Main Street (etapas 1–3 do "Plano para passar de 6,5")

Versão 3, 2026-11-30. **Status: v2 aprovada pelo crítico; montagem em andamento (ver "Execução").**

## O problema
Três críticas sem contexto pararam em 6,5/10 pelo mesmo motivo: a rua parece um **cenário vazio**.
- As vitrines têm fundo preto: os prédios do Modular Building Set são ocos.
- Não há nenhum letreiro.
- A luz tem uma cor só, âmbar.

## A ideia
Uma Main Street de cidade pequena americana em julho de 1996, às 21h, em declínio.
- **Uma** loja aberta tarde: o diner.
- As outras lojas estão fechadas, com luz de vigia. Algumas ficaram vazias, porque o centro está morrendo.
- O hotel está aceso: hotel não fecha.

Isso é plausível e também serve ao terror: a única janela viva fica do outro lado da rua, bem em frente à livraria.

## Onde (do que se vê da porta da livraria para fora)

| Vitrine (prédio, Y) | Loja | Estado às 21h | Interior (pacote) | Luz (sempre com luminária visível) | Letreiro |
|---|---|---|---|---|---|
| E2, em frente à porta (vitrines Y −195 e porta Y −795) | **Rosie's Diner** | **aberto**, uma pessoa nenhuma (balcão vazio, café na chapa) | Double Triangle Diner (balcão, banquetas, mesas com sofá, vitrine de torta, jukebox) | pendentes quentes sobre o balcão + luz fria da cozinha ao fundo | letreiro de chapa pintada sobre a fachada + neon vermelho **"OPEN"** na vitrine (Signage VOL.3/4) |
| E2, Y −1395 (vidro quebrado) e Y −1995 | **loja vazia** | fechada há anos | sala vazia: caixas de papelão (Scans VOL.5), um balcão velho, jornal no chão, vidro caiado pela metade | nenhuma luz dentro (só o poste de fora) | placa **"FOR LEASE"** colada no vidro (Signage/Decals VOL.1) |
| W4, vizinho ao sul da livraria (vitrines Y −826 e −1426, porta Y −2026) | **Whitfield Drug** (farmácia) | fechada, luz de vigia | Pharmacy / Drugstore (prateleiras, balcão do farmacêutico) + Grocery VOL.3 (produtos sem marca) | **uma** fluorescente fria acesa ao fundo, a outra apagada | letreiro de chapa "WHITFIELD DRUG" (Signage VOL.5 Letters), a vitrine quebrada vira inteira |
| E4, esquina da Church St | **Hollis Hardware** (ferragens) | fechada | Stores VOL.1 + racks e prateleiras do King Wash (instalado) | luz de vigia fria fraca | letreiro de chapa velho, com uma letra caída |
| N1, hotel na esquina da Elm | **lobby do hotel** | aceso (24 h) | Hotel Lobby (recepção, poltronas, abajur) | abajur quente na recepção, arandela na entrada | o neon "HOTEL" que já existe (piscando de leve) |
| W1 / W6 (longe, na névoa) | **oficina de bicicletas** e **estúdio de foto 1 hora** | fechadas, escuras | Bicycle Repair Shop, Photo Studio (só o primeiro metro, visto pelo vidro) | nenhuma | letreiro pequeno pintado |

## Como montar cada loja
- **Vitrine:** a vitrine vira a variante de `Store_fronts_interiors` do mesmo modelo (vidro sem fundo, mesmos materiais). A malha original fica guardada numa tag.
- **Sala** de 5 m de fundo × largura das vitrines × 3,3 m de altura.
  - Paredes e piso nas cores da loja.
  - Teto de forro (`SM_Drop_Ceiling` do King Wash).
- **Móveis:** do pacote da loja, encostados nas paredes. No diner, o balcão fica de frente para a rua.
- **Luz:** ponto ou retângulo pequeno, **sem sombra** e sem translúcido.
  - Diner: 2 a 3 luzes.
  - Lojas fechadas: 1 luz.
  - Loja vazia: 0.
- **Script:** `Tools/town_shops.py`, idempotente, rótulos `SH_`, `REVERT` desfaz tudo. Depois rodar o validador.

## Pacotes a instalar pela Fab
Um por vez: vários de uma vez fazem o editor cancelar os outros.
1. Double Triangle Diner
2. Pharmacy / Drugstore
3. Stores VOL.1
4. Grocery VOL.3
5. Signage VOL.3 e VOL.4 Small Town
6. Signage VOL.5 Letters
7. Hotel Lobby

Bicycle Repair, Photo Studio e Scans VOL.5 ficam para a fase 2.

Depois de montar, apagar o que não for usado com `Tools/pack_deps.py` + `Tools/pack_trim.ps1`. O disco e a VRAM estão no limite (7,6 de 8 GB).

## Riscos
- **Desempenho:** a cidade já custa ~15 ms. Teto para as lojas: +1,5 ms na vista do balcão, medido com o `BP_PerfDriver` depois do diner.
- **Texto:** só nomes de comércio plausíveis, inventados (sem marca real), e "OPEN" / "FOR LEASE". O letreiro de marca de produto da Grocery VOL.3 fica de fora.
- **Terror:** com o diner aceso a rua fica menos morta. Se isso tirar o clima, o diner pode estar **fechando** (cadeiras viradas sobre as mesas, só a luz do balcão).

## Ordem
1. Diner, em frente à porta.
2. Farmácia, vizinha.
3. Loja vazia.
4. Hotel.
5. Ferragens.

Em cada passo: foto à noite (21:00, Simulate), validador e crítico. As de longe (W1/W6) ficam por último e só se ainda faltar.

## Mudanças da versão 2 (pedidas pelo crítico na v1)
- **Lavanderia no lado leste:** o King Wash (do outro lado da rua, à direita de quem sai da porta) já é uma lavanderia completa, com interior (pacote instalado). As fluorescentes dele acendem em **azul-branco pálido**, com uma lâmpada piscando. Da porta, ficam só **duas** lojas acesas no quadro: o diner e a lavanderia.
- **Fora do plano:** a oficina de bicicletas e o estúdio de foto.
- **Diner:** pendentes de sódio quentes sobre o balcão e uma fluorescente branco-esverdeada na cozinha, que **pisca** (emissivo do tubo + luz). O neon "OPEN" é vermelho, de tubo em letra cursiva antiga (não LED), e vaza um pouco de vermelho na calçada (luz pequena e fraca junto do neon). Fica aberto e vazio: a "luz segura" que atrai.
- **Farmácia:** fluorescente branco-esverdeada fria e um "Rx" desbotado na vitrine.
- **Cores dos letreiros:**
  - diner: creme com letras vermelhas;
  - farmácia: verde-escuro com letras brancas;
  - ferragens: amarelo-mostarda desbotado com letras pretas e uma letra caída;
  - o "HOTEL" é o neon que já existe, laranja, piscando de leve.
- **Brilho na calçada:** o de cada loja é pequeno e macio (luz fraca de raio curto). Cada vitrine acesa ganha uma placa emissiva fraca **atrás do vidro**, para não criar ponto estourado.
- **Andares de cima:** já há 28 janelas com cortina/persiana e luz fraca, em 3 tons (rodada 3). Entram mais 6 com a persiana baixada **escura**, nas fachadas mais vistas.
- **Rua:**
  - 2 jornaleiros (`Newspaper_Stand`, junto do diner e da farmácia);
  - a caçamba do beco já existe;
  - sacos de lixo na sarjeta em frente à loja vazia;
  - papel na calçada.
  - Sem barbearia (não há poste de barbeiro nos pacotes).
- **Brilho do asfalto:** corrigido depois das fotos que o crítico viu (normal do asfalto mais suave e reflexo da lente mais macio).

## Execução (2026-11-30)
- **Mudança pedida pelo usuário:** **nenhuma loja com luz acesa dentro.** Loja acesa às 21h chama atenção demais; o que se vê dentro é só o que a luz da rua alcança pelo vidro. Saíram do plano: o diner aberto, o neon "OPEN", a lavanderia acesa e a fluorescente piscando.
- **Diner (Double Triangle, fechado), nas vitrines Y −1395 e −795:**
  - a primeira versão, montada "por caixa", foi reprovada pelo usuário por falta de verossimilhança: garrafa voando, armário pela metade, banco virado para a parede, buraco no teto, parede chapada, nenhum equipamento;
  - agora é uma **cópia dos 15 m da frente do diner do mapa de demonstração do pacote**, montado pelo artista (691 malhas, 16 decalques e 45 luminárias sem as luzes), girada 90°;
  - a porta do demo cai exatamente na porta da vitrine;
  - as luminárias, o cardápio iluminado e o letreiro usam cópias com o emissivo zerado (`/Game/Library/Materials/Town/DinerOff`);
  - a persiana da porta continua baixada;
  - script: `Tools/town_shops.py` (carrega o demo como subnível temporário, copia e tira).
- **Loja vazia "FOR LEASE":** na vitrine em frente à porta da livraria (Y −195), com caixas, balcão velho e entulho.
- **Lavanderia do King Wash:** só as 3 luminárias de tubo, apagadas.
- **Luminária queimada:** foi do poste em frente ao diner (leste, Y −1650) para o de Y −3000. Sem isso a vitrine do diner ficava preta.
- **Desempenho:** sem impacto medido. Vista do balcão: 24–29 ms com as lojas e 23–29 ms sem elas, com o editor recém-aberto.
- **Falta:**
  - letreiros (Signage VOL.3 instalado);
  - farmácia (instalar Pharmacy);
  - hotel (instalar Hotel Lobby);
  - ferragens.

## Rodadas 4 e 5 (2026-11-30, críticas com o enquadramento de terror; a rodada 5 foi **APROVADA**)
- **Pedidos do usuário:**
  - postes a 55% (`town_critic_fixes.py`) e um deles "morrendo", a 35%;
  - asfalto mais fosco (`MI_Town_Road` `Roughness Multi` 2,3);
  - cortinas de contraste baixo (`town_wincurtain.py`: dobras de 38 cm, 0,86–1) e só 15% das janelas acesas, mais fracas;
  - as persianas cinzas saíram;
  - o teto da loja vazia foi até o topo da vitrine (Z 394), sem vão;
  - menos carros: os 4 extras e a van da Main saíram. No lugar: jornais na porta do diner, uma bicicleta velha no poste, uma lixeira de reciclagem, lixo de calçada, uma lixeira tombada e manchas (decalques do DECALS VOL.5).
- **Neon e letreiros:**
  - o "RESTAURANT" do Signage VOL.3 na fachada do diner, a 35% e com uma peça apagada, com um brilho vermelho fraco;
  - os neons do King Wash a 45% e o "OPEN" apagado (`Tools/town_neon_dim.py`, por instância no `L_Town_StripMall`).
- **Luz da rua dentro das lojas:** uma `RectLight` fraca e fria logo atrás do vidro, inclinada 35° para baixo, como a luz do poste entrando: 80 no diner e 60 na loja vazia. Sem ela as lojas ficavam pretas chapadas (nota 1–3 da crítica).
- **Nota da rodada 5:** 6 a 9 por vista. O crítico disse: "o clima se sustenta; uma cidade abandonada crível".
- **Polimento que ficou:**
  - o neon "RESTAURANT" enquadrado inteiro;
  - os pendentes do diner um pouco mais escuros;
  - um brilho no chão das lojas;
  - a placa "FOR LEASE" e um balcão visível na loja vazia.
- **Ordem dos scripts:** ... → `town_critic_fixes.py` → `town_poles_fix.py` → `town_shops.py` → `town_neon_dim.py` → `town_perf.py` → `town_validate.py` → `town_save.py`.

## Rodadas 6 e 7 (2026-11-30, atrás do 10; falta o teste do usuário)
- **Pedidos do usuário:**
  - o neon "BAR | RESTAURANT" estava de costas (letras espelhadas) e cruzava o toldo. Agora fica **dentro da vitrine** do diner, um vidro para cada palavra e nunca atrás de montante: montantes medidos por raio em Y −1125, −1239/−1285, −1402 e −1524; BAR no vão de Y −1342, RESTAURANT no de −1463. As peças certas são `SM_Neon_Sign_Set_17c`/`17d`; a `17a`/`17b` é um "OPEN" redondo e uma placa de marca de cerveja, fora;
  - a placa "FOR LEASE" vai no centro do vão entre Y −199 e −336;
  - a bicicleta fica caída de lado (`pitch` 84, o eixo comprido da malha é o Y) na poça de luz do poste de Y −1650;
  - os braços dos postes ficam a **8 cm** do centro (o poste tem 8,5 cm de raio nessa altura; com 14 cm a chapa ficava solta).
- **Para o crítico:**
  - um fio de luz do poste entra por cada loja (`SH_DinerShaft`/`SH_VaziaShaft`, SpotLight de 1500 sem sombra; com sombra o vidro bloqueava);
  - a luz que entrava no diner caiu para 30 e os pendentes não parecem mais lâmpadas soltas;
  - uma única janela de cima acesa (`MI_MS_WinLit_Odd`) no E2, em frente à livraria.
- **Erro corrigido:** os postes "a 55%" multiplicavam a cada execução do `town_critic_fixes.py` e a rua escurecia a cada rodada. Agora `PR_StreetLight` = 900 × 0,55, valor absoluto.
- **Notas da rodada 7:**

  | Vista | Nota |
  |---|---|
  | Rua norte | 9 |
  | Vistas da porta | 8,5 |
  | Rua sul | 8,5 |
  | Bicicleta | 8,5 |
  | Loja vazia | 7,5 |
  | Neon de perto | 7,5 |
  | Placa | 7,5 |
  | King Wash | 7,5 |
  | Diner pela calçada | 7 |
  | Fachada de baixo | 7 |
  | Diner pelo vidro | 6,5 |

  Ainda não aprovou.
- **Lista do 10** (crítico, do mais importante para o menos):
  1. **Diner pela calçada e pelo vidro:** ainda é um vazio preto. Falta o balcão ou as banquetas pegando o fio de luz e um brilho frio no chão. As persianas do próprio demo seguram a luz: tirar algumas ou subir as lâminas.
  2. **Placa "FOR LEASE":** está limpa e clara demais. Escurecer uns 30%, amarelar e dobrar um canto, e dar uma aresta visível ao balcão.
  3. **Vitrine do diner:** as "manchas brancas" são peças do demo (roupas ou cortinas) e precisam sair ou escurecer. O toldo rasgado do E2 deve ficar com um rasgo só.
  4. **Janela estranha:** maior, para ser notada da porta.
  5. **Fachadas de baixo e do King Wash:** uma quebra (mancha, placa torta, porta de enrolar meio aberta).
  6. **Fundo da rua:** um detalhe errado longe (porta entreaberta, poste piscando).
- **Fotos:** `Saved/TownPlans/critico_2026-11-30/_folha_rodada7.jpg`. O crítico recebe sempre o enquadramento de terror estilo Silent Hill, cidade abandonada mas crível, e não "rua bonita".
- **Ordem dos scripts:** ... → `town_critic_fixes.py` (já roda o `town_night_fixes.py`) → `town_poles_fix.py` → `town_shops.py` → `town_neon_dim.py` → `town_perf.py` → `town_validate.py` → `town_save.py`. A placa vem do `Tools/make_lease_sign.py`: gerar o PNG com o Python do sistema e importar no editor.

## Rodada 8 (2026-11-30, a lista do 10; **APROVADA** pelo crítico, notas 8 a 9; falta o teste do usuário)
- **Script novo `Tools/town_shops_dez.py`**, para rodar logo **depois** do `town_shops.py`. É idempotente: os atores novos são `DZ_*`, e os atores já existentes que ele muda guardam o estado original nas tags `dz0`/`dzT:`/`dzM:`/`dzm:`/`dzhide`. `REVERT = True` desfaz. Feito, item por item da lista:
  1. **Diner:** o `SH_DinerShaft_1` agora sai de (2240, −1500, 430), a 3500 cd, mirando a mesa da janela (Y −1344), e as banquetas vermelhas aparecem. Também há o `DZ_DinerFloorCold`, um spot frio, largo e fraco (900) no piso atrás do vidro.
  2. **Placa:** `make_lease_sign.py` gera papel amarelado, ~30 % mais escuro, com tinta desbotada, mancha de água e o canto inferior direito dobrado. O **balcão velho ficava atrás do montante de Y −336** e foi movido 95 cm para −Y; o `SH_VaziaShaft_1` mira a aresta dele (2600 cd).
  3. **Vitrine:** os 3 cartazes "lost chicken" do kit (`DB_E2_..._0200..0202`) eram as "manchas brancas"; o 0201 e o 0202 ficam escondidos. O toldo em tiras `0196` virou o `deco_store_awning_intact_4x1` com `cloth_intact_clr_pckr_red` (mesmo topo e face).
  4. **Janela estranha:** agora as duas metades (`0094` + `0095`; antes era só meia janela), com `MI_MS_WinLit_Odd` em Intensity 1,6 e cor (1, 0,42, 0,18). Aparece da porta.
  5. **Quebra embaixo:** a persiana da porta do diner (`0197`) ficou meio levantada (escala Z × 0,42, topo fixo). No `L_Town_StripMall`, o letreiro KING WASH está caído 3° e a placa vertical `99c2` 9°; há também um escorrido (`DZ_KingWashLeak`). ⚠️ O `town_save.py` **não salva o StripMall**: salve com `save_packages` à parte (feito).
  6. **Fundo da rua:** o `PR_StreetLight_36` (Y 2500, no fundo da vista norte) pisca pela função de luz `M_Town_LF_Flicker` (degraus aleatórios ~9/s, 25 % apagado). Numa foto parada isso não aparece.
- **Vistas do crítico gravadas** em `Tools/town_shot_lojas.py` (as da rodada 7 não tinham ficado). Rode com o Simulate ligado.
- **Notas da rodada 8:** rua norte 9; porta, porta direita, neon, bicicleta e rua sul 8,5; diner pela calçada, diner pelo vidro, loja vazia, fachada, King Wash e placa 8. Fotos em `Saved/TownPlans/critico_2026-11-30/_folha_rodada8.jpg`.
- **Lista do 10 da rodada 8** (o que falta):
  1. reflexos roxos/"glitter" no asfalto em 02 e 07;
  2. placa ainda clara para a luz que recebe; a "tela" com ruído na moldura de madeira da loja vazia;
  3. arbusto verde solto na calçada (vista da porta);
  4. calçada estourada de branco e banco claro demais em 03;
  5. um "algo errado" visível em foto parada na rua (o poste que pisca só aparece em jogo);
  6. fachada do King Wash chapada, com o chão preto.
- **Ordem dos scripts:** ... → `town_shops.py` → `town_shops_dez.py` → `town_neon_dim.py` → `town_perf.py` → `town_validate.py` → `town_save.py` (+ salvar o `L_Town_StripMall`).

## Rodadas 9 a 15 (2026-11-30, sem supervisão depois do pedido do usuário; todas **APROVADAS**, 8,5 a 9 por vista; falta o teste do usuário)
- **Pedidos do usuário (fotos dele):**
  - **luz só de fonte visível:** o feixe que eu tinha posto acima do toldo do diner o acendia "do nada". Agora toda luz que entra nas lojas nasce **dentro da cabeça de um poste de verdade** (`street_spot` no `town_shops_dez.py`: `DZ_DinerStreet`, `DZ_DinerFloorCold`, `DZ_DinerBack` do `PR_StreetLight_25`; `DZ_DinerDoorStreet` e `DZ_VaziaStreet` do `PR_StreetLight_30`). Essas luzes usam o **canal de luz 1**, e só o interior da loja recebe esse canal (`ch1()`), então não acendem toldo, fachada nem calçada no caminho. As paredes, o teto e a placa da loja vazia ficam fora do canal 1 (o feixe batia nelas e estourava). As `RectLight` "Spill" de dentro das lojas, que não tinham fonte, saíram;
  - **rua lateral (Elm, Y 3300–4100) fechada pela calçada:** o item 7 do `town_critic_fixes.py` girava a peça de meio-fio 90° e ela ficava com 400 cm em Y, atravessando a boca da rua. As 6 pontas estavam assim. **Corrigido no script** (escolhe o yaw em que a peça fica comprida em X) e na cena (`CF_CurbReturn_1..6`: faixas de 16 cm);
  - **poste e arbusto no meio da Elm:** `SM_Electric_Poles_Set_01a` e `SM_Scraggly_Bush_07a5` do `L_Town_StripMall` foram para a beira norte (Y 4215 e 4300).
- **Pedidos do crítico, resolvidos:**
  - o "arbusto verde" da porta era a **lixeira tombada `SH_BinDown_1`** (verde-oliva), que saiu;
  - o banco claro `CF_Bench_1` saiu (escondido);
  - o "algo errado" de foto parada é uma **cadeira de diner sozinha na calçada da frente** (`DZ_ChairWatching`), torta e sob a luz do poste, virada para a porta da livraria, mais um **jornal largado** na esquina da Elm (`DZ_ElmNewspaper`);
  - o balcão-guichê `SM_Desk_Window` (tela de arame com cara de falsa) saiu; no lugar, as caixas `DZ_VaziaBoxes`;
  - o "painel claro solto" no alto da loja vazia era a **laje do teto do demo do diner** (`SH_DinerDemo_115`, Y −2103 a −327) atravessando a parede: foi cortada em Y −500;
  - as "manchas amarelas" no chão do diner eram o entulho `SH_VaziaDebris_3` e a caixa `SH_VaziaProp_2`, que o `town_shops` põe **fora** da loja vazia (v0 + 900 passa da parede de Y −495): saíram;
  - a parede da loja vazia escureceu (`MI_Town_ShopEmptyWall` 0,17), com manchas de umidade (`DZ_VaziaDamp_*`), e a `SH_VaziaSide_1` foi para a frente da face clara da vitrine lateral do kit (`DB_E2_..._0038`);
  - placa: papel ainda mais escuro;
  - teto/faixa das lojas: `MI_Town_ShopCeilingDark` 0,045;
  - o poste da esquina `TR_SpanPoleE` afundou 20 cm (a ponta redonda aparecia sobre a calçada);
  - o lixo `NP_Lit_30` no asfalto (brilho) foi escondido;
  - a bicicleta saiu de trás do poste;
  - **King Wash:** luminária de parede engradada (`DZ_KingWashLamp`, a mesma da porta da igreja) com luz fraca, e mancha de óleo.
- **Notas da rodada 15:** 9 em 01, 02, 03, 04, 06, 08, 10, 11 e 13; 8,5 em 05, 07, 09 e 12. Fotos em `Saved/TownPlans/critico_2026-11-30/_folha_rodada15.jpg`; as vistas estão gravadas em `Tools/town_shot_lojas.py`.
- **Por que parei sem o 10:** de 11 a 15 as notas ficaram paradas entre 8,5 e 9, e cada rodada trazia pedidos novos. Os que sobraram pedem **mais luz dentro das lojas** (o que contraria a regra "sem luz dentro"), mexer no **material global do asfalto molhado** (o reflexo granulado da poça na 07) e **ferrugem** no hidrante e na lixeira do fundo da vista norte. Ficam para decisão do usuário.
- **Ordem dos scripts:** ... → `town_shops.py` → `town_shops_dez.py` → `town_neon_dim.py` → `town_perf.py` → `town_validate.py` → `town_save.py` + salvar o `L_Town_StripMall` à parte.

## Rodada 16 (2026-11-30, com o usuário; **APROVADA**, 8,5 a 9 por vista; falta o teste do usuário)
- **Pedidos do usuário depois da foto dele:**
  - os **feixes tortos** dos postes para dentro das lojas "quebraram o padrão da rua" e **saíram** (as chamadas `street_spot` ficaram comentadas no `town_shops_dez.py`); os postes voltam a iluminar só para baixo;
  - as **lojas ganham luz por dentro**, mas só de luminárias que estão lá, fracas e falhando, pensando nas lojas em que o jogador vai entrar na versão cidade (seção 14 do `town_shops_dez.py`, pasta `Town/Shops/Lights`):
    - diner: o pendente da mesa de Y −1446 pisca (`M_Town_LF_Flicker2`, 14 cd) e o de Y −1047 fica fraco e firme (6 cd);
    - loja vazia: calha fluorescente `DZ_VaziaTube` no meio do teto, tremendo (`M_Town_LF_Buzz`, 16 cd, `source_length` 90);
    - King Wash: o tubo do meio da lavanderia falha (14 cd);
    - todas sem sombra e com `volumetric_scattering_intensity` 0 (nada de feixe na névoa);
  - **asfalto de plástico:** o pai `MI_Asphalt_09a` tem `Metalness Map?` desligado e **`Metalness Value` 1,0**, então a rua inteira era renderizada como metal espelhado. Agora o `MI_Town_Road` tem metal 0, `Roughness Multi` 4 e `Roughness Power` 0,35 (`Tools/town_wet_rust.py`);
  - **poças de verdade:** decalque nosso `M_Town_PuddleDecal` (AlphaComposite, quase espelho, normal lisa, borda pela máscara `T_Town_PuddleMask` do `Tools/make_puddle_mask.py`), com 13 poças `WR_Puddle_*` nas sarjetas perto dos postes e em 3 buracos da pista;
  - **ferrugem:** hidrante com cópias `/Game/Library/Materials/Town/Rust/*_Rust` (tinta enferrujada) e escorridos de ferrugem no pé do hidrante e das lixeiras (`WR_RustStain_*`). O material da lixeira não tem parâmetro de cor; nela só entra o escorrido;
  - a **cadeira da calçada saiu** ("cadeira aleatória na rua").
- **Notas:** 9 em 01, 02, 05, 06, 08, 11, 12 e 13; 8,5 em 03, 04, 07, 09 e 10. O crítico achou as luzes de dentro críveis ("intensidade de luz esquecida"), com a calha da loja vazia como a mais convincente, e as poças lidas como poças.
- **Lista do 10 da rodada 16:**
  1. um reflexo bege granulado na 07, ainda sem origem achada;
  2. o diner escuro demais na 10 e na 04 (subir o pendente que pisca);
  3. uma poça refletindo a luz da porta do King Wash;
  4. uma poça na sarjeta da esquina da Elm;
  5. uma luz fraca no fundo do salão do diner;
  6. ferrugem nas lixeiras da vista norte.
- **Ordem dos scripts:** ... → `town_shops.py` → `town_shops_dez.py` → `town_wet_rust.py` → `town_neon_dim.py` → `town_perf.py` → `town_validate.py` → `town_save.py`. Para refazer os materiais depois de mudar o código: `REBUILD_LF=True` (funções de luz) e `REBUILD=True` (poça); o grafo é refeito no mesmo asset.
- **Poças, 3ª versão (2026-11-30, depois de 2 reprovações do usuário):**
  - o 1º decalque, quase espelho com normal lisa, ficava granulado no Lumen e com a borda pontilhada ("parece óleo");
  - o plano de água mascarado ficava **voando** de longe e era uma mancha preta chapada;
  - agora são **manchas de asfalto molhado**: decalque AlphaComposite que cobre ~70 % (a textura do asfalto aparece), cor 0,025, rugosidade 0,3 e sem normal própria. São 8 manchas, só nas sarjetas (`WR_Puddle_*`);
  - o asfalto ficou seco de verdade: `Roughness Map?` desligado e `Roughness` 0,92 no `MI_Town_Road` (o mapa do pacote deixava manchas brilhantes);
  - vistas de conferência: `14_poca` e `15_asfalto` no `town_shot_lojas.py`. Falta o usuário aprovar.
- **Poça com o material Single Layer Water, sem o plugin (teste de 2026-11-30, reprovado e tirado):** `Tools/town_puddle_slw.py` (`REMOVE=True` tira) e a malha `SM_Town_Puddle01`, gerada no Blender (`Tools/blender/puddle_mesh.py`). Foto em `Saved/TownPlans/critico_2026-11-30/_poca_slw_teste.jpg`. Aprendizados:
  - o SLW **só compila opaco**: com Masked o erro diz, enganando, "requires the SingleLayerWaterMaterial output node". Por isso a borda irregular tem que estar na malha;
  - o `delete_all_material_expressions` **não apaga** o nó de saída da água; ao reconstruir, apague-o à parte, senão o erro é "only one Single Layer Water node";
  - o raio que mede o chão batia no capô de um carro estacionado e a poça ia para Z 54 ("voando"): meça só contra o `ST_Road_*`;
  - **resultado:** à noite a poça fica um buraco preto com um ponto de brilho do poste. O asfalto não aparece por baixo (`ColorScaleBehindWater` 0,7 não mudou nada com o Substrate) e o reflexo dos prédios acesos não vem. Para ficar bom, precisaria de reflexos de maior qualidade (Lumen com hit lighting ou ray tracing), o que custa desempenho. **A rua ficou sem poça.**
