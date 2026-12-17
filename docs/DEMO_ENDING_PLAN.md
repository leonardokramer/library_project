# Fim da demo: "Make a Wish" e a porta aberta

Status (2026-11-30): **montado e testado no PIE por partes; falta o teste do usuário jogando de verdade.** Plano aprovado.

## Testado no PIE (2026-11-30, com `bForceNight` e atalhos do `Tools/pie_ending.py`)
- Estágio 1 à noite: "Make a Wish" aparece no catálogo entre "Lost Souls" e "Mars", **linha vermelha**, sinopse com o
  nome em quadradinhos; o primeiro cliente da noite pediu "Mars" (vizinho). Relógio segurou em 21:45.
- Clique (seleção) → estágio 2 e pedido do mezanino ("Escapee"); o susto A armou com o jogador no mezanino e pôs o livro na mesa.
- Livro pego → estágio 4; sem clientes, o Estranho entrou pela porta, foi ao balcão, pediu só "Make a Wish".
- Livro no balcão → ele pegou e saiu de costas, de frente para o jogador (~12 cm/s); "Please Leave the Door Open" virou
  a **posição 0** da lista, um livro de Biography na estante virou o livro "Door".
- Confronto (chamado direto, `StartConfront`): empurrão, jogador no chão olhando a porta, porta abre a 100° com
  estrondo, Estranho voa aos trancos para fora (9 m em 2,4 s), porta bate, abre devagar até 95°, jogador levanta
  (`KnockPhase` 0), `ScareDoor_Calcada.bDoorBusy` ligado.
- **Não testado:** o gatilho real do confronto (o `HeldBooks` não é editável pelo Python; condição: livro "Door" na
  mão e < 230 cm do Estranho), o título do Last Borrower na mão, e o ciclo inteiro jogado com teclado.
- **Para testar de novo:** `DemoEnding.bForceNight` (instância) liga a noite do evento em qualquer dia; `Stage` e
  `WalkT` são editáveis na instância. Comandos de teste em `Tools/pie_ending.py` (rodar pelo vigia durante o PIE).

## Depois do primeiro teste do usuário (2026-11-30)
- O pedido vizinho tinha caído num cliente de **devolução** (o pedido nasce no `BeginPlay`, antes do `OnSpawned`
  decidir se é devolução). Agora `BP_Customer.OnSpawned` pergunta `DemoEnding.IsForcedFor(self)`: quem recebeu o pedido
  forçado é sempre empréstimo (a devolução da persona fica para outra visita).
- Sinopse do "Make a Wish" reescrita (`Tools/ending_books.py`).

## Segunda rodada (2026-11-30, pedidos do teste do usuário; conferido no PIE)
- **Pedido fixo em "Mars"** (`PickMars`; vizinho no alfabeto e no mezanino, Sci-Fi). Sem cópias de Mars, volta ao vizinho calculado.
- **Busca do sistema** (`WBP_ScreenBooks.Refresh` + `Tier` + `AddRow`): primeiro os títulos que **começam** com o texto, depois os que contêm, por último os que batem só no autor. Com "ma": Make a Wish, Mars, Matsulki…
- **Susto A** (mesa): `SeenLimit` 99999 no CDO do `BP_Scare_A` (estava 0 e ele reagia na hora em que era visto, de longe), `StareLimit` e `PointMax` 99999 na instância, e o Diretor zera o `OutT` do A a cada quadro nos estágios 2–3 (`KeepA`), então ele não some ao desviar o olhar. O monstro espera parado (clientes içados) até o jogador chegar a < 3 m olhando; recua, aponta e **some quando o jogador pega o livro** (`APhase8`).
- **Sistema:** "Please Leave the Door Open" também em vermelho; "Make a Wish" sai da lista quando é entregue. Modal do pedido mais largo (`PaperText.MinDesiredWidth` 620).
- **Títulos no escuro:** `M_BookStrange` ganhou `TitleGlow` (emissivo só no título): Wish 1,2, Door 0,4. A lombada do Door é vermelha (`CoverTint`) para achar na estante.
- **Livro "Door":** só é sorteado num livro que tem ≥ 4 exemplares do mesmo título a < 90 cm (fica no trecho do próprio gênero; os "perdidos" de outro gênero ficam fora).
- **Estranho segura o livro como os outros:** o andar de costas toca como montagem no `DefaultSlot` do `MH_ABP_Customer`, e a pose de segurar livros continua por cima.
- **Saída:** 2 min de caminhada até X 1010; 2,5 s antes de chegar, a porta abre (`OpenTo` 95, 2,5) e liga a barreira invisível `DemoEnding_DoorBlock` (BlockingVolume na soleira, X 1075); ele sai acelerando (2,5 s até X 1500, animação até 8×), a porta fecha quando ele passa de X 1240, a barreira desliga 1,8 s depois e o Diretor vai para o estágio 9 (falhou; tratar depois).
- **Mais uncanny:** sorriso torto (lado direito a 62 %), olhos arregalados e levemente para cima, rosto mais extrapolado (k 0,6) e corpo mais alto e magro (`Tools/mh_stranger.py`; remontar com `mh_build_all.ps1 -Names Stranger` e depois `Tools/ending_setup.py`, que religa o `ABP_StrangerFace`).

