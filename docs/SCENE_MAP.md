# Mapa da cena — L_Library (cópia de L_Stationer)

Unidades em cm, coordenadas do mundo. +X aponta para a porta de entrada (lado leste).

## Visão geral
- É um nível comum, **sem World Partition**. São cerca de 8 mil atores: 7.692 StaticMeshActor, 223 GroupActor, cerca de 40 `BP_BookShelfs`, cerca de 40 luzes `BP_Light_0X` (as pendentes), 17 CineCameras e 1 LevelSequence (`Sequence_01`).
- Limites da construção: X de -838 a 1082, Y de -538 a 537, Z de -118 a 870.
- **Térreo:** piso em Z≈10. Papelaria, tintas, cavaletes e estantes.
- **Mezanino e café:** piso em Z≈330. Estantes por gênero (Economy, Fantasy, Biography...), mesas e o balcão do café.
- A iluminação vem das luzes pendentes, das calhas fluorescentes e do PostProcessVolume em (510, 180, 110). Ficam na pasta `Lights/`: SkyAtmosphere, ExponentialHeightFog, DirectionalLight, PostProcessVolume, SkyLight e SM_Sky_Box. Há também 1 BoxReflectionCapture.

## Pontos importantes
| Coisa | Ator | Onde |
|---|---|---|
| Porta de entrada | `WallwDoor01` | X≈1038, Y de 149 a 427 |
| **Balcão do atendente** | `CheckoutBlock_2` | X de -538 a -472, Y de 44 a 292, altura 134 |
| **Computador** (anos 90, bege) | `Computer_Counter` (`SM_Computer_01a`, pasta `Props/Computer`) | pivô (-496, 238, 134,5), yaw 90 (tela para -X, para o atendente), **escala 0,9** (em escala 1 o conjunto tinha 69,5 cm de profundidade e o teclado e o mouse pad passavam da borda do balcão, que tem 66); ocupa X -535,5…-473, Y 216,6…286,2, Z 134…183. Do pacote Police HQ (`/Game/PoliceDepartment`) |
| Tela do computador | slot `Screen` (índice 1) do `Computer_Counter`, com `OverrideMaterials` = `MI_ComputerScreen` | `/Game/Library/Materials/MI_ComputerScreen` (filho de `MI_Screen_01a`, `Enable Emissive? = true`, `Emissive Mask` = `T_PCScreen_System` desde 2026-12-01 (cópia do sistema em 4:3, `Tools/pc_screen_png.ps1`; o `BP_DemoEnding` troca por `T_PCScreen_Eye` em runtime), intensidade 1,6). A textura é 1024², com a tela desenhada só em V 0,24–0,97 (U 0–0,99); o resto é preto para não acender o mouse pad, que usa o mesmo slot |
| **Área do atendente: adereços** (pasta `Props/ClerkArea`, 2026-10-30) | `Prop_FileCab_1…4` (Jobsite VOL.12 `Utility_Storage_01g/i/k/g`, arquivos de aço), `Prop_DeskLamp_1` (Apartment `Light_Props_01j`, luminária laranja), `Prop_InkPad_1` + `Prop_Stamp_1` (Postal Service `Post_Desk_Set_02m/02a`) | arquivos encostados na parede dos fundos (X -729…-681, Y 89…218, altura até Z 114, **frente para +X**, yaw -90); embaixo das prateleiras de madeira originais (Z ≥ 153). Luminária em cima do 2º arquivo (-712, 137,5, 114). Carimbo e almofada na ponta (Y 250) da prateleira de cima (`Bookshelf_7`, Z 245). Orientação das malhas: nos arquivos e na luminária a **frente é +Y local** (yaw -90 leva a frente para +X). O armário de escaninhos (190 cm) e o carrinho de arame (168 cm) **não cabem** ali: a prateleira original fica a Z 153–163 |
| **Mezanino: canto de leitura e adereços** (pasta `Props/Mezzanine`, 2026-10-30) | `Prop_Sofa_1` (Apartment `Furniture_01f`, sofá florido), `Prop_CoffeeTable_1` (`Coffee_Table_01a`), `Prop_Nightstand_1` (`Furniture_01n`; o `Furniture_01m` vem com uma gaveta solta em cima e a luminária ficava flutuando), `Prop_NookLamp_1` (`Light_Props_01k`), `Prop_TableLamp_1/2` (`Light_Props_01j`), `Prop_Newspapers_1` (Postal `Newspapers_01c`) | o canto de leitura fica na parede norte, **encostado na lateral leste da `BP_BookShelfs36`** (estante X 527…677, frente em Y 384; o sofá fica ao lado e não na frente, então a estante continua acessível): sofá centro (762, 379), X 690…834, Y 340…419 (costas a 1 cm da frente da `ColumnBigger2`, que avança 10 cm da parede), **frente para -Y** (yaw 180; a frente das malhas do Apartment é +Y local); mesinha (758, 283); criado-mudo (862, 396) com a luminária em cima (Z 383,6). A cadeira do lado norte da mesa redonda de (950, 250) volta a ficar em (950, 312): com o canto de leitura deslocado para o oeste sobra espaço atrás dela (tentar antes no lado oeste da mesa também ficou estranho). Luminárias nas mesas redondas em (985, 0) e (985, 250), tampo Z 415; jornal na mesa comprida (640, -45, 414). Regra para próximas colocações: deixar ≥ 80 cm atrás de qualquer cadeira |
| **Quadros** (pasta `Props/Walls`, 2026-10-30) | `Prop_Frame_1…5` (Wall Decor `Wall_Frame_14g`, `15h`, `14e`, `15i`, `14f`: botânicos e pássaros) | na **parede norte do mezanino** (face interna Y 430), leste da `ColumnBigger2`: painel de 3 acima do canto de leitura (X 764…914, Z 465…565) e 2 mais a leste (X 919…1010, Z 480…530). yaw 180 (frente para -Y); a frente das malhas do Wall Decor é +Y local e a **origem fica no centro-baixo**, com as costas em Y local mínimo (-1 a -3,5): colocar com Y = 430 - 0,2 + Y_min_local. Não há parede livre no térreo perto da porta (estante 35, placa da loja, persianas); o painel "perto da escada" ficou de fora porque não achei trecho livre nos 2 andares sem cobrir quadros ou janelas existentes |
| ~~Caixa registradora~~ | removida em 2026-10-29 | o computador ocupa o lugar dela. A papelaria e a caneca que ficavam sobre o balcão também foram retiradas |
| Placa "Cashier" | `CashierSign` | X -506, Y de 150 a 221, Z de 261 a 290 |
| Escada para o mezanino | `StairHalf_02` | X de -450 a -164, Y de 292 a 443, sobe de Z 10 até 434. **Medido com raios (2026-11-11): o pé fica a LESTE (X ≈ −160, Z 10) e o topo a OESTE (X ≈ −450, Z ≈ 330); sobe em direção a −X.** Degraus de ~26 cm de altura e ~25–30 de profundidade (degrau plano em X −330…−310 = Z 191,8); passagem andável Y 308–430 (corrimão aberto ao sul, parede a Y 430) |
| `Scare_PC` (`Gameplay/Scares/PC`) | `BP_Scare_PC` | (−440, 280, −20), yaw 0: susto do computador (substituiu o `ScareB_PC`). Variantes por posição do jogador: 1 junto da parede (este ponto), 2 agachado em `P2` (−425, 250, 63), 3 em `P3` (−428, 226, 70); fuga agachada até (−448, 280, 10) atrás do monitor. Ver MONSTER_METAHUMAN, "Lapidação 1" |
| `ScareD_Escada` (`Gameplay/Scares/D`) | `BP_Scare_D` | (−320, 395, 191,8), yaw 0: monstro parado no degrau do meio, de frente para o pé da escada (+X) |
| Paredes atrás do balcão | `Wall24`, `Wall25` | X≈-740 |
| ~~Café do mezanino~~ | removido em 2026-10-29 | balcões `CheckoutBlock_01/02`, máquina, 17 canecas, 12 pratos, 5 porta-guardanapos e a lousa foram apagados |
| **Sala de leitura** (mezanino) | `TableBig_01`, `TableSmall_2`, `TableSmall_3`, 10 `Chair_*` | mesa comprida no sentido norte–sul, centro (640, 0), X 579…701, Y -150…150, com 3 cadeiras de cada lado. A cadeira da ponta norte (`Chair_14`) foi **removida pelo usuário de propósito** para dar mais espaço: não recolocar. Duas mesas redondas junto às janelas do leste, em (950, 0) e (950, 250), com 2 cadeiras cada (Y ±62). Corredor livre de ~1,5 m entre a comprida e as redondas e de mais de 2 m nas pontas. A mesa redonda do sul (950, -250) foi removida porque as cadeiras ficavam a ~55 cm das estantes 23/24 e atrapalhavam pegar livros |

**Espaço do atendente:** fica entre o balcão e a parede, X de -730 a -538, Y de 44 a 292.
**O cliente fica** do lado +X do balcão, em X≈-420.

## Atores de gameplay que adicionamos (pasta `Gameplay/`)
| Ator | Posição | Para quê |
|---|---|---|
| `PlayerStart` | (-640, 170, 102), yaw 0 | Jogador nasce atrás do balcão, olhando para a loja |
| `NavMeshBounds` | centro (122, 0, 220), escala (9.8, 5.5, 2.6) | NavMesh nos dois andares |
| `NPC_Spawn` (`Gameplay/NPCPoints`) | (1000, 207, 20), yaw 180 | Porta: o NPC surge e some aqui (a folha da porta fica por volta de Y 165–245) |
| `NPC_Entry` | (820, 207, 20) | Primeiro passo: entra em linha reta pela porta |
| `NPC_Counter` | (-438, 170, 20), yaw 180 | Posição 0 da fila, colada no balcão (a frente do balcão fica em X -472) |
| `NPC_Exit` | (-380, 255, 20) | Começo da faixa de saída (Y≈250, paralela à fila) |
| `CustomerSpawner` (`Gameplay/NPCs`) | (900, 207, 20) | Gera os clientes e controla a fila |
| `LibrarySystem` (`Gameplay/`) | (-505, 252.8, 161), sobre o computador | "Computador": banco de usuários/empréstimos e a caixa de colisão que o E encontra (`Collision` com BoxExtent (36, 40, 28), cobre o conjunto monitor/CPU/teclado) |

**Corredor de clientes:** os traces mostram livre o trecho de Y 170 a 290 entre o balcão e a porta. Há expositores baixos em Y 10–166 (ex.: `Bookshelf_6`); a escada começa em Y 292 e a `Column3` fica em (-460, 300). A fila fica em Y 170 e a saída em Y 250–255.

### Pontos de despertar da abdução (2026-11-22, sem atores)
`WakePts`/`WakeYaws` no CDO do `BP_Scare_B` (e filhos), Z = piso + 100. São **30 pontos**: os 13 primeiros mais 17 escolhidos por amostragem do mais distante sobre 380 lugares livres. A varredura de raios exige chão a ±8 cm, 240 cm livres acima e 75 cm em 8 direções a 40/100/170 cm; fora da área do atendente e da escada. Distância mínima entre pontos ~2 m.
- Térreo: (−360,−300), (360,−300), (660,−240), (900,0), (60,−180), (0,300), (660,180), (−600,20), (320,140), (−320,180), (920,300), (−200,−60), (920,−300), (480,−60), (−120,−340), (240,−60), (0,20), (−560,−340), (−400,−20).
- Mezanino: (−600,−240), (−60,−300), (600,−240), (840,120), (660,240), (−600,180), (−200,100), (280,−300), (920,−300), (−320,−260), (800,−100).

`DarkZone_Loja` (`BP_DarkZone_C_8`, `Gameplay/Scares`) escurece os dois andares enquanto há clientes içados.