## Terceira rodada (2026-11-30, conferido no PIE)
- **Estranho só pega o livro depois do E:** `P5` espera o `State` 3 do cliente (o jogador apertou E e viu o pedido) e o livro no balcão, conta 2,5 s (`TakeT`) e então pega. Se o livro chega depois, pega depois.
- **Corpo sempre de costas para a porta** (yaw 180 fixo); a cabeça segue o jogador até ±85° (`LookStep`: `FloatAlpha` 1 e `R_neck`/`R_head` aditivos do `MH_ABP_Customer`, 40 %/60 %, suavizado).
- **Livro no peito:** 2 s depois de pegar, o livro é empurrado 7 cm para a frente (`BookPush`).
- **Saída:** ele para em X 900 (a folha da porta não o atravessa), a porta abre rápido, ele sai aos trancos (12 passos/s, sacudindo) até X 1500 em 0,9 s, a porta **bate** (`Slam`, som `S_DoorSlam`) quando ele passa de X 1240; barreira na soleira enquanto isso.
- **Livro "Door":** agora numa fileira do meio (100–165 cm do piso, térreo ou mezanino), **deitado**, capa para cima, com os ~26 cm da fileira liberados (os livros vizinhos somem para Z −6000), sem nada em cima.
- **Erro ao parar o PIE** (`FixOneBook` com malha destruída): `BP_CustomerMH.FixBooks` agora só roda com a malha válida.

## Ajustes de 2026-12-01 (pedidos no fim de 2026-11-30; feitos e conferidos no PIE; falta o teste do usuário)
1. **Luzes no susto da mesa:** o `ScareA_MesaLeitura` estava com `bUseZone` falso e sem `DarkZone`. Agora usa
   `bUseZone` + `DarkZone_Mezanino` (0,3, igual aos outros sustos do mezanino). Conferido no PIE: com o A nascido, a zona
   fica com `Users=1`.
2. **Empurrão na escada:** o `P6` agora exige o livro "Door" na mão, distância 2D < `ConfrontDist` (**150**, editável),
   diferença de altura entre −60 e 60 cm (mesmo andar) e o jogador **de frente** para o Estranho (produto do forward
   com a direção > 0,5 × distância, ~60°). Como a distância é menor, o avanço do empurrão (`PushA`→`PushB`) fica em no
   máximo ~80 cm. Conferido no PIE com o livro pego pelo `OnInteractPressed`: de costas a 120 cm não dispara; de frente a
   200 cm não dispara; de frente a 120 cm dispara e a sequência roda até a porta reabrir.
3. **Pernas cruzando na caminhada de costas:** o `LookStep` (estágio 6) também põe `R_thL` = (0, `LegSpread`, 0) e
   `R_thR` = (0, −`LegSpread`, 0) no `MH_ABP_Customer` (aditivo, `FloatAlpha` 1). `LegSpread` **5** (editável).
   Medido no PIE (distância lateral entre `foot_l` e `foot_r`): 0 → 5–10 cm (quase cruzando); 5 → 17–20 cm.
   Pitch positivo na coxa esquerda abre.
4. **Capacho da entrada:** trocado pela `SM_Doormats_NN_01b` do Meridian (14 Widow St; fibra trançada gasta, com borda,
   sem texto), yaw 90, escala (1,6; 1,6; 1), Z 11 (`Tools/interior_props.py`). A `01d` foi descartada (escrito
   "WELCOME"). Foto antes/depois: `Saved/TownShots/capacho_antes_depois.jpg`.

**Ainda pendente:** o corpo do Estranho continua o do Otávio (as medidas por `set_body_constraints` não pegaram).
**Teste no PIE:** para pôr o livro "Door" na mão, posicione o jogador 60 cm à frente dele (lado do corredor), mire com
`SetControlRotation` e chame `OnInteractPressed` (o `HeldBooks` não aceita escrita pelo Python). Segure a caminhada com
`setwalk 30` (`Tools/pie_ending.py`), senão os 2 min acabam durante o teste e ele sai pela porta (estágio 9).

## Segunda rodada de 2026-12-01 (depois do teste do usuário, "tá quase perfeito"; conferida no PIE; falta o teste do usuário)
1. **Livro "Door" cortado pela coluna da estante:** o `MakeDoorBook` agora só aceita um candidato se a fileira estiver
   cheia em volta da área do livro deitado. Deitado, o livro ocupa ~27 cm **ao longo da fileira** (o `forward` do livro
   em pé aponta ao longo da fileira, não para fora). A checagem pede, na mesma altura (±6) e profundidade (±10):
   ≥ 4 livros entre 3 e 28 cm (`GM`: sem coluna no meio), ≥ 1 entre 30 e 50 cm (`GL`) e ≥ 1 entre −20 e −4 cm (`GR`),
   além dos ≥ 4 de mesmo título a 90 cm. São até 40 tentativas, procurando só na lista do gênero (`BList`).
   Medido no PIE: em 20 sorteios, nenhum traço (complexo, ignorando livros) bateu em nada dentro da área do livro; antes,
   1 em 10 batia. Custo: ~0,9 s de travada única no momento em que o Estranho pega o livro (igual a antes).
2. **Empurrão perto da escada:** o empurrão continua sempre acontecendo (pedido do usuário: não fazer o jogador esperar).
   O `StartConfront` testa a queda com a função nova `FallFree(S, D)`: dois `LineTraceByChannel` (Visibility, a 60 e a
   20 cm abaixo do centro do jogador, de 45 a 200 cm na direção da queda) e devolve o espaço livre. Se a direção natural
   (do Estranho para o jogador) tiver < 175 cm livres, o jogador é posto na linha do caminho do Estranho (Y dele) e cai
   ao longo de ±X, para longe dele. Se ainda faltar espaço, recua para perto dele (no mínimo a 50 cm). Variáveis:
   `FreeDist`, `FallS`, `FallD`. Conferido no PIE: entre o Estranho e a escada, o espaço livre era 45 cm e a queda foi
   para a linha Y 185, deitado para leste. `FallFree` dá 200 em área aberta, 81 contra o balcão e 93 contra a escada.
3. **Braço atravessando o corpo ao olhar para baixo segurando livro:** a pose de segurar é fixa e o corpo inclina com a
   câmera, então perto de −80° o braço entrava no peito. Agora o `BP_LibraryCharacter.MHSync` limita a câmera a
   **−62°** enquanto há livros na mão (aproxima 20 % por quadro, sem tranco). Sem livros, o limite de antes (−70°)
   continua. Conferido por print do PIE.