### NavMesh sem ilhas em cima dos móveis (pasta `Gameplay/NavModifiers`)
O Recast gera NavMesh em qualquer superfície plana, inclusive mesas, balcões e estantes. Para evitar isso, há 8 `NavModifierVolume` com `AreaClass = NavArea_Null` (`NavBlock_{Ground,Upper}_{A..D}`):
- No térreo eles cobrem Z de 40 a 300, e no mezanino Z de 360 a 850. A navegação só existe rente aos pisos (Z≈10 e Z≈330).
- O retângulo da escada (X de -480 a -134, Y de 262 a 473) fica **de fora** dos volumes. Por isso os volumes são 4 caixas por andar em volta dele.
- Se aparecer outra área elevada que precise ser andável (rampa, palco), abra um buraco nos volumes ali.
- **Balcão (2026-11-16):** a malha do balcão da Stationer (`SM_CheckoutBlock_02`, `StaticMeshActor_255`, X −538…−472, Y 44…292) apagava a navegação de toda a área do atendente, embora o colisor físico seja do tamanho dele. Os testes de colisão não acham nada: só tirando o balcão do lugar a malha aparecia. A correção ficou por instância, sem mexer no asset: `bCanEverAffectNavigation` desligado no `StaticMeshComponent0` dele e um 9º volume nulo, **`NavBlock_Counter`** (`NavModifierVolume_8`, X −540…−470, Y 42…294, Z −10…150), do tamanho exato do balcão, para nada atravessá-lo.
- **`RecastNavMesh-Default` (2026-11-16):** `AgentRadius` **30** (era 35), `AgentMaxSlope` **50** (era 44), `NavMeshResolutionParams` com `cellSize` **10** e `agentMaxStepHeight` **55** nas 3 resoluções (era 38/19/19 e 35), `TileSizeUU` **500** (era 1000), `RuntimeGeneration` Static. Motivos:
  - a escada (13 degraus de 26 × 26 cm, X −160…−470, Y ~310…427) virava "beirada" com passo 35;
  - no pé da escada, duas colunas e dois rodapés deixam 96 cm livres, e com raio 35 e células de 19 a passagem fechava.
  - **Agora térreo, atrás do balcão, escada e mezanino formam uma malha só.** Os caminhos dos clientes (porta → fila) foram conferidos.
- **Como reconstruir:** digite `RebuildNavigation` no console do editor e salve o mapa. O log mostra 0,03 s, porque o build é assíncrono. Para conferir, aperte **P** na viewport.
- **Diagnóstico sem ver a viewport:** gere em `Dynamic` + `bForceRebuildOnLoad` no PIE e use `ProjectPointToNavigation` (existe malha no ponto?) e `FindPathToLocationSynchronously` (caminho parcial termina no ponto mais próximo alcançável). Um limite reto e sem erosão (ex.: Y = 0 exato) indica modificador de área ou borda de tile, não obstáculo.

## Clientes: `BP_Customer` (`/Game/Library/Characters/`, pasta `Gameplay/NPCs`)
Não há clientes colocados na cena: todos nascem pelo `BP_CustomerSpawner`.
- **Porta falsa por enquanto:** a porta está fundida na malha `SM_WallwDoor01` e não abre. O cliente surge em `NPC_Spawn`, logo do lado de dentro, e some quando volta lá. `PlayBell()` é um gancho vazio para o som do sininho, porque o projeto não tem nenhum som ainda.
- **Configuração:**
  - Pai `Character`, malha `SKM_Quinn_Simple` com **`AnimClass = ABP_Customer`** (`/Game/Library/Characters/`), offset Z -89 e yaw -90.
  - O `ABP_Customer` é uma cópia do `ABP_Unarmed` em que `ShouldMove = GroundSpeed > 3`, sem exigir aceleração.
  - No original, a aceleração da IA chega zerada em quadros alternados. O `ShouldMove` piscava e a caminhada ficava picotada, "como W apertado aos toquinhos".
  - `AIController` com `AutoPossessAI = PlacedInWorldOrSpawned`.
  - **Colisão entre clientes:** no BeginPlay, a cápsula vira ObjectType **Vehicle** e passa a **ignorar Vehicle**. Os clientes atravessam uns aos outros (sem isso, quem saía e quem entrava travavam na porta), mas continuam sólidos para o jogador, porque o perfil Pawn bloqueia Vehicle. Por isso o `TraceCustomer` do personagem procura `ObjectTypeQuery5` (Vehicle).
  - `bUseControllerRotationYaw = false` e `bOrientRotationToMovement = true`, porque senão o `SetActorRotation` é ignorado. `MaxWalkSpeed` é 150.
  - **`NavMovementProperties.bUseAccelerationForPaths = true`** no CDO (os spawnados herdam). Sem isso, o NPC desliza em pose idle: o `ABP_Unarmed` só ativa a caminhada (`ShouldMove`) com aceleração ≠ 0, e o movimento por IA não gera aceleração por padrão.
- **Variáveis:**
  - `State`: 0 recém-criado, 1 andando, 2 no balcão (pode pedir), 3 pedido mostrado, 4 indo embora, **5 esperando na fila**.
  - `RequestedTitles` e `RequestedAuthors` (arrays de string), `CarriedBooks`.
  - Caminho: `Path` (Array Vector), `PathIdx`, `QueueIndex`, `Leaving`, `FineApproach`, `FineTime`.
  - Preenchidas pelo spawner: `Spawner`, `CounterZone` e `ExitPoints`.
- **BeginPlay:** só `BuildRequest()`. Ele sorteia de 1 a 3 **títulos distintos** entre os `BP_Book` da cena que estão no catálogo, **excluindo títulos já pedidos por outros clientes vivos** (via `GetRequested()` de cada um). Se não sobrar nada, o pedido fica vazio e o spawner descarta o cliente.
- **`StartPath(Points)`:** grava o caminho, zera o `PathIdx`, vai para State 1 (ou 4 se `Leaving`) e faz `SimpleMoveToLocation(Points[0])`.
- **`UpdateWalk(Delta)`**, chamado no Tick em State 1 ou 4:
  - Ponto intermediário a menos de 60 cm: passa para o próximo ponto.
  - Último ponto e saindo, a menos de **120 cm** (ou travado): `PlayBell`, destrói os `CarriedBooks` e se destrói. É assim que ele some na porta. Com 60 cm, às vezes ele parava antes, porque o navmesh acaba antes da parede, e ficava preso.
  - **Detector de travado:** `StuckTime` soma enquanto a velocidade XY for < 5 cm/s e zera quando ele anda (também zera no `StartPath`). Passou de 1,5 s: num ponto intermediário, avança para o próximo; no último ponto, some (saindo) ou entra na aproximação fina (chegando).
  - **Detector de travado (reescrito em 2026-11-07, o antigo "pula ponto / chega onde estiver / some onde estiver" deixava o cliente parado para sempre quando o jogador bloqueava):** `UpdateWalk` chama `MoveTrack(Delta)` (acumula `MoveTime` andando; depois de 1,5 s andando zera `StuckRetries` e, se `bGhost`, volta ao normal quando o jogador está a > 100 cm) e `StuckStep`. Com `StuckTime` > 1,5 s: `RetryMove` refaz o `SimpleMoveToLocation` ao ponto atual (re-roteia em volta do jogador) e soma `StuckRetries`; `Escalate`: com ≥ 2 retries liga o **fantasma** (`GhostMode(true)`: a cápsula passa a ignorar o canal Pawn e atravessa o jogador); com ≥ 8 (~12 s) e fora da vista do jogador (dot < 0,3) teleporta ao ponto atual. Só se considera "chegou" perto do alvo: ponto intermediário < 60 cm, saída < 120 cm, aproximação fina < 60 cm, e com ≥ 3 retries a folga cresce 150 cm; se a aproximação fina estoura 1,5 s longe (> 100 cm), `FineFail` volta ao movimento normal (com retry) em vez de `Arrive`. Testado: jogador parado no corredor (0; 190) e no portão (800; 207): o cliente desviou na 1ª tentativa e chegou à fila. O fantasma não foi disparado em teste (só compilado). ⚠️ Não nomeie uma função `SetX` se existe variável `X`: o nó vira o setter da variável (foi por isso que `SetGhost` virou `GhostMode`).
  - **Jogador no caminho (2026-11-07, substitui o "fantasma"):** `UpdateWalk` agora é só `PlayerBlock` + `BlockStep` + `WalkCore` (o antigo corpo). `PlayerBlock` = jogador a < 130 cm e na direção do alvo (dot > 0,4): o cliente dá `StopMovement`, zera o detector de travado e **espera parado**; quando o jogador sai, `BlockStep` refaz o `SimpleMoveToLocation` (`RetryMove`) e ele termina o caminho. `Escalate` ficou só com o teleporte fora da vista (≥ 8 retries); `GhostMode` não é mais chamado. Testado: jogador parado em (−100; 236) → cliente parou em X −3, e depois de soltar chegou ao balcão (State 2).
  - Último ponto e chegando, a menos de 60 cm: entra em **aproximação fina**. Chama `StopMovement` no controller e depois `AddMovementInput(Normalize2D(alvo - posição), 0.5)` até ficar a menos de 6 cm ou passar 1,5 s.
  - Chegou: `Arrive()` → State 2 se `QueueIndex == 0`, senão State 5. É isso que cola o NPC no balcão (para em X≈-437).
- **`GoToSlot(Index, Loc)`**, chamado pelo spawner quando a fila anda:
  - State 5: `StartPath([Loc])`.
  - State 1: troca o último ponto do caminho e, se já está indo para ele, refaz o `SimpleMove`.
  - States 2, 3 e 4: ignora.
- **Tick:** os States 2, 3 e 5 giram suavemente para yaw 180.
- **Identidade:** `CustomerName` e `CustomerDoc` (string), lidos por `GetIdentity() → (Name, Doc)`. São preenchidos em **`OnSpawned()`**, que o spawner chama logo depois do spawn: ela toca o `PlayBell` e chama `BP_LibrarySystem.PickPerson()` (via `GetActorOfClass`).
- **`Interact() → (Result int, Message text)`.** Quem cuida da UI é o personagem. O cliente não conhece o `BP_LibraryCharacter`.
  - **State 2 ou 3:** vai para State 3 e devolve `1` + `BuildListText()`. O texto é `Nome: X`, `Documento: Y`, uma linha em branco e depois uma linha por livro: `- Título  (Autor)`. Com o pedido já mostrado, o E só mostra o papel de novo.
  - **O E não entrega mais os livros.** A entrega acontece só pelo sistema (`BP_LibrarySystem.ConfirmLoan` → `CompleteLoan()`).
  - Os outros States (inclusive quem está na fila) devolvem `0`.
- **`CompleteLoan()`:** `TakeBooks()`, `Leaving = true`, `StartPath(ExitPoints)` e `Spawner.OnCustomerServed(self)`.
- **`CheckDelivery()`** (não é mais chamado; a mesma lógica agora está em `BP_LibrarySystem.TitlesMatch`): pega `CounterZone.GetBooksInZone()`.
  - Se a quantidade for diferente da pedida, a entrega está errada.
  - Senão, para cada livro, procura o título numa cópia de `RequestedTitles` e remove (multiconjunto). Se algum título não bater, a entrega está errada.
  - A comparação é **por título**, e não por malha: `SM_Book_02` e `SM_Book_07` são os dois "Diary of Ms. Rose".
- **`TakeBooks()`:** desliga a colisão de cada livro do balcão e faz `AttachActorToComponent(Mesh, "hand_r", SnapToTarget, SnapToTarget, KeepWorld)`. Depois aplica `SetActorRelativeTransform`:
  - Rotação relativa fixa **(Roll -86.16, Pitch -3.04, Yaw 85.99)**: o livro fica **em pé ao lado da coxa**, preso pela borda de cima (4 cm abaixo do topo), com a capa para fora e a lombada para trás.
  - Posição = `RotateVector((s - c.x, -c.y, (4 - h.z) - c.z), rot)`, em que `(c, h)` = `GetBookExtents` e `s = ((n-1)/2 - i) * 4.6`. A pilha fica centrada na mão.
  - Valores calculados com a rotação do osso `hand_r` no idle (lida no Simulate) e conferidos com foto.
  - Ajuste fino: mude a rotação/offset no grafo do `TakeBooks`. Para testar rápido, use o modo Simulate + `set_actor_transform(worldspace=false)` nos livros presos.
  - **Não há reposição na estante.**

## Fila: `BP_CustomerSpawner` (`/Game/Library/Blueprints/`, ator `CustomerSpawner`)
- **Instance-editable:**
  - Pontos: `DoorPoint = NPC_Spawn`, `EntryPoint = NPC_Entry`, `CounterPoint = NPC_Counter`, `ExitLanePoint = NPC_Exit` e `CounterZone = Zone_Counter`.
  - Tempo: `FirstDelay` 5 s, `MinInterval` **180 s** e `MaxInterval` **360 s**. Antes eram 60–120 s; com o sistema, o ciclo ficou longo e a ideia é o jogador esperar um pouco, com fila só às vezes.
  - Fila: `MaxCustomers` 3 e `SlotStep` (90, 0, 0).
- `Queue` (Array BP_Customer) guarda os clientes na ordem da fila. A posição i fica em `CounterPoint + SlotStep * i`, ou seja, X -438, -348, -258 e -168 em Y 170.
- **BeginPlay:** `SetTimerbyFunctionName("TrySpawn", FirstDelay)`.
- **`TrySpawn()`:**
  - Primeiro rearma o timer com `RandomFloatInRange(Min, Max)`.
  - Se a `Queue` tiver menos que `MaxCustomers`: spawna o `BP_Customer` em `DoorPoint + (0, 0, 80)`, yaw 180. Depois preenche `Spawner`, `CounterZone` e `ExitPoints = [ExitLanePoint, (EntryPoint.x, 250), DoorPoint]`.
  - Se o pedido veio vazio, destrói o cliente.
  - Senão: entra na `Queue`, recebe o `QueueIndex`, chama `OnSpawned` (sininho + identidade) e `StartPath([EntryPoint, posição da vez])`.
  - Os arrays de pontos são montados em **variáveis locais com `Add`**, porque o MakeArray do DSL só aceita 1 elemento.
- **`OnCustomerServed(c)`:** tira `c` da `Queue` e chama `GoToSlot(i, posição i)` em todos os outros. A fila anda assim que o da frente pega os livros, enquanto ele sai pela faixa Y≈250.
- **Verificado no PIE:**
  - Intervalos de 2–4 s formam a fila de 4, com o da frente em State 2 em X -437 e os outros em State 5.
  - Livro errado + E: nada acontece.
  - Livros certos + E: o da frente sai e some na porta, os outros avançam uma posição e um 5º cliente entra no fim da fila.

## Sistema da livraria: `BP_LibrarySystem` (`/Game/Library/Blueprints/`, ator `LibrarySystem`)
É o "computador". Por enquanto fica na caixa registradora; quando houver um monitor de verdade, basta mover o ator.
- **Colisão:** a raiz é o `Collision` (BoxComponent, extent (36, 40, 28), perfil `OverlapAllDynamic`, ObjectType **WorldDynamic** = `ObjectTypeQuery2`, oculto no jogo). Ele cobre o computador do balcão (centro (-505, 252.8, 161): X de -541 a -469, Y de 213 a 293, Z de 133 a 189), logo ao lado da `Zone_Counter`. Para mudar o extent pelo MCP: `ObjectTools.set_properties` com `values` = `{"BoxExtent":"(X=36.0,Y=40.0,Z=28.0)"}` (o formato `{x,y,z}` só aplicou o X).
- **Instance-editable:** `Spawner = CustomerSpawner` e `CounterZone = Zone_Counter`.
- **Dados** (arrays paralelos, porque o MCP não cria struct; seeds no CDO):
  - **Personas fixas (2026-11-04):** cada linha da `DT_People` é uma pessoa com um MetaHuman fixo (`BP_CustomerMH.ChooseVisual`, pelo **índice da linha**, 0 = P01). Mapa: P01 Helena → `MH_Ada` · P02 Marcos → `MH_Kelvin` · P03 Beatriz → `MH_Aera` · P04 Tomás → `MH_Cameron` · **P05 Lúcia → sem MetaHuman (nunca é sorteada)** · P06 Rafael → `MH_Bo` · P07 Clara → `MH_Celeste` · P08 Otávio → `MH_Bruce` · P09 Isadora → `MH_Asha` · P10 Joaquim → `MH_Aoi`. Se reordenar ou apagar linhas da tabela, ajuste o `ChooseVisual` e o `idx != 4` de `ListCandidates`. Estado inicial (`DT_SeedLoans` + `Users` do `BP_LibrarySystem`): **cadastradas** Helena (2 em aberto), Clara (1), Otávio (3, no limite), Joaquim (1), Tomás e Isadora (nada em aberto); **sem cadastro** Marcos, Beatriz e Rafael. Vencimentos (dia do jogo): Helena 1 e 2, Otávio 2, 3 e 4, Clara 3, Joaquim 4.
  - `DT_People` (`/Game/Library/Data/Tables`, struct `S_Person`): pool de 10 pessoas (Helena Duarte 48.213.907, Marcos Vieira 31.774.520, Beatriz Nakamura 52.908.163, Tomás Albuquerque 27.461.398, Lúcia Ferraz 63.085.214, Rafael Monteiro 19.630.842, Clara Bittencourt 44.517.069, Otávio Reis 38.902.475, Isadora Lins 57.246.381, Joaquim Prado 22.358.716).
  - `BP_LibrarySystem.Users` (array de `S_Person`): o cadastro. Começa com Helena, Tomás, Clara, Otávio e Joaquim; os outros cinco precisam ser cadastrados. O cadastro vive só durante a sessão (não há SaveGame ainda).
  - `LoanDocs[]`, `LoanTitles[]` (títulos juntados por ` | `) e `LoanCount`.
  - Rascunho: `DraftDoc`, `DraftTitles[]` e `DraftStatus`.
- **Funções:**
  - `NormDoc(Doc)` tira pontos, traços e espaços. Toda comparação de documento passa por ela, então "27461398" acha "27.461.398".
  - `FindDocIndex(Doc) → int`.
  - `PickPerson() → (PName, PDoc)` sorteia do pool alguém que não esteja na loja (lê `GetIdentity` de todos os `BP_Customer`).
  - `BuildCatalog() → (Titles, Authors, Counts)`:
    - Os títulos e autores vêm da `DT_Books`, sem repetir título, então todos os 19 títulos aparecem, mesmo com 0 cópias.
    - `Counts` = livros com `State == 0` que **não** estão no balcão (na estante, ou parados em outro lugar).
  - `FindUsers(Query) → (Names, Docs)`: com `Query` vazia, lista todos. Senão, `Contains` (sem diferenciar maiúsculas) no nome **ou** no documento normalizado.
  - `RegisterUser(NewName, NewDoc) → (Ok, Msg)`: recusa vazio ou documento repetido. Se o cliente da frente **não** tem cadastro, também recusa documento diferente do dele ("O documento não confere com o do cliente no balcão.") e nome diferente (sem diferenciar maiúsculas, mas **com** acentos: "O nome não confere…"). Sem cliente no balcão, ou se o cliente já tem cadastro, aceita qualquer nome e documento.
  - `CounterTitles()` e `TitlesMatch(A, B)` (multiconjunto, mesma lógica do antigo `CheckDelivery`).
  - **`ConfirmLoan(Doc, Titles) → (Ok, Msg)`**, nesta ordem:
    1. Sem itens: "Nenhum livro lançado."
    2. Documento fora do cadastro: "Selecione um usuário cadastrado."
    3. Sem cliente da frente em State 2/3: "Não há cliente no balcão."
    4. Documento ≠ o do cliente: "Este usuário não é o cliente do balcão."
    5. Balcão ≠ lançamento: "Os livros no balcão não conferem com o lançamento."
    6. Lançamento ≠ pedido: "Estes não são os livros do pedido."
    7. Tudo certo: registra o empréstimo, `ClearDraft()`, `Cust.CompleteLoan()` e devolve "Empréstimo registrado."
  - `ClearDraft()`.

## Tela do sistema: `WBP_LibrarySystem` (`/Game/Library/UI/`)
- **Layout:**
  - Tela cheia, com fundo quase preto esverdeado (alfa 0,97) e texto verde de terminal.
  - **Padding esquerdo de 470 px**, para o papel do pedido (`WBP_RequestList`, x 40) ficar visível ao lado.
  - Três colunas: **ACERVO** (`SearchBox` + `BookList`), **USUÁRIO** (`UserSearch` + `UserList` + "Cadastrar novo usuário" → `NewUserPanel` com `NewName`, `NewDoc`, Salvar e Cancelar) e **NOVO EMPRÉSTIMO** (`SelectedUserText`, `LoanItems`, `StatusText` em âmbar, "Lançar empréstimo" → `ConfirmPanel` com Confirmar e Voltar, "Limpar lançamento" e "Sair do sistema").
- **Linhas:** `WBP_Row` (Button + TextBlock `Label`), com `Setup(InOwner, InKind, InValue, InValue2, InIndex, InLabel, InEnabled)`. O clique chama `Owner.OnRowClicked(Kind, Value, Value2, Index)`.
  - Kind 0 = livro (adiciona aos itens, máximo de 3; a linha fica desabilitada com 0 cópias).
  - Kind 1 = usuário (seleciona).
  - Kind 2 = item lançado (remove).
- **Variáveis:** `System`, `SelDoc`, `SelName`, `Items[]` e `Status`.
- **`Open(Sys)`** carrega o rascunho do sistema, esconde os painéis, faz `ResolveName` e depois `RefreshAll`. Cada mudança chama `SaveDraft()`, que grava de volta no sistema.
- **Eventos (`BindToEventProperty`):** `OnTextChanged` do `SearchBox` → `RefreshBooks` e do `UserSearch` → `RefreshUsers`. `OnClicked` dos 8 botões → `OnNewUser`, `OnSaveUser`, `OnCancelUser`, `OnLaunch`, `OnConfirm`, `OnBack`, `OnClear` e `OnExit`.
- **`OnConfirm`:** chama `System.ConfirmLoan(SelDoc, Items)`.
  - Se der certo: limpa as variáveis e chama `CloseSystem(true)`, que esconde o papel (`HideRequest` do personagem).
  - Se der errado: mostra o aviso e salva o rascunho.
- **`CloseSystem(Done)`:** `SaveDraft`, `RemoveFromParent`, `SetInputModeGameOnly` e esconde o cursor.
- **Ainda falta:** Esc/B não fecham a tela (só o botão "Sair do sistema"). O controle navega pelos botões do UMG, mas ainda não foi testado.

## Game setup
- World Settings → GameMode Override = `/Game/Library/Blueprints/BP_LibraryGameMode`, que é filho de `BP_FirstPersonGameMode`. Controller: `BP_FirstPersonPlayerController`.
- Pawn: **`/Game/Library/Blueprints/BP_LibraryCharacter`**, filho de `BP_FirstPersonCharacter`. Configuração:
  - **Sem pulo:** `JumpMaxCount = 0` e `JumpZVelocity = 0`.
  - **Caminhada lenta:** `MaxWalkSpeed = 200` (o template usa 600).
  - `MaxAcceleration = 800` e `BrakingDecelerationWalking = 1200`, para começar e parar com suavidade.
  - Para ajustar o ritmo, mude isso no CharMoveComp do CDO.