## Cena final cinematográfica (2026-12-01, pedido do usuário; substitui empurrão, queda e voo; testada no PIE)
O usuário não gostou do puxão para fora, da porta aberta tempo demais e da câmera tremendo no chão. Agora, ao chegar
perto do Estranho com o livro "Door" na mão (`P6`: mesmo andar, |dz| < 60, distância 2D < `ConfrontDist` **200**, sem
exigir estar de frente), o estágio 7 vira uma cena sem controle:
| `SeqT` | O que acontece | Função |
|---|---|---|
| 0 | `SetIgnoreMoveInput`/`SetIgnoreLookInput` ligados; Estranho para (yaw 180, montage de ré parada) | `StartConfront` |
| 0–0,9 | jogador desliza até 125 cm a oeste dele (`PushA`→`PushB`, ease); a câmera mira a cabeça dele (`RInterpTo` 3,5) a cena toda | `CamStep` |
| 0,9–2,6 | cabeça desce devagar para o livro (nod 28, turn −6) | `HeadStep` |
| 2,6–4,2 | cabeça sobe para o rosto do jogador (nod −12) | `HeadStep` |
| 4,2–6,0 | cabeça inclina de lado (tilt 24) e fica encarando | `HeadStep` |
| 6,0–6,22 | puxa o livro: sai do `HeldBooks`, voa até cima do "Make a Wish" na mão dele e é preso a ele | `GrabBook`, `SnapBook` |
| 6,5 | porta abre rápido (`OpenTo` 95, 8), barreira ligada, montage de ré a 2,5× | `RunStart` |
| 6,8–8,2 | corre de costas aos trancos (12 fps, aceleração quadrática, tremida lateral) até X 1500 | `RunStep` |
| X > 1230 | **a porta bate na hora** e ele some com os livros | `SlamNow` |
| bater + 1,6 s | a porta reabre devagar (0,35) | `SeqB` |
| bater + 4,5 s | controle de volta, barreira desligada, `bDoorBusy`, livros e Estranho removidos, estágio 8 | `EndScene` |

Eixos aditivos da cabeça (`R_neck` 40 %, `R_head` 60 %, espaço do componente do MetaHuman), medidos no PIE:
**roll + = baixa a cabeça**, **pitch = inclina de lado**, **yaw + = vira para a direita dele**. Variáveis novas:
`HNod`, `HTilt`, `HTurn`, `SlamT`. `FlyInit`/`FlyStep`/`FlyEnd`/`FallFree` ficaram sem uso (versão antiga).
Sequência de prints (câmera lenta 0,25): `Saved/TownShots/cena_final_sequencia.jpg`.

## Ajustes da cena final (2026-12-01, depois do teste do usuário; conferidos no PIE)
- **Pegada brusca:** o livro voa da mão do jogador para a dele em 0,08 s (era 0,22).
- **Empilhado certo:** o eixo da espessura do livro é o X local (centrado, ±3,27 cm), e na mão o `forward` aponta para
  baixo. O "Door" vai para `posição do Wish − forward × 6,6` com a mesma rotação e preso a ele. Medido: 6,60 cm acima,
  0,00 de desvio lateral, rotações iguais (antes usava o `up`, e o segundo livro ficava torto).
- **Corrida mais rápida:** porta abre em 6,1 s (velocidade 14), ele corre de 6,3 s em 0,75 s até X 1500 (montage de ré a
  4×, `GlobalAnimRateScale` 2,5). A porta bate sozinha (`Slam`) assim que ele passa de X 1230.
- **Atalho de teste `bQuickTest`** (instância do `DemoEnding`, **ligado e salvo: ESTADO DE TESTE**): no primeiro `Poll`,
  `QuickStart` põe o "Make a Wish" no balcão (`PlaceAt` na `CounterZone`), zera os clientes (`SetMaxCustomers 0`) e vai
  direto para o estágio 4; o Estranho entra em segundos. O livro "Door" ainda é sorteado numa estante quando ele sai.
- **Estranho mais uncanny (aparência):** `Tools/stranger_uncanny.py` edita os MIs do `MH_Stranger` (fora do git; rode
  de novo depois de cada rebuild do MetaHuman; `off` volta ao bake). Pele pálida, dessaturada (−0,45), valor 1,12, tom
  (0,93; 0,96; 0,90), rugosidade ×0,72, especular ×1,25, espalhamento ×1,5 (cera). Olhos: íris 1,16× e desbotadas
  (saturação 0,25, valor 0,78/0,70), pupila 0,5, córnea vítrea (0,02). Foto: `Saved/TownShots/rosto_antes_depois.jpg`.