- Animações de andar para NPCs: `/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run` (blendspace por velocidade) e `.../Unarmed/Walk/MF_Unarmed_Walk_*`.
- O template First Person trouxe `/Game/FirstPerson`, `/Game/Input` e `/Game/Characters/Mannequins` (armas e LevelPrototyping foram removidos em 2026-10-29).

## Livros e estantes
- As estantes são instâncias de `BP_BookShelf_01` (só o móvel e a plaquinha). O gênero vem do material da placa (`MI_Bookshelf_Label_<Genero>`).
- Cada estante tem 7 prateleiras. Em geral **2 têm livros soltos** (`SM_Book_XX`, um ator por livro) e **5 são fileiras fundidas** (`SM_BookStack_XX`, um modelo só de cerca de 80 cm). As fileiras fundidas não dá para separar.
- No total são 883 livros soltos e 108 fileiras fundidas. As capas vêm todas de uma única textura (`MI_BookCoversCC0`), então os títulos se repetem ("Lost Souls", "Colorblind", "Diary of Ms. Rose", "The Attic"...).

### Estantes por gênero
- **Regra: só estantes com `internalMeshType == 1` (prateleira de madeira reta) recebem livros.** O tipo 2 (arcos de arame tipo adega: S3, S27) e o tipo 3 (pegboard com ganchos: S5, S6, S41) ficam só com tintas/produtos, porque livros ali ficam estranhos. As ilhas (corpo 02: S, S13, S37–S40) e as de tintas S2, S34, S35 também ficaram como cenário.
- **Layout (2026-10-27).** 24 estantes de livro (1 corpo 01, tipo 1):

  **Revisado em 2026-10-31** (59 títulos nas estantes; lista completa e genero de cada um na `DT_Books` e em [BOOK_COVERS.md](BOOK_COVERS.md)). O gênero Dictionaries deixou de existir (nenhum dicionário); as duas estantes viraram **Magazines** (26, térreo) e **Guides** (19, mezanino).

  **Regra (2026-11-21, pedido do usuário): um gênero fica todo junto, em estantes vizinhas e num andar só.** Antes Novels, Sci-Fi, Fantasy, Science, History e Economy tinham estantes nos dois andares, e o jogador decorava um andar. Agora Novels (o mais pedido) fica embaixo e o resto em cima, o que obriga a subir. Só separe um gênero se ele não couber nas estantes vizinhas.

  **Geografia das estantes de livro:** térreo, parede sul (de oeste para leste) 28, 29, 30 · vão · 31, 4; térreo, parede norte 33 (sozinha); térreo, parede oeste 26. No mezanino, a parede oeste (de norte para sul 10, 9, 7, 8, 11), a quina 12 (sem livros) e a parede sul (de oeste para leste 14 … 24) formam uma fileira contínua de 16; a 36 fica sozinha na parede norte.

  | Gênero | Estantes (rótulo `BP_BookShelfsN`), em sequência | Títulos |
  |---|---|---|
  | Novels | 28, 29, 30, 31, 4 (térreo, parede sul) | 18: os 3 originais, Classic Poems, Lost Souls e 13 novos (Peeping Tim, Pilot Dreams, The Attic...) |
  | Biography | 33 (térreo, parede norte) | 4: Diary of Ms. Rose (02, 07), Cats and Their Humans, Runaway |
  | **Magazines** | 26 (térreo, parede oeste) | 10 revistas em inglês (~100 exemplares, são finas) |
  | Science | 10, 9, 7, 8 (mezanino, parede oeste) | 6: Theoretical Calculus, Analytic Geometry, Chrysanthemums, Weather, Symmetry, La culture de la framboise |
  | History | 11, 14 (quina do mezanino) | 3: Cities, The Illusion of Democracy, Colorblind |
  | Sci-Fi | 15, 16, 17, 18 (mezanino, parede sul) | 5: First Contact, Space Walk, The Fourth Target, Saturn Recoiling, Mars |
  | **Guides** | 19 (mezanino, parede sul) | 6: Book Covers Guide, Open Office Design, Data Structures, D## For Beginners, Hunting Techniques, Fuerteventura Travel Guide |
  | Fantasy | 20, 21, 22, 23, 24 (mezanino, parede sul) | 5: Treasure of Al-Saban, The Jester Vampire, Skyland Tales, Skyland Story, Final Light |
  | Economy | 36 (mezanino, parede norte) | 2: Don't Bother, Leading from the Back of the Line |

  **Estantes "usadas" (2026-11-21, pedido do usuário):** todas as 24 estantes foram refeitas com **`Tools/shelf_organic.py`** (o `shelf_populate.py` ficou como histórico). Cada gênero é uma sequência só, na ordem de leitura de quem olha de frente (estante por estante, da esquerda para a direita; prateleira de cima para baixo; e cada prateleira da esquerda para a direita, que é o **x local positivo → negativo**). Cada título fica num trecho só, com cota recalculada a cada troca, então o jogador tem que ir até a estante daquele título. Por cima disso, o "uso":
  - cada prateleira tem preenchimento sorteado (10 % cheia, senão de 8 a 60 %; no térreo ×0,85), começando num ponto sorteado;
  - buracos de 4 a 10 cm;
  - 30 % dos livros um pouco para fora ou para dentro e girados ±1,5°;
  - livros perdidos: 2,5 % de outro gênero e 2 % de outro título do mesmo gênero;
  - tombados (pitch ±14–28°) com o topo encostado na face do vizinho;
  - em 1/3 das prateleiras, uma pilha deitada (pitch −90) de 2 a 5 livros tortos (yaw ±9°, ±1,5 cm), com 30 % de outros gêneros;
  - revistas com escala 0,9 e `ExtraShrink` 0,1.

  Total: ~1.860 livros, e todo título tem 10 ou mais exemplares. Os parâmetros ficam no topo do script, que é determinístico (`SEED`). Os livros tombados e as pilhas não se refazem ao guardar: ao ser guardado, o livro volta em pé.

  Não colocados em nenhuma estante: `SM_Book_06` (The Last Borrower, livro estranho) e `SM_Book_31` (Fluffy Doggo).

  **As estantes 26 e 19 são instâncias do `BP_BookShelf_Library`** (`/Game/Library/Blueprints`, filho do `BP_BookShelf_01` da Fab). O `boolshelf_Label_MaterialType` do original só tem 8 placas e **não é editável na instância** (e mexer em `OverrideMaterials` do componente é desfeito pelo construction script); o filho tem 11 entradas, com `[9]` = `MI_Bookshelf_Label_Magazines` e `[10]` = `MI_Bookshelf_Label_Guides` (`/Game/Library/Materials/Labels`). As duas placas usam a textura `T_Labels_New` (4096², fundo escuro + as palavras no mesmo lugar em que "SCI-FI" e "DICTIONARIES" ficam no atlas, porque as MIs foram copiadas das placas Sci-Fi e Dictionaries com os mesmos `Offset U/V`). Para outra placa nova: escreva a palavra nessa textura na posição de uma palavra existente, duplique a MI correspondente e acrescente no array do filho (para redimensionar o array pelo MCP, mande primeiro o array com `'None'` extras e depois com as referências).
- **Altura da placa no térreo (2026-10-30):** a placa é parte do componente `Bookshelf_Label` (malha `SM_Bookshelf_01_Label`, a tábua de cima com a placa preta no centro, 44 cm de altura, origem a Z 270 do pé). No térreo o pé está em Z 10, então a tábua vai de Z 280 a 324 e os 14 cm de cima ficam dentro do piso do mezanino (Z ≥ 310): a placa parecia colada no teto. Nas 8 estantes do térreo com placa (`BP_BookShelfs_C_3/25/27/28/30/32/33/36`) o `Bookshelf_Label` foi descido para **RelativeLocation Z 263** (7 cm), por instância, via `ObjectTools.set_properties` com `{"RelativeLocation":"(X=0.0,Y=-7.0,Z=263.0)"}`; o ajuste sobrevive ao construction script. ⚠️ **O `Booshelf_Internal` (prateleiras de dentro) é filho do `Bookshelf_Label`**: descer a tábua desce as prateleiras e os livros (atores separados) ficam flutuando. Por isso, nessas mesmas 8 estantes, o `Booshelf_Internal` foi para **RelativeLocation Z -263** (era -270), que devolve as prateleiras à altura original (Z do pé). Qualquer mudança no `Bookshelf_Label` pede a compensação inversa no `Booshelf_Internal`. As do mezanino (Z 270) ficam como estão. O BP é do pacote Stationer (não editar): por isso o ajuste é por instância. **2026-11-01:** a estante 26 (Magazines, `BP_BookShelf_Library_C_0`, pé em Z 10) recebeu o mesmo ajuste (Label Z 263, Internal Z -263); a 19 (Guides) fica no mezanino e não precisa.
- **Placa:** o BP `BP_BookShelfs` monta a placa pelas variáveis `bookshelf_LabelType` (1 = com placa) e `bookshelf_LabelMaterial` (índice em `boolshelf_Label_MaterialType`: 1 Biography, 2 Dictionaries, 3 Economy, 4 Fantasy, 5 History, 6 Novels, 7 Sci-Fi, 8 Science). Mudar o material direto no componente não funciona (o construction script refaz).
- **Geometria (espaço local da estante):** prateleiras em z relativo 20, 60, 95, 130, 165, 200 e 235; frente dos livros em y local -16,6 (livro com o mesmo yaw da estante); largura útil x de -66 a +66 (o interior vai a ±69,6, e o layout antigo da History passava disso, por isso os livros atravessavam a lateral). Livros têm 17–20 cm de profundidade e até 29 cm de altura.
- **Povoamento:** blocos de 3–6 exemplares iguais (2–3 nas prateleiras de cima), enchimento de 60/65/65/50/25/12/8% da largura nas 7 prateleiras (escala 0,5 no térreo), resto livre para devolução. Script: `Tools/shelf_populate.py`. Cada livro é `Book_<Genero>_S<n>_R<z>_NN` (pasta `Gameplay/Books`) e cada zona `Zone_<Genero>_S<n>_R<z>` (pasta `Gameplay/PlaceZones`).
- Nas estantes do térreo, as tintas (`PaintContainer`, até 192 por estante) e seus grupos foram apagados.

### Estante de teste: History (`BP_BookShelfs10`) — *histórico, refeita no layout acima*
- Parede oeste do mezanino, logo no topo da escada. Vai de X -730 a -687, Y de 279 a 429, Z de 314 a 644, com a frente virada para +X.
- O fundo das 7 prateleiras fica em Z **350, 390, 425, 460, 495, 530 e 565**. Os livros vão de Y 281 a 423, a frente fica em x = -693,4 e a rotação é yaw 90.
- **Só tem livros unitários (`BP_Book`):**
  - **Z 460 e 495:** são os 25 livros originais (`Book_History_01..25`). Faltam 13, que foram removidos, e isso deixa espaços.
  - **Z 350, 390, 425, 530 e 565:** são 113 livros gerados por script (`Book_History_R<z>_NN`), com malhas `SM_Book_01..29` sorteadas e encostados da esquerda. Cada prateleira tem cerca de 20% livre no fim (y de ~397 a 423).
  - As fileiras fundidas (`BookStack_106/107/110/111/112`) foram **apagadas**.
- Para o jogador ficar de frente para ela: posição (-600, 338, 430), yaw 180, pitch -10.

### Áreas de colocação: `BP_PlaceZone` (pasta `Gameplay/PlaceZones`)
- **Componentes:**
  - `Area` (BoxComponent, raiz): perfil **`PlaceZone`**, que é só Query, tem ObjectType `PlaceZone` = `ECC_GameTraceChannel1` = **`ObjectTypeQuery7`** e ignora todos os canais.
  - `Highlight` (cubo com `MI_PlaceHighlight_Zone`): sem colisão e invisível por padrão.