- Prints da pegada e da corrida: `Saved/TownShots/cena_final_pegada.jpg`.

## Luzes piscando na cena final (2026-12-02, depois do teste do usuário, "tá beeeem legal"; conferido no PIE)
- Do momento em que o Estranho inclina a cabeça (`SeqT` 4,2) até a porta bater, **todas as luzes da loja piscam**
  (`FlickA` → `BP_LightRig.FlickerZone` centro (0, 0, 400), meia-caixa (1600, 1000, 700), chance 0,5, duração 999).
- Quando a porta bate (`bFlyGone`), `FlickB` chama `RestoreAll`: tudo aceso normal enquanto a porta reabre e o jogador sai.
- Ambas são chamadas no fim do `SeqStep` (flags `FlickOn`/`FlickOff`). Medido: ~30 % das 142 luzes apagadas a cada
  instante do piscar; depois da batida, 0 apagadas e estágio 8.
- DSL: getter de variável própria com `b` é `Variables|Default|GetFlyGone` (sem o `b`); `(|GetbFlyGone)` só serve entre classes.

## Tela do PC dá a dica e noite mais clara (2026-12-01, pedido do usuário; conferido no PIE; falta o teste do usuário)
- **Olho na tela do computador:** quando o diretor quer avisar, a tela do `Computer_Counter` pisca, mostra o olho vermelho
  da capa do "Make a Wish" e volta ao sistema (~4 s: pisca 0,45 s, preto, olho 2,85 s pulsando, pisca entre olho e
  sistema, preto, sistema). Dispara **uma vez** em cada momento, **só quando a tela está à vista** (`PCInView`: câmera
  olhando para a tela com produto escalar > 0,8, a < 9 m, nada no meio e sistema fechado, cursor do mouse escondido):
  1. "Make a Wish" entrou na lista (estágios 1–3). Se o jogador abriu o sistema antes, dispara quando ele fecha e olha a tela.
  2. O Estranho pegou o livro no balcão (estágio 6).
- **Depois do teste do usuário (mesmo dia; conferido no PIE):** o olho demorava a aparecer depois da pegada (o jogador
  olhava o Estranho, e a tela ficava fora dos ~37° exigidos). Agora:
  - a tela conta como à vista no canto do olho (produto escalar > 0,55);
  - o Estranho pega o livro ~0,5 s depois do pedido aberto (`P5`: `TakeT` > 0,3, antes 2,5);
  - se o sistema estiver aberto na pegada, `EyeClose` o fecha na cara do jogador (`BP_LibraryCharacter.CloseUI`), que vê o
    Estranho saindo de ré e a tela piscar;
  - o olho do "Make a Wish" espera 4 s desde que o livro entrou na lista (`EyeHold`/`EyeHoldStep`), senão rodava ainda
    debaixo da tela "Dia N" no começo do teste.
  - Medido: pedido → pegada → sistema fechado → olho em ~0,4 s; o primeiro olho a 4 s do início.
  - `bQuickTest` **desligado** (pedido do usuário): o teste volta a começar à noite com o primeiro cliente pedindo o Mars.
- **Funções novas:** `EyeTick` (no Tick, depois do `SeqStep`) chama `EyeInitMID` (MID no slot 1 do `PCActor`), `EyeHoldStep`,
  `EyeClose`, `EyeArm` e `EyePlay`; `PCInView` decide se a tela está à vista. Variáveis: `PCActor` (instância = `Computer_Counter`), `ScreenPos`
  (−506, 252, 162), `SysTex`/`EyeTex`, `EyeT` (−1 = parado), `EyeDt`, `EyeInit`, `EyeWishDone`, `EyeStrDone` (`EyeT` e os
  dois `Done` são editáveis por instância só para teste). Troca pelos parâmetros `Emissive Mask` (textura, no MID) e
  `Emissive Intensity` (`SetScalarParameterValueOnMaterials` no componente).
- **Tela parada refeita:** `T_PCScreen_System` copia o `WBP_LibrarySystem` em 4:3 (barra azul "Sistema de Biblioteca -
  Atendimento", coluna BIBLIOTECA com LIVROS/CLIENTES/EMPRÉSTIMO/DEVOLUÇÃO, lista de livros, painel de detalhes, barra
  "Pronto"), com a fonte Roboto do motor. A antiga `T_ComputerScreen` (BIBLIOTECA.EXE) ficou sem uso. As duas texturas
  saem de `Tools/pc_screen_png.ps1` (PNGs em `Tools/covers/`; o .ps1 precisa de BOM UTF-8 no PowerShell 5.1, por causa
  das setas e dos acentos).
- **Noite mais clara:** o `NightPP` do `LightRig` estava com exposição 0 na instância (o aprovado era 0,35, no BP). Agora
  é 0,5 no BP e na instância (+0,5 EV, ~40 % mais claro do que o usuário testou).
- **Armadilhas do DSL desta rodada:** chamada de função própria com argumento precisa do nome
  (`(CallFunction|WalkStep :Dt DeltaSeconds)`); sem o nome, o valor vai para o `self`, o nó falha e o EventGraph inteiro
  fica vazio. O read-back mostra `Class|BPMonsterStand|WalkStep` e `Math|Vector|vector-vector`, que não servem para
  escrever: use `CallFunction|WalkStep`, `-` e `*`. Função recém-criada com parâmetro não aceitou nem o argumento com nome
  na mesma sessão; passe o valor por variável (`EyeDt`). Em `SetTextureParameterValue` e
  `SetScalarParameterValueOnMaterials`, use argumentos com nome (`:self`, `:ParameterName`, `:Value`/`:ParameterValue`).

## Valores (instância/CDO do `BP_DemoEnding`)
`StartDay` 7, `NightMin` 1140 (19:00), `HoldAt` 1305 (21:45), `WalkDur` 120 s (caminhada de costas do balcão até
X 1010), distância do confronto 230 cm, tempos do confronto em `SeqA`/`SeqB` (empurrão 0,35 s, estrondo 1,0 s, voo
até 3,4 s, porta reabre em 6,5 s, levanta em 9,0 s). O Estranho espera parado dentro da porta se o jogador não vier
(o caso de falha fica para depois).

## Ideia em uma linha
Um livro que não existia aparece no sistema, o monstro aponta para ele no mezanino, um cliente "errado" vem buscá-lo e
sai andando de costas; o jogador precisa levar a ele um segundo livro ("Please Leave the Door Open"); o cliente o
derruba, a porta explode, tudo sai voando por ela, a porta bate e depois se abre sozinha: o caminho para a rua.

## Decisões do usuário (2026-11-30)
- Começa no **dia 7**.
- O livro aparecer no sistema, o cliente do pedido vizinho e todo o gatilho do susto acontecem **só à noite** (a partir de
  19:00). **O dia não vira enquanto o evento não se resolve** (o relógio segura em 21:45).
- O rosto do Estranho é montado por Claude.
- Depois do final da porta: **relógio travado e porta aberta**, o jogador pode sair. O término será aperfeiçoado depois.
- Se o jogador não completar o puzzle: tratar depois (por enquanto o Estranho para dentro da porta e espera).

## Peças
| Peça | Onde | O que é |
|---|---|---|
| `BP_DemoEnding` | `/Game/Library/Blueprints/Story`, ator `DemoEnding` em `Gameplay/Story` | Diretor: máquina de estados `Stage` 0–8. |
| `SM_Book_Wish` / `SM_Book_Door` | `/Game/Library/Meshes/Books` | Cópias da `SM_Book_06` com `MI_BookWish` / `MI_BookDoor`. |
| `M_BookStrange` | `/Game/Library/Materials` | Agora com parâmetros `TitleTex` (textura do título) e `CoverTint` (cor da capa). Os 3 livros estranhos usam ele. |
| `T_BookWish_Title`, `T_BookDoor_Title` | `/Game/Library/Materials` | PNGs gerados por `Tools/book_title_png.ps1` (saída em `Tools/covers/`). |
| Linhas `SM_Book_Wish` e `SM_Book_Door` na `DT_Books` | `Tools/ending_books.py` (idempotente) | Wish: *The Observer*, gênero *Unknown*, sinopse com o nome em glifos sem fonte. Door: *Unknown*; o gênero real é sorteado em jogo. |
| `MHC_Stranger` / `BP_MH_Stranger` | `Customers/` (fora do git) | Base do Otávio (já vestido) com rosto Victor extrapolado para longe do Mateo (`Tools/mh_stranger.py`, k 0,35), alto e magro. |
| `ABP_StrangerFace` | `/Game/Library/Characters/Metahumans` | Cópia do `ABP_MonsterFace` com sorriso largo de boca fechada, olhos arregalados e sobrancelha erguida (sem bochecha: sorriso que não chega aos olhos). |