- **Variáveis:**
  - `ZoneType`: 0 = estante, 1 = balcão.
  - **`Extent`:** meio-tamanho da caixa, **editável por instância**. O construction script aplica esse valor no BoxExtent e na escala do Highlight. Não mude o BoxExtent direto no componente, porque ele volta ao padrão.
  - `SlotOffsets`: [0, ±1.5, ±3, ±4.5, ±6].
- **`GetPlacement(HitLocation, Book) → (Placement, Valid)`:**
  - **Estante:** em espaço local, X é a fileira, Y negativo é a frente e Z negativo é o fundo. O livro é colocado em pé, com a rotação da zona, e o pivô vai na linha frente-baixo. A busca usa `BoxOverlapActorsWithOrientation` (BP_Book, PhysicsBody) nos SlotOffsets.
  - **Balcão (um livro):** o livro vai deitado com a **capa para cima**: pitch **-90** combinado com a rotação da zona, com o topo do livro apontando para +X da zona, ou seja, para longe do atendente. O centro fica limitado à área, com margem de max(meia profundidade, meia altura) + 1. Um `LineTraceByChannel` (Visibility) de cima para baixo acha o tampo **ou o livro de cima**, e o livro empilha ali. Fica **sem física**.
- **`GetCounterStack(HitLocation, Books[]) → (Placements[], StackCenter, StackHalfSize, Valid)`:** calcula a pilha inteira para o balcão. Usa o mesmo raio vertical para achar a superfície e empilha `Books[0]` embaixo, somando `2*HalfSize.x` de cada livro (variável local `Acc`). Devolve também a caixa da pilha, para o fantasma.
- **Orientação do livro:** a **capa é a face -X local**, a lombada é -Y (o pivô fica na frente-baixo, do lado da lombada) e o topo é +Z.
- `SetHighlight(On)`.
- **`GetBooksInZone() → Books (Array Actor)`:** `BoxOverlapActorsWithOrientation` no centro da zona, com caixa `Extent + (2, 2, 30)` (para pegar pilhas), `[PhysicsBody]` e classe BP_Book. Livros na mão ou em movimento estão sem colisão, então só entram os que estão parados na zona. Quem usa é o `BP_Customer` para ler o balcão.
- **Zonas na cena:**
  - `Zone_History_R350 … R565`: 7 zonas, centro (-702,36, 352, z+15), yaw 90, Extent (72, 9, 15).
  - `Zone_Counter`: centro (-505, 154, 140.4), yaw 0, Extent (31, 54, 6) (Y de 100 a 208). Cobre o tampo inteiro do `CheckoutBlock_2` em X. Se a zona for estreita, a mira de quem está atrás do balcão passa por baixo dela. Termina em Y 208 para a pilha de livros não bater no computador (Y 214…292). A `BookStack_121` foi apagada.
- `BP_PlaceGhost`: cubo com `MI_PlaceHighlight_Ghost` e sem colisão. O personagem cria um no BeginPlay e o posiciona e escala no lugar exato onde o livro vai ficar.
- **Materiais** (`/Game/Library/Materials/`): `M_PlaceHighlight` (Unlit Translucent, parâmetros `Color` e `Opacity`) e duas instâncias, `MI_PlaceHighlight_Zone` (0,12) e `MI_PlaceHighlight_Ghost` (0,45).

### `BP_Book` (`/Game/Library/Blueprints/BP_Book`)
- O componente raiz é `Mesh` (StaticMeshComponent, Movable, `bCanEverAffectNavigation = false`). Para trocar a malha, mude `StaticMesh` no componente da instância.
- **Colisão:** perfil `PhysicsActor`, ou seja, ObjectType **PhysicsBody**. Os livros novos herdam isso do template, mas os antigos guardam a própria cópia e precisaram receber a mudança um por um.
- **BeginPlay:**
  - `SetCollisionResponseToChannel(Pawn, Ignore)`: o livro ignora o jogador. Sem isso, ao soltar, o livro nasce dentro da cápsula, é ejetado e atravessa o piso.
  - `SetUseCCD(true)`.
- **Tick (desempenho, 2026-10-27):** com ~1.700 livros, o tick de Blueprint de cada um pesava à toa. O CDO agora tem `bStartWithTickEnabled = false`. `PickUp` e `PlaceAt` ligam o tick (`SetActorTickEnabled true`), e o ramo "nem State 1 nem 2" do `EventTick` chama `SleepIfIdle`, que desliga o tick no State 0. Os livros já colocados no mapa guardam `bStartWithTickEnabled = true` na instância: fazem 1 tick e dormem. **Se criar outra função que ponha um livro em State 1 ou 2, ligue o tick nela.**
- **State:**
  - 0: parado (estante ou balcão), sem física e com colisão.
  - 1: na mão.
  - 2: indo para o lugar.
  - 3: com física (solto).
- **Funções:**
  - `PickUp(Index, StackZ)`: desliga a física e a colisão, guarda o `HeldIndex` e o `HoldStackZ` (a altura da base deste livro na pilha da mão) e passa para State 1.
  - `Drop()`: liga a colisão e a física, zera as velocidades e passa para State 3.
  - `PlaceAt(Target, PhysicsOnArrive)`: guarda o `TargetTransform` e passa para State 2. Hoje sempre recebe `false`.
  - `GetBookExtents() → (Center, HalfSize)`: vem do bounding box da malha, no espaço local do livro.
  - **`GetTopBook() → Top`** (2026-10-29): devolve o livro que está **imediatamente em cima** deste (um `SphereTraceForObjects` de 0,5 cm de raio, 1 a 2 cm acima do topo do bounding box (2026-11-01: era 1,5 a 8 cm, o que fazia o E subir de prateleira, pois o vão até os livros da prateleira de cima é de 3 a 8 cm em 652 dos 1.734 livros; pilhas reais encostam), `ObjectTypeQuery4`), ou o próprio livro se não houver nada. Os livros empilhados no balcão não têm física, então pegar o de baixo deixava os de cima flutuando. O `BP_LibraryCharacter.TraceBook` encadeia **4 chamadas** de `GetTopBook` depois do cast, então o E sempre pega o livro do topo da pilha (sem recursão: o BP não enxerga o próprio tipo ao escrever o DSL).
- **Catálogo (título, autor, gênero e sinopse):** `/Game/Library/Data/Tables/DT_Books` (struct `S_BookInfo`). O nome da linha é o **nome da malha** (`SM_Book_07`).
  - `GetBookInfo() → (Title, Author, Known)` lê `GetObjectName(Mesh.StaticMesh)` nos mapas.
  - Os títulos foram transcritos das lombadas na estante. Os autores vêm da lombada quando dá para ler; os outros são inventados.
  - `SM_Book_06` (lombada escura, sem título) fica **fora** do catálogo de propósito e nunca é pedida.
  - Plano B: não dá para criar struct/DataTable pelo MCP (não há tool para UserDefinedStruct). As variáveis antigas `BookTitle`/`Genre` existem, mas não são usadas.

  | Malha | Título | Autor |
  |---|---|---|
  | 01 | A Universal Guide to Creating Book Covers | Bernhard B. Painter |
  | 02, 07 | Diary of Ms. Rose | Eleanor Whitby* |
  | 03 | L'homme qui vivait au loin | Beaujolie |
  | 04 | Summer's End | Arthur Heinlein |
  | 05 | Classic Poems of the 18th Century, Volume I | J. A. Brown |
  | 08 | Open Office Design | Johnny Matthews |
  | 09 | Lost Souls | Gregg Tielms |
  | 10 | Colorblind | Kevin Reich |
  | 11 | Cities | Hanna Lindqvist* |
  | 12 | Chrysanthemums | Xiaobing Zhao |
  | 13 | Theoretical Calculus | Dr. Albert Faraday |
  | 14 | Data Structures and Programming | John M. Matthews |
  | 15 | First Contact | Patric J. Picard |
  | 17 | Analytic Geometry | Dr. C. Marie Mathews |
  | 20 | The Illusion of Democracy | Thomas Varga* |
  | 21 | Treasures of Al-Saban | Samira Haddad* |
  | 22 | Space Walk | Alex Leonov |
  | 26 | The Lake Murders | Ingrid Holm* |
  | 29 | Cats and Their Humans | Freya Malcolm |

  \* autor inventado. Para adicionar uma malha nova, acrescente uma linha na `DT_Books`.
- **Revisão de 2026-10-27:** títulos e autores conferidos nas lombadas dentro do jogo. Corrigidos: `SM_Book_05` ("Classic Poems of the 18th Century, Volume I", J. A. Brown) e `SM_Book_01` (Bernhard **B.** Painter). Dúvida que ficou: o autor de `SM_Book_14` na lombada parece "John **W.** Matthews" (catálogo: "John M. Matthews"); a lombada é pequena demais para ter certeza.
- **Gênero:** coluna `genre` da `DT_Books` (nome da placa: Fantasy, Sci-Fi...). `BP_LibrarySystem.GenreOf(Title) → Genre` é a função única usada pela UI (LIVROS: detalhe e linhas; CLIENTES: histórico; DEVOLUÇÃO: linhas e itens) e pelo papel do pedido (`BP_Customer.BuildListText`: "- Título  (Autor · Gênero)"). Ao criar um título novo, preencha a coluna `genre` da linha.
- **Preview:** `WBP_LibrarySystem.PreviewTitle` pega a malha do **primeiro** `BP_Book` com o título (para na primeira cópia: com ~100 cópias por título, sem isso eram ~100 `CaptureScene` por clique).
- **Histórico inicial (seed):** `BP_LibrarySystem.SeedHistory()` roda no `BeginPlay` e lê a `/Game/Library/Data/Tables/DT_SeedLoans` (struct `S_LoanRecord`; colunas `no`, `doc`, `title`, `returned` = já devolvido; `book` fica vazio; 11 linhas `Seed01`…`Seed11`; `LoanCount` = maior `no`, 5). Para cada linha acha **uma cópia real** do título na estante (State 0): se em aberto, `Stash` (some da estante, o estoque desce); se devolvido, a cópia fica na estante. Quem tem livro em aberto: Helena (Lost Souls, Treasures of Al-Saban), Tomás (Colorblind), Clara (Classic Poems), Otávio (Space Walk, First Contact, The Lake Murders), Joaquim (Summer's End). Devolvidos: Theoretical Calculus, Cities, Diary of Ms. Rose. Os títulos do seed precisam bater **exatamente** com `BookTitles`.
- **Pose na mão:** é uma **pilha deitada, com a capa para cima e sempre horizontal no mundo**.
  - A base fica em `câmera + fwd*HoldForward(40) + right*HoldRight(14) + up*HoldUp(-22)`.
  - A rotação é `CombineRotators((pitch -90, yaw HoldYaw 10 + HeldIndex*HoldStackYaw 6), (0, yawDaCâmera, 0))`.
  - O centro do livro fica em `base + Z*(HoldStackZ + meia espessura)`, e o pivô é `centro - RotateVector(Center, rot)`.

### Input (Enhanced Input, `/Game/Library/Input/`)
- `IMC_Library` é adicionado no BeginPlay do personagem com prioridade 1, por cima do `IMC_Default` do template (Move/Look/Jump, que não alteramos).

  | Action | Teclado/mouse | Controle | Evento → função |
  |---|---|---|---|
  | `IA_Interact` | E | Gamepad_FaceButton_Left (X/□) | Started → `Interact` |
  | `IA_Crouch` | C | Gamepad_FaceButton_Right (B/○) | Started → `ToggleCrouch` |
  | `IA_Zoom` | RightMouseButton | Gamepad_LeftTrigger | Started → `SetZoom(true)`, Completed → `SetZoom(false)` |

- O antigo nó de tecla E crua foi **removido**.

### Agachar e zoom
- **Agachar (alternar):** `ToggleCrouch` chama Crouch ou UnCrouch.
  - No CharMoveComp: `NavAgentProps.bCanCrouch = true`, `MaxWalkSpeedCrouched = 110` e `CrouchedHalfHeight = 45`.
  - ⚠️ O Crouch nativo **não** baixa a câmera, porque o Unreal reposiciona a malha para manter os pés no chão e a câmera está presa na `FirstPersonMesh`. Por isso, o `UpdateCameraEffects` baixa a **`FirstPersonMesh` inteira** (`SetRelativeLocation(0, 0, CrouchCamOffset)`). O `CrouchCamOffset` vai suavemente até `-CrouchCamDrop` (50) quando agachado, com FInterpTo e velocidade 8.
  - Mexer no RelativeLocation da câmera não funciona, porque ela está num socket da cabeça e o offset é ignorado.
  - ℹ️ Em 2026-10-27 tentamos a animação `MM_CrouchWalk`, mas foi **revertida** (ficou feia em jogo, veja o ROADMAP). O agachar segue como descrito aqui.
  - ⚠️ **Problema conhecido:** como a malha inteira desce, **os pés do corpo atravessam o chão** quando o jogador agacha e olha para baixo. Não existe animação de agachar no projeto (só `IA_Crouch` tem "Crouch" no nome). **Decisão do usuário:** manter o corpo visível e, numa próxima etapa, importar uma animação de agachar (Fab/Mixamo) e ligá-la ao Animation Blueprint da `FirstPersonMesh`. Com a animação, a malha **não** precisa mais descer: a câmera, presa na cabeça, desce junto com a pose. Nesse momento, remova o `SetRelativeLocation` da FirstPersonMesh no `UpdateCameraEffects`.
- **Zoom (segurar):** com `bIsZooming`, o `CurrentFOV` vai suavemente de `DefaultFOV` 90 para `ZoomFOV` 50 (`ZoomSpeed` 10), e o `UpdateCameraEffects` aplica isso com `Camera.SetFieldOfView`.
- **Tick do personagem:** Sequence → `UpdatePlacementPreview` e `UpdateCameraEffects(Delta)`.

### Interação no `BP_LibraryCharacter`
- **Variáveis:** `HeldBooks` (array de BP_Book), `MaxHeld` 3, `InteractDistance` 250, `Ghost`, `CurrentZone`, `PrevZone`, `CurrentPlacement`, `bPlacementValid`, `RequestWidget` e `SystemWidget`.
- `TraceBook()`: SphereTraceForObjects com raio 5 e `[ObjectTypeQuery4]`, depois cast para BP_Book.
- `TraceZone()`: SphereTraceForObjects com raio 2 e `[ObjectTypeQuery7]`, depois cast para BP_PlaceZone. Devolve Zone, HitLoc e Found.
- **`UpdatePlacementPreview()`, a cada Tick:**
  - Se carrega livros, não está mirando num livro e há uma zona na mira: chama `GetPlacement` para o livro de cima, acende a zona e posiciona o fantasma.
  - Caso contrário, esconde o fantasma e apaga a zona.
- **No preview, quando a zona é o balcão (ZoneType 1):** chama `GetCounterStack(HitLoc, HeldBooks)`, guarda `CurrentStack` e o fantasma vira a caixa da **pilha inteira**. Na estante, o fantasma continua sendo só o livro de cima.
- **Tecla E → `OnInteractPressed()`** (é o que o `IA_Interact` Started chama):
  - **Prioridade:** se `TraceBook` acha um livro **ou** `bPlacementValid` está ligado (mirando numa área válida com livros na mão), o E vai direto para o `Interact()` dos livros.
  - Só depois disso ele procura cliente. O motivo: com o NPC colado no balcão, o raio de 2,5 m passava pelo tampo e acertava o NPC atrás dele, então o livro nunca era colocado.
  - Para falar com o cliente, mire no **rosto** dele (acima do tampo).
  - `TraceCustomer()`: SphereTraceForObjects com raio 10, `[ObjectTypeQuery5 = Vehicle]` (o tipo da cápsula dos clientes) e `InteractDistance`, depois cast para BP_Customer. O próprio jogador é ignorado (IgnoreSelf).
  - Se achou um cliente: `HandleCustomer(c)` chama `c.Interact()`, e o resultado decide o que fazer: 1 → `ShowRequest(Msg)`, 3 → `HideRequest()`, 0 → nada. O caso 2 → `SetRequestStatus(Msg)` continua no código, mas o cliente não usa mais (o `StatusText` do papel fica vazio).
  - Se não achou cliente: `TraceTerminal()` (SphereTraceForObjects com raio 5, `[ObjectTypeQuery2 = WorldDynamic]` e `InteractDistance`, depois cast para `BP_LibrarySystem`). Se achou, chama **`OpenSystem(sys)`**:
    - Cria um `WBP_LibrarySystem` novo, chama `Open(sys)`, `AddToViewport` (ZOrder 5), `SetInputModeUIOnly` e mostra o cursor.
    - Se o papel está aberto, ele é re-adicionado com ZOrder 10, por cima da tela.
    - O estado não se perde ao recriar o widget, porque fica no rascunho do sistema.
  - Se não achou nada: chama o `Interact()` dos livros, descrito abaixo e sem mudanças.
- **Pedido = bilhete + carteirinha, `WBP_RequestList`** (`/Game/Library/UI/`, refeito em 2026-12-17; árvore montada por `Tools/ui_request_paper_mcp.py`, um script do `execute_tool_script`):
  - `Desk` (VerticalBox ancorado à esquerda, x 36, 45% da altura) com dois papéis tortos de leve e com sombra:
    - **Bilhete** (`Note`, post-it amarelo a −2°, fita adesiva `Tape`): escrito à mão em **Caveat**. Mostra `NoteHead` ("Quero levar:" ou "Vim devolver:"), `NoteText` (um título por linha, com o autor recuado embaixo) e `StatusText`.
    - **Documento** (`Card`, a +1,6°): datilografado em **Courier Prime**, com `CardName` (em maiúsculas), `CardDoc` e `CardExtra`. Quem está no cadastro (`BP_LibrarySystem.FindDocIndex` ≥ 0) mostra a **carteira de leitor** (`StyleLib`: creme, faixa verde "LANTERN & LETTERS · CARTEIRA DE LEITOR", "LEITOR DESDE" e carimbo roxo "L & L ACERVO"). Quem não está mostra o **RG** (`StyleRG`: verde-claro, "CARTEIRA DE IDENTIDADE", "REGISTRO GERAL", "DATA DE EXPEDIÇÃO", sem carimbo). A data sai dos dígitos do documento (`SinceText`: mês = dígitos 7–8 mod 12, ano = 1984 + 2º dígito).
  - **`SetList(NewText)`** continua recebendo o texto do `BP_Customer.BuildListText` (`MODO` / `Nome: X` / `Documento: Y` / linha vazia / `- Título  (Autor)`). Ele guarda o texto em `ListText`, que fica **oculto** mas é lido pelo sistema (`WBP_LibrarySystem.Open`), quebra o texto em `Lines` e chama `FillNote` e `FillCard`. Se mudar o formato do `BuildListText`, ajuste os dois.
  - `SetStatus(NewText)` não mudou.
  - Fontes em `/Game/Library/UI/Fonts` (`F_Caveat`, `F_CourierPrime`; OFL, arquivos em `Tools/fonts/`, importadas por `Tools/ui_fonts_import.py`).
  - O cadastro só passa se nome e documento baterem com os do cliente do balcão (`RegisterUser`), então o jogador precisa copiar do documento.
  - **Teste:** `/Game/Library/Debug/BP_RequestPaperTest`. Ponha um ator na cena, rode o Play e tire o ator no fim. 1 s depois do Play ele mostra o pedido da Helena (carteirinha); a cada `SwapSeconds` (8 s) troca para a devolução do Marcos (RG) e volta (`Swap`). Um cliente de verdade substitui o papel quando você fala com ele.
  - O personagem guarda o widget em `RequestWidget`. `ShowRequest` cria o widget na primeira vez (Sequence + IsValid), chama SetList e limpa o status. `HideRequest` faz RemoveFromParent e zera a variável.
- **`Interact()` (livros):**
  - Mirando num livro e com menos de 3 na mão: **pega**. Soma a espessura dos livros já na mão (variável local `StackSum`), chama `PickUp(n, StackSum)` e adiciona o livro ao array.
  - Com livros na mão e preview válido no **balcão**: coloca **todos** (`PlaceAt(HeldBooks[i], CurrentStack[i])`) e depois faz `Clear`. O loop fica no then_0 de um Sequence e o Clear no then_1.
  - Com livros na mão e preview válido na **estante**: coloca o de cima.
  - Com livros na mão e fora de uma zona: **solta** o de cima (`Drop`). Nos dois últimos casos, remove o último do array.
  - Mirando num livro com 3 na mão: não faz nada.
- **Por que não usar Visibility:** a colisão simples de `BP_BookShelf_01` cobre a frente dos livros, então um raio de Visibility acerta a estante. O raio por objetos ignora estantes e paredes. Por isso ele também atravessa paredes, mas o alcance é de só 2,5 m.
- **Por que esfera:** um livro tem cerca de 4 cm de largura, e um raio fino passa pelos espaços entre eles.
- **Mira:** `/Game/Library/UI/WBP_Crosshair`, um ponto branco de 6 px com 75% de opacidade, centralizado. O BeginPlay do personagem faz CreateWidget e AddToViewport. O BP_FirstPersonCharacter não tem BeginPlay próprio; o mapping de input fica no PlayerController, então é seguro sobrescrever.

## Pastas do Outliner
`Blockout` (pisos e paredes), `Props`, `Pipes`, `HangingLights`, `Lights`, `Cinematic/Cameras`
(as CineCameras originais), `Cinematic` (Sequence_01) e `Gameplay`.
Muitos props estão soltos, fora de pastas, e agrupados em GroupActors.

## Outros mapas do pacote (só referência)
- `/Game/Stationer/Levels/L_Stationer`: a original. Não editar.
- `L_Stationer_Overview` e `L_Lighting`: mapas de demonstração do pacote.

## Porta que abre e lado de fora (2026-11-23, em andamento)
- **`ShopDoor` (`BP_ShopDoor`, `Gameplay/Door`)** no mesmo transform da parede `WallwDoor01` (`StaticMeshActor_157`: (1038,4; 288; 10), yaw 90, escala X 0,9246). A folha **não** foi separada do asset: a parede usa `MI_DoorWall_*` (override só na instância) e o `Leaf` do BP usa `MI_DoorLeaf_*`. Os dois são filhos de `M_DoorCut_Main`/`M_DoorCut_Glass` (`/Game/Library/Materials/Door/`, cópias dos mestres do Stationer com recorte por caixa em espaço local: `CutMin` (−134,7; −15; −5), `CutMax` (−39,7; 15; 200), `CutInvert` 1 na parede e 0 na folha).
  - Folha: Y 164…251, Z 10…210. Dobradiça no lado de Y menor (`Hinge` em (−124,5; 3; 0) no espaço do ator), maçaneta perto de Y 248. **Abre para dentro**; a 95° o vão fica livre de Y 170 a 249 (raios).
  - Colisão: a parede da instância está com `NoCollision`; o BP tem `WallColA/WallColB/WallColTop` (caixas fixas em volta do vão) e `LeafBox`, que gira com a folha e não afeta a navegação.
  - A placa `OpenAndCloseSign` (`StaticMeshActor_5832`, agora Movable) se prende à folha no BeginPlay (`SignActor`). A `StoreSign` fica na bandeira fixa.
  - A persiana `WindowBlind_01` foi estreitada (escala X 0,936, Y 256…414) para não passar na frente da porta.
  - Funções: `OpenTo(Deg, Speed)`, `Close`, `PlayBell`, `TryOpen → Reached` (som de trancada, tranco da folha, contador de 6–10 tentativas que zera com 20 s parado), `ResetTries`, `HandleWorld(Inside) → Loc` (maçaneta: `HandleRel` (84,5; 6; 108) dentro, `HandleOut` (84,5; −26; 108) fora, no espaço do `Hinge`), `IsOpen` (> 30°). `PreviewAngle` (instância) gira a folha com a cena parada.
  - Sons: `AudioComponent`s `Bell`, `OpenSnd`, `CloseSnd`, `LockedSnd` (atenuação por override: cheio até 2 m, some em ~24 m). Assets em `/Game/Library/Audio/Door/`.
- **`OutsideFog` (`BP_OutsideFog`, `Gameplay/Outside`, ator em (1050, 0, 0))**: as janelas ficam só na fachada leste, então basta uma "caixa aberta" na frente dela: `FogFar` (X 1700), `FogNorth/FogSouth` (Y ±1300), `FogTop` (Z 1350), com `M_OutsideFog` (unlit, dois lados, sem sombra) e `Ground` (X 1050…1700) com `M_OutsideGroundFog` (unlit, escuro junto à fachada e na cor da névoa a 5,5 m, então não há linha de horizonte). `BlockEast/North/South` deixam andar só até X ≈ 1210, Y −50…450 lá fora. `SetNight(A)` muda o parâmetro `Night` (cinza-claro de dia, quase preto à noite); o `BP_GameClock.ApplyOutside` (chamado no começo do `ApplyNight`) passa a noite de 17:00 a 19:00. `PreviewNight` (instância) mostra a noite com a cena parada. O `LocalFog` do BP não mudou nada visível nas fotos (fica para conferir em jogo). `M_OutsideGround` (lit) ficou sem uso.
- ⚠️ **Depois de mudar componentes de um BP que já está na cena, recoloque o ator:** a instância antiga não pega os novos valores de colisão nem os componentes novos (aconteceu com a porta e com a névoa). E `RelativeRotation` de componente na instância não é gravado por `set_properties`: use uma variável + Construction Script.

### Cliente abre a porta com a mão (2026-11-23, etapa 3; testado no PIE, falta o teste do usuário)
- **`NPC_Spawn` agora fica lá fora, em (1300, 207, 20).** O cliente nasce e some ali (o spawner usa o mesmo ponto como `DoorPoint`). A barreira `BlockEast` da névoa começa em X 1340, e o `NavMeshBounds` vai até X 1350. O `Ground` da névoa começa em X 1020, por baixo da soleira: a parede da porta ficou sem colisão e, sem esse chão, havia um buraco de 22 cm.
- **O NavMesh não atravessa a porta** (fica uma ilha dentro e outra fora; a borda de dentro termina reta, ~60 cm antes da fachada). Não insista: a travessia é feita por script. Dois `NavModifierVolume` nulos dos lados do vão pioraram (o vão fechou de vez) e foram apagados. As caixas `WallColA/B/Top` do `BP_ShopDoor` não afetam a navegação.
- **Fases no `BP_Customer` (`DoorPh`, chamadas pelo `DoorTick` no começo do `UpdateWalk`; com `DoorPh` ≠ 0 a caminhada normal pausa):**
  - **0 `DoorCheck`:** perto da porta e indo para o outro lado (entrando: X 1050…1260 com o próximo ponto a oeste; saindo: X 880…1010 com o próximo ponto a leste) → `StopMovement`, `DoorIn`, fase 4.
  - **4 `DoorApproach`:** `AddMovementInput` até o ponto de alcance: **entrando (1105, 228)** (~55 cm da maçaneta de fora), **saindo (958, 268)** (~67 cm da maçaneta de dentro e 125 cm da dobradiça, fora do arco da folha). Se a porta já estiver aberta (> 30°), só `Hold` e fase 3.
  - **1 `DoorReach`:** gira para 180°/0°, `DoorA` sobe em 0,35 s; com 1 → `Door.Hold(self)` (abre a 95°; sininho se estava fechada) e fase 2.
  - **2 `DoorPush`:** espera a folha passar de 28° (entrando) ou 45° (saindo).
  - **3 `DoorPass`:** `DoorA` cai em 0,3 s; `AddMovementInput` primeiro até o centro do vão (1038, 210) e depois até (870, 212) ou (1115, 210); passou X 900 (entrando; antes era 975 e a porta fechando batia nele, porque a 975 ele ainda está no arco da folha, 87 cm + 34 de cápsula a partir da dobradiça) ou 1090 (saindo) → `Door.Unhold(self)` (a porta fecha quando ninguém mais segura), `RetryMove` e fase 0.
  - **`DoorAnim`** (todo tick): grava no `MH_ABP_Customer` `DoorHand` = `Door.HandleWorld(lado)`, `DoorElbow` (meio do caminho ombro→mão + 25 cm para a esquerda e 20 para baixo) e `DoorAlpha` = smoothstep(`DoorA`). **Mão esquerda** (a direita leva os livros; a maçaneta fica à esquerda de quem entra e de quem sai).
- **AnimBP:** `MH_ABP_Customer` ganhou um `TwoBoneIK` (`hand_l`, efetuador e cotovelo em espaço de mundo, sem esticar) entre o `ModifyBone_20` e o `ComponentToLocalSpace_0`.
- **Teste:** foto com a mão na maçaneta de fora (entrando) e na de dentro (saindo); ciclo completo de entrar, ser mandado embora (`ForceLeave`), sair e sumir. `BP_ShopDoor.SpeedMul` (instância, padrão 1) deixa a porta lenta para fotografar (0,0001 = parada). Driver: `/Game/Library/Debug/BP_DoorTestDriver` (16 s depois: porta lenta + `ForceLeave` em todos; fica fora da cena).
- **Ajustes depois do 1º teste do usuário (2026-11-24):**
  - **Pé atravessando o chão:** o `CharacterMesh0` do `BP_CustomerMH` subiu de Z −89 para **−85**. Medido com o osso `ball_*` andando (chão em Z 10): antes, a mediana do pé apoiado era ~9 e o mínimo 4; depois, a mediana é 13,8 e o mínimo 8,2. O `BP_Customer` (Manny) continua em −89.
  - **Cliente preso na volta:** o `RecastNavMesh-Default` estava com `AgentRadius` **35** depois do meu Build Paths (o certo é 30, de 2026-11-16). Voltou para 30 e foi reconstruído. Com 35, o cliente saía pela linha Y ≈ 169 e travava em (21, 151), junto aos expositores. ⚠️ O log do build sempre diz "agent radius 35.0" (é o nome da configuração do agente): confira a propriedade `AgentRadius` do ator, não o log.
  - **Teste do usuário:** o `DoorTestDriver_TEMP` (`BP_DoorTestDriver`, pasta `Debug` do Outliner) põe o jogador em (900, 60), olhando para a porta, manda embora quem chega ao balcão (`ForceLeave`) e chama outro cliente 3 s depois que a loja esvazia. O relógio está em `DebugStartMinutes` 990 só para esse teste: **tirar o ator e voltar para 1140 no fim**.
  - **Saída dos clientes:** o `NPC_Exit` foi de (−380, 255) para **(−330, 215)**. O ponto antigo ficava a ~37 cm da lateral da escada; com raio 30 a malha mal chegava lá, e o cliente que ia embora ficava andando no lugar.
- **E na porta (etapa 4, 2026-11-24, testado no PIE):** `BP_LibraryCharacter.OnInteractPressed` ganhou um último caso antes do `Interact`: `TraceDoor` (esfera de 5 cm até `InteractDistance` 250, **ObjectTypeQuery1**: a `LeafBox` usa o perfil `BlockAll`, que força `WorldStatic`) → `TouchDoor(Door)`: com a porta fechada, `Door.TryOpen()` (som de trancada + tranco); quando as tentativas chegam ao sorteio (6–10), chama `Door.Insist()`. O `Insist` hoje só escreve "DOOR insist reached" no log; é o gancho do susto da etapa 5. Teste feito com o driver chamando `OnInteractPressed` a cada 0,4 s (`PressE`).
- **Pendente (pedido do usuário, 2026-11-24):** a caminhada dos clientes ainda parece de pernas abertas demais e escorregando no chão. Ver o ANIMATION_NOTES (blend space `MH_BS_Idle_Walk_Run`, velocidade 150 e `CR_Mannequin_FootIK` desligado).

## Rua e vilarejo (2026-11-27, noite sem supervisão; falta o teste do usuário)
Tudo de fora fica em **dois subníveis sempre carregados** da `L_Library`, montados por scripts idempotentes em `Tools/` (rode no console do editor: `py "<caminho>/Tools/<script>.py"`; cada um apaga os próprios atores pelo prefixo do rótulo e recria):
- **`/Game/Library/Maps/Town/L_Library_Street`** (nosso):
  - `town_street.py` (`ST_`): calçada da livraria X 1048–1349 com topo em **Z 10** (na soleira; placas em Z −11), meio-fio amarelo até X 1364, asfalto X 1364–2164 (Z −11, `MI_Town_Road`), calçada da frente X 2164–2480, chão geral (`MI_Town_Ground`, X 1500–10500) para o estacionamento. A rua corre em Y (norte = +Y), calçadas de Y −3200 a 3200, asfalto de −8000 a 8000.
  - `town_facade.py` (`FC_`): peças feitas no Blender (`Tools/blender/library_facade.py` → `Saved/TownFBX` → `/Game/Library/Meshes/Town`): cornija com dentículos e parapeito (Z 734–902), duas pilastras nas quinas (Y ±450), faixa verde do letreiro (Z 310–367) com **"LANTERN & LETTERS"** em latão (o nome da placa `StoreSign` da porta), toldo verde sobre a vitrine e a porta (Z 242–306, sai 1,1 m). Materiais: `M_Town_Paint` (cor + sujeira por ruído em posição de mundo) e os `MI_Town_*`.
  - `town_props.py` (`PR_`): ~~lanternas de carruagem dos dois lados da porta~~ (removidas em 2026-12-17), 3 holofotes do letreiro, **5 postes de madeira com luminária** (`SM_Electric_Poles_Set_01a` + `SM_Light_Set_NN_61e`, SpotLight 900 cd), caixa de devolução de livros (Blender, X 1105 Y 330), hidrante, banca de jornal, banco, lixeira, placa de rua. **Todas as luzes de fora ficam sempre acesas e sem sombra** (custo). **Exceção (2026-12-17):** as 2 lanternas da porta (`PR_DoorLanternLight_*`, raio 350) e os 3 holofotes do letreiro (`PR_SignLampLight_*`) **fazem sombra**: sem ela atravessavam a parede e acendiam o teto da entrada e o piso e a parede do mezanino junto da janela leste (`Tools/facade_light_fix.py`). Toda luz de fora a menos de ~1 m da fachada precisa de sombra, ou de raio que não alcance o lado de dentro.
  - `town_shops_ue.py` (`NB_`): vizinhos feitos no Blender (`Tools/blender/town_shops.py`): loja fechada de 2 andares ao norte (Y 700–1700, vitrine com compensado) e térreo ao sul (Y −700 a −1800); becos de 2,5 m dos dois lados da livraria com chão, cerca de tábua no fundo (X −100) e caçamba no beco norte.
  - `town_cars.py` (`CAR_`): 3 carros copiados do estacionamento do King Wash, estacionados no meio-fio.
  - `town_wires.py` (`WR_`): 21 fios (`CableActor`, sem sombra) entre os postes de cada lado e 4 postes extras longe (Y ±4700–6600) para os fios sumirem na névoa.
- **`/Game/Library/Maps/Town/L_Town_StripMall`**: cópia do `BUILDING_KingWashStrip` (Meridian 1988, Dekogon) do outro lado da rua, com transform **(3850, 0, 0), yaw 90** (a frente, com estacionamento, olha para a livraria). `town_optimize.py` tirou as 91 luzes internas, 1.008 objetos de dentro da loja, 53 decalques, a sombra de tudo (o relógio move o sol a cada quadro e a sombra é refeita sempre) e o vento da vegetação. Ficaram 7 luzes de fachada da própria loja.
- **Névoa (`BP_OutsideFog`, `Tools/town_fog.py`)**: paredes de névoa (`FogFar/North/South/Top`) a ~55–65 m e até 25 m de altura, `LocalFog` grande (rel (5200,0,0), escala (52,78,30); a borda oeste encosta na fachada), extinção radial 0,45 e de altura 0,5. O `Ground` antigo ficou invisível. Limites de andar lá fora: `BlockEast` em X ~2550 e `BlockNorth/South` em Y ±2400 (dá para andar pela calçada e pela rua). O script também iguala a instância da cena ao BP (a instância guardava valores próprios).
- **Desempenho (RTX 2070 Super, High, vista do balcão para as janelas, `BP_PerfDriver`):** 14,2 ms sem a cidade → **16,5 ms com** (+2,2 ms). O que sobra: sombra do sol nas peças próximas (+0,7), vidros translúcidos do King Wash (+0,55), geometria (+0,3), luzes (+0,2). Para medir sem a cidade é preciso **tirar** os subníveis do mundo (ocultar no editor não vale para o PIE): `townlevels remove` → PIE → `restore` (transform acima).
- **Sky box do Stationer** (foto de cidade grande, no `L_Lighting`): **fora do jogo desde 2026-11-30** (veja "Nível de luz próprio").
- **Entrada (dentro, `Props/Entrance`, `Tools/interior_props.py`):** carrinho de devolução de livros (Blender, madeira `MI_PropsWood_02` do Stationer) em (955, −70), sob a janela ao sul da porta, vazio (livros decorativos confundiriam com os `BP_Book` interativos; pode virar parte da reposição de estoque), e capacho (978, 207) sem colisão. Os dois não mexem na navegação.
- O `VoidMesh` preto na frente da porta é do `ScareDoor_Calcada` e só aparece no editor.



### Bairro (tarde de 2026-11-27, segue o [TOWN_PLAN.md](TOWN_PLAN.md))
- **Casas** (cópias do `BUILDING_House55a` do Meridian 55 Elm Street, subníveis com transform, `Tools/town_houses.py`, enxugadas: sem luzes internas, sem móveis, sem sombra): `L_Town_House_A` (−300, 5750) e `_B` (3500, 5750) na Elm Street, frente para a rua (−Y); `_C` (−310, 2510, yaw 90) na Main Street, ao norte da loja fechada, frente para +X. A casa original: X −901…819, Y −1358…1381, frente para −Y.
- **Trailer** (`L_Town_Trailer`, cópia do `BUILDING_Mobile_Home_14` do 14 Widow Street, frente para −X no original): (−1527, −4050, yaw 180), no terreno cercado ao sul da loja do sul.
- **Cruzamento da Elm Street** (`Tools/town_traffic.py`, `TR_`): rua transversal Y 3300…4100 (X −2400…8000) com faixa dupla, faixa de parada, dois postes com **cabo fixo** (cilindro; o `CableActor` cedia no jogo e deixava os semáforos no ar) e dois semáforos do Blender (`Tools/blender/traffic_light.py`) com a lente âmbar piscando (`M_Town_Glow`: `Color`, `Intensity`, `BlinkSpeed`, `BlinkAmount`).
- **Calçadas** continuam depois do cruzamento (Y 4100…7700) e há **gramado** (`MI_Town_Grass`) sob os lotes das casas. **Asfalto molhado** (`MI_Town_Road`, `Roughness Multi` 0,55) e faixa dupla amarela (`MI_Town_Yellow`).
- **Cercas** (`Tools/town_fences.py`, `FN_`, Fences VOL.4): tapume de tábuas no fundo dos becos (no lugar dos cubos) e cerca baixa nos terrenos vazios ao sul.
- **Névoa:** `LocalFog` escala (52, 110, 60), extinção radial 0,22 / altura 0,35, albedo cinza-azulado; **`EmissiveDay` 0,3** no `BP_OutsideFog` dá o cinza-claro do Silent Hill 2 de dia e some com a noite (`SetNight`).
- **Desempenho (vista do balcão, High):** 14,2 ms sem cidade → 16,5 só com a rua e o King Wash → **17,4 ms** com as 3 casas e o trailer. Próximo passo pelo plano: carregar as casas por distância (só quando o jogador está lá fora).
- **Caixa fechada (2026-11-27, depois do teste do usuário):** o `FogFar` do `BP_OutsideFog` virou um **cubo de dois lados** que envolve a cidade (rel (1450, 0, 1350), escala (132, 184, 29); X −4100…9100, Y ±9200, Z −100…2800); `FogNorth/South/Top` ficaram ocultos. Acabou a linha do céu e as frestas do horizonte (a "bandeirola" branca). À noite, `EmissiveNight` 0,12 dá um brilho mínimo à névoa para as silhuetas ficarem legíveis; de dia, `EmissiveDay` 0,3. ⚠️ Variável nova de BP não chega à instância já posta: a instância estava com 0 nos dois; grave na instância também.
- **Casa D** (`L_Town_House_D`, (3858, −3900), yaw −90): lado leste da Main Street, ao sul do King Wash. **Linha de pinheiros** (`Tools/town_treeline.py`, `TL_`, 66 árvores sem sombra e sem vento) ao norte, ao sul e a leste; nada a oeste (fora do volume de névoa, que não entra na livraria).

### Main Street densa (noite de 2026-11-27; substitui o "Bairro" acima onde houver conflito; falta o teste do usuário)
Plano, pesquisa e peças no [TOWN_ART_PASS.md](TOWN_ART_PASS.md) ("Main Street"). Coordenadas (X leste, Y norte):
- **Fileiras (`MS_`, `Tools/town_mainstreet.py`):** oeste com fachada em X 1048 (lado da livraria) e leste em X 2480 (14 m entre fachadas). Quarteirões: Y −4500..−2125 (beco −2125..−1875) −1875..−700 | livraria −450..450 (becos ±450..700) | 700..3100 | Elm Street 3100..4300 | 4300..6300. **DINER** (neon falhando) em frente à porta (Y −560..560, leste); farmácia acesa e 5&10 nas esquinas da Elm (4 andares).
- **Pontas em T:** cinema **STATE** com a fachada em Y −5300 (rua transversal Y −5300..−4500, barricadas) e **hotel** de 5 andares com a fachada em Y 7100 (rua transversal Y 6300..7100 só para oeste; a leste fica uma barricada em X 3700). Prédios na Elm Street: fachadas em Y 3100 (frente +Y) e 4300 (frente −Y).
- **Marcos:** caixa-d'água (−900, −3400), 31 m, com farol vermelho piscando; igreja **Sacred Pines** (subnível `L_Town_Church`, cópia enxuta do mapa da Dekogon: sem luzes, sem móveis, sem sombra; transform (7300, −1800, 0); torre de 29 m em (7616, −1654)).
- **Subníveis movidos (`Tools/town_sublevels.py`):** King Wash em (6500, 5400, yaw 180), lado norte da Elm a leste; casas A (−2700, 5750) e B (−4700, 5750) na Elm a oeste; casas C, D e trailer fora do mundo.
- **Névoa:** cúpula `FogFar` = esfera do avesso, centro (1500, 1000, 0), raio 80 m (tem que ficar dentro do `SM_Sky_Box` do Stationer, raio 100 m na origem). Na instância, `set_editor_property('relative_location')` não pegava: o `town_fog.py` usa `set_relative_location`.
- **Sem redoma (2026-11-30, pedido do usuário):** a cúpula `FogFar` foi **apagada** do `BP_OutsideFog` (cortava o que ficava além de 150 m), e o `SM_Sky_Box` do Stationer (a pintura de céu com nuvens e pássaros) é **escondido no jogo** pelo `BP_SkyBoxScaler`, que não o escala mais. Depois, no mesmo dia, ele saiu de vez: veja "Nível de luz próprio". O mesmo ator desliga, em tempo de execução, o `LightShaftOcclusion`/`Bloom` do sol: sem a cúpula, apareciam raios escuros no céu de dia. Fotos com e sem, de dia e de noite: `Saved/TownPlans/redoma/` (de noite quase não muda; de dia a névoa fica cinza-neutra). A névoa da cena (`ExponentialHeightFog` + `LocalFog`) basta.
- **Nível de luz próprio (2026-11-30):** a `L_Library` não usa mais o `L_Lighting` do Stationer. Usa a cópia **`/Game/Library/Maps/L_Library_Lighting`** (AlwaysLoaded, transform zero), com os mesmos 46 atores (sol, SkyLight, SkyAtmosphere, ExponentialHeightFog, PostProcessVolume, reflection capture e as ~40 pendentes `Light_*`), **sem o `SM_Sky_Box`** (a pintura de céu). Isso tirou a pintura também do editor parado. Os sustos acham as luzes em tempo de execução por classe e posição, então nada mudou: conferido no Simulate de dia e às 21:00 (`Saved/TownPlans/luz_copia/`). Agora esse nível é nosso e pode ser editado e salvo; o `L_Lighting` original fica só para a `L_Stationer`. Para voltar: troque o subnível de volta (`EditorLevelUtils.remove_level_from_world` + `add_level_to_world_with_transform`, AlwaysLoaded).
- **Postes:** o poste oeste que ficava em Y 100 (bem na frente da porta) foi para Y −330; os postes extras dos fios ficam em Y ±4300/5900.
- **Desempenho (RTX 2070 Super, High, vista do balcão, `BP_PerfDriver`):** quadro de GPU de 15,4–16,0 ms (antes 17,4 ms com a rua aberta; os prédios escondem o que fica atrás e saíram as casas C/D e o trailer).
- **Fotos:** `Tools/town_shot.py` + `Tools/town_shot_set.py` (12 vistas fixas; `unreal.SHOT_DELAY` espera o relógio no Simulate). Rodar scripts com o Simulate ligado estraga tudo (o editor não acha os atores): pare o PIE antes.
- **Atualização (5º pedido, mesma noite):** a ponta sul é a **escola Cedar Point** (`L_Town_School`, transform (2112, −7324, yaw −90); fachada em Y −7166, gramado até a rua transversal); o cinema saiu. A cúpula está centrada em (1500, 0, 0). O diner (leste, Y −560..560) tem salão em X 2515..2800 com móveis `DR_Diner` e luz `DR_DinerLight` em (2640, −40, 300). Os anexos das fachadas e os decalques são `DR_` (`Tools/town_dress.py`).

### Fachada sem enfeites soltos (2026-12-17)
A pedido do usuário saíram do `L_Library_Street` (salvo): o adesivo "$1 each" que flutuava na calçada (`LD_Price`, sobra dos caixotes), o cartão de horário e o letreiro dourado "EST 1952" / "USED & RARE BOOKS" do vidro (`LD_Hours`, `LD_Glass_*`, ficavam atrás dos caixilhos de madeira) e as duas arandelas da porta com as luzes delas (`PR_DoorLantern_*`, `PR_DoorLanternLight_*`). Script `Tools/facade_declutter.py`; o `town_libdecor.py` e o `town_props.py` não recriam mais essas peças. Continuam: faixa "LANTERN & LETTERS", placa da porta, número, holofotes do letreiro, toldo e calhas.