## Título torto do Last Borrower (corrigido em 2026-11-30)
O `M_BookStrange` calculava a posição local a partir da posição no mundo (`WorldPosition` → `TransformPosition` World→Local).
Na mão, o livro é desenhado como primitiva de primeira pessoa (projeção própria), e essa conversão saía distorcida.
Agora a UV do título vem da `PreSkinnedPosition` (posição do vértice, sem nenhuma transformação) passada por um
`VertexInterpolator`. Parado na mesa continua igual (foto conferida). **Falta conferir na mão no PIE.**

## Sequência (estágios do `BP_DemoEnding`)
0. Espera: dia < 7 ou antes das 19:00. "Make a Wish" e "Door" ficam fora do catálogo e dos pedidos.
1. Noite do dia 7: "Make a Wish" entra na lista **em vermelho**; o próximo cliente de empréstimo pede um título vizinho
   no alfabeto. O relógio segura em 21:45.
2. O jogador seleciona o livro no sistema → o susto A (mesa de leitura) é o próximo com certeza: o `ScareManager` deixa
   de sortear e o Diretor arma o A quando o jogador está no mezanino e o A está pronto. O próximo cliente pede um livro
   de uma estante do mezanino.
3. O A aparece, lê, recua e aponta; o livro da mesa (`ScareA_Livro`, agora com a malha `SM_Book_Wish`) aparece.
4. O jogador pega o livro → param de nascer clientes; quando a fila esvazia, entra o Estranho.
5. O Estranho pede só "Make a Wish" (nome e documento em glifos quebrados). Ao ver o livro no balcão, pega na hora.
6. Ele anda de costas até a porta (~2 min, câmera lenta, encarando o jogador). Ao mesmo tempo "Please Leave the Door Open"
   aparece **no topo** da lista, e um livro de um gênero sorteado na estante vira o livro "Door" (troca de malha).
7. O jogador chega perto dele com o "Door" na mão: empurrão, o jogador cai olhando para a porta (câmera presa), a porta
   abre com estrondo, o Estranho e os livros saem voando aos trancos pela porta, a porta bate, abre devagar e fica aberta;
   o jogador levanta.
8. Fim: relógio travado, porta aberta, o susto da porta desligado (`bDoorBusy`), o jogador pode sair.
   Desde 2026-12-16 o `BP_StreetFinale` arma sozinho ao ver o estágio 8 (`ArmCheck`) e a cena da rua com a caçadora
   começa quando o jogador pisa no asfalto ou passa 6 s lá fora ([STREET_FINALE_PLAN.md](STREET_FINALE_PLAN.md)).

## Ganchos nos Blueprints existentes
- `BP_LibrarySystem.BuildCatalog`: pula títulos que o Diretor esconde (`IsHidden`).
- `BP_LibrarySystem.SortOrder`: o título fixo do Diretor (`PinTitle`) vai para o topo (A→Z e Z→A).
- `BP_LibrarySystem.GenreOf`: gênero sorteado do livro "Door" (`GenreOverride`).
- `BP_Customer.BuildRequest`: pedido forçado do Diretor (`TakeForced`) e exclusão dos livros especiais (`IsSpecial`).
- `WBP_Row.Setup`: rótulo vermelho (`IsRed`).
- O clique é lido pelo Diretor na variável `SelTitle` do `WBP_ScreenBooks` (sem gancho).
