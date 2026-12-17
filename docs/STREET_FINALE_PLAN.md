# Cena final na rua: a caçadora (plano, 2026-12-16; ainda não começado)

Continua o fim da demo ([DEMO_ENDING_PLAN.md](DEMO_ENDING_PLAN.md), estágio 8: o Estranho saiu, a porta ficou aberta,
o relógio está travado). A caçadora é a de [HUNTER.md](HUNTER.md) (`BP_MH_Hunter`, cabeça na mão pelos cabelos).

## Resumo do que o usuário pediu
1. O jogador sai pela porta aberta e anda um pouco.
2. Cinemática: ele olha para os dois lados da rua; as luzes piscam; ele volta o olhar para um lado (print 1, rua para o sul).
3. A caçadora está lá, olhando para ele, com a mão que segura a cabeça **levantada até a altura onde a cabeça dela
   estaria**. Ela parece encará-lo e começa a andar até ele; tudo apaga (bem escuro); quando volta, ela sumiu.
4. Ela está **atrás do jogador**, que agora tem o controle. Talvez a veja pela sombra. Se ele anda, ela acompanha,
   sempre colada. Quando ele **olha para trás**, ela avança nele e tudo fica preto: fim da demo.
5. O limite de onde dá para andar força o jogador a virar.
6. O olhar da cinemática tem que parecer de pessoa (não câmera de trilho), sem chacoalhar.

## Recomendação sobre "começar a cinemática já na porta"
**Recomendo um meio-termo: o jogador sai livre e a cinemática começa quando ele desce da calçada para o asfalto**
(meio-fio em X ~1364), ou depois de ~6 s do lado de fora, o que vier primeiro.
- **Contra começar na soleira:** o jogador acabou de sair de uma cena sem controle (o Estranho). Tirar o controle de novo
  no primeiro passo vira duas cinemáticas seguidas, e se perde o momento mais forte, que é **ele escolher** entrar na
  névoa em silêncio (o espírito do P.T.).
- **A favor de começar no meio-fio:** a calçada da livraria tem só ~3 m (X 1048–1349). Então o trecho livre é curto,
  ele ainda está perto do ponto planejado e a caminhada automática até o meio da rua tem só ~4 m (X ~1764). Fica com cara
  de "o personagem decidiu ir até o meio", não de "o jogo me puxou".
- O começo da cinemática parte de onde o jogador estiver olhando (qualquer direção), com uma primeira virada suave.

## Linha do tempo proposta
| Fase | O que acontece | Controle |
|---|---|---|
| F0 | Estágio 8 do `BP_DemoEnding` arma o final. Porta aberta, rua em silêncio, limites de andar apertados. | livre |
| F1 | Pisa no asfalto (ou 6 s fora): perde o controle. Anda devagar até o meio da rua (~4 m), já virando o rosto. | sem |
| F2 | Para. Olha para o norte (segura ~1,5 s), para o sul (~1,5 s), de novo para o norte. Pequenos ajustes de olhar no meio. | sem |
| F3 | Todas as luzes (de dentro e de fora) piscam. Ele vira rápido para o sul (reação de susto: mais rápida e com um respiro). | sem |
| F4 | A caçadora está no meio da rua, ~12–15 m, sob um poste, parada. Ela **levanta a cabeça na mão** até a altura do pescoço (~2 s), "olha" para ele (gira a cabeça no pulso, olhos brilhando), um tique, e dá 2–3 passos na direção dele. | sem |
| F5 | **Apagão total** (~2,5 s): todas as luzes, os emissivos (lâmpadas, neons, janelas) e um mergulho de exposição, para ficar preto de verdade. No escuro, ela vai para trás dele. Som: a porta da livraria bate atrás. A luz volta pelo poste **atrás** dele primeiro. | sem |
| F6 | Controle de volta. Ela segue colada atrás. A sombra dela (com a cabeça na mão) se projeta à frente, ao lado da dele. | livre |
| F7 | Ele vira o olhar para trás (ou bate no limite e vira): ela avança, a cabeça na mão vem para a câmera, preto. Fim. | sem |

## O que precisa ser feito

### 1. Diretor da cena: `BP_StreetFinale` (novo)
`/Game/Library/Blueprints/Story/`, ator `StreetFinale` em `Gameplay/Story`. Fases F0–F7 num `Tick`/`Poll`, como o
`BP_DemoEnding`. Armado pelo estágio 8 do `BP_DemoEnding` (um gancho só). Atalho de teste `bFinaleTest` (começa o jogo
já fora, à noite, no estágio 8), **desligado antes de testadores**.

### 2. Olhar natural da câmera (a parte mais delicada)
Nada de Level Sequence (não adapta a quem começou olhando para outro lado e briga com o corpo MetaHuman). Uma função
`LookTo(yaw, pitch, tempo)` no diretor, que mexe na rotação do controle:
- **Tempo proporcional ao ângulo** (~0,35 s + 0,6 s por 180°), curva de aceleração e freio (seno), com **ultrapassagem
  pequena (3–5 %) e assentamento**, como a cabeça de uma pessoa.
- **Leve mergulho do pitch** no meio da virada (−2°) e volta.
- **Inclinação lateral** de 1–1,5° para o lado da virada, se a câmera do jogador aceitar roll (verificar no
  `BP_LibraryCharacter`/`MHSetView`).
- **Corpo atrás da cabeça:** o corpo da protagonista vira com atraso (meio passo de pés), se o personagem já faz isso;
  senão, girar o ator mais devagar que a câmera.
- **Micro-deriva** muito lenta (±0,3°, ruído suave, sem frequência alta) nas pausas, para não ficar congelado. Nada de
  tremida.
- **Caminhada automática** por `AddMovementInput` (a mesma animação e o mesmo balanço de quando o jogador anda), não
  teleporte.
- A virada de susto (F3) usa a mesma função com tempo menor e mais ultrapassagem.

### 3. A caçadora na rua
- **Ator de verdade** no lugar da `TEMP_Cacadora` (escondido até F4), num ponto da rua ao sul a medir: a distância
  em que ela se lê na névoa (alvo 12–15 m), sob um poste existente (regra: luz só com luminária visível).
- **Cabeça levantada (`HeadRaise`, 0→1 no `ABP_HunterPostProcess`):** mistura entre o alvo atual do `TwoBoneIK_0` e um
  alvo novo com a cabeça na altura do toco do pescoço (um pouco à frente e à direita, braço dobrado, para não cobrir o
  toco). O pulso (`ModifyBone_43`) também mistura, para o rosto continuar em pé. **Como a cabeça está presa ao
  `hand_r`, o tufo de cabelo continua certo** se os dedos e o encaixe não mudarem (só o braço e o pulso mudam).
  Usar o `Saved/arm_set.py` para calcular a pose nova; conferir torção com `rh_tw.py`.
- **"Olhar" para o jogador:** girar a cabeça pelo pulso (yaw pequeno, lento) + olhos do MetaHuman mirando a câmera
  (curvas de olhar do rosto) + um tique curto.
- **Andar:** 2–3 passos com uma caminhada retargetada (a dos clientes), com o braço direito fora da caminhada (mistura
  por osso), para a cabeça não balançar solta.
- **Avanço final (F7):** arranco curto para a frente com o braço esticando e a **cabeça indo para a câmera** (rosto e
  olhos vermelhos enchendo a tela), ~0,3–0,5 s, então preto.

### 4. Acompanhar o jogador e detectar o olhar para trás (F6)
- Ela fica num **círculo de ~100 cm em volta do jogador, no lado oposto ao da câmera**, perseguindo o ângulo com uma
  velocidade máxima de giro (~120°/s). Se o jogador anda, ela anda junto (mesma velocidade, animação de andar). Se ele
  anda de ré na direção dela, ela recua junto.
- **Gatilho:** ela entra no campo de visão da câmera (ângulo entre a frente da câmera e ela < metade do FOV + margem),
  ou o jogador encosta nela. Na hora, ela é posta no centro da vista, a 60–80 cm, e começa o avanço.
- Colisão: varredura de cápsula para não atravessar poste/carro enquanto acompanha (ou aceitar, já que ela não é vista;
  a sombra pode denunciar, conferir).
- **Se ele nunca olhar:** depois de ~40 s, sinais atrás (respiração, um passo arrastado, o cabelo dela entrando no canto
  da tela); aos ~70 s, a cabeça na mão dela desce por cima do ombro dele para dentro da vista, e termina igual.
  (Proposta, decidir com o usuário.)

### 5. Sombra
- Precisa de uma luz **atrás** do jogador (norte, se ele olha para o sul) que **projete sombra** dela e dele. Conferir se
  os postes da rua têm sombra (podem ter sido desligadas por desempenho) e ligar só nesse poste durante F6.
- Conferir se a protagonista MetaHuman projeta sombra em primeira pessoa (o Manny invisível não pode projetar; ela sim).
- A silhueta dela (2,17 m, braço com a cabeça pendurada) é ótima para ser lida pela sombra.

### 6. Luzes e apagão (dentro e fora)
- Hoje o `BP_LightRig` cobre a loja (142 luzes). Falta um jeito de pegar as **luzes de fora** (postes, luminárias do
  Lighting VOL.5, neons, janelas): levantar por prefixo/tag (`NP_`, `ST_`, `DB_`...) e por subnível.
- O apagão precisa apagar também os **emissivos** (lâmpada acesa com a luz apagada fica falso): parâmetro nos MIs ou
  troca de material durante o apagão.
- Mergulho de exposição/pós-processo para ficar preto de verdade (a noite tem exposição 0,5).
- Volta das luzes: o poste de trás primeiro (é ele que dá a sombra), depois o resto.

### 7. Limites de andar
- Hoje: `BlockEast` X ~2550, `BlockNorth/South` Y ±2400 (`BP_OutsideFog`). Para o final, **paredes invisíveis mais
  próximas**, ligadas só em F6: ~8–10 m ao sul do ponto da cena (para onde ele está olhando), a calçada da frente a leste.
  Ao bater, ele só pode ir para os lados ou voltar, ou seja, virar.
- A porta da livraria **bate e tranca** no apagão (som atrás dele em F5); assim ele não volta para dentro.
- Esconder o limite: névoa mais densa ali, ou barreiras/cones de verdade (já existem no `town_streetprops.py`).

### 8. Fim
- Preto, silêncio (ou um som curto). Depois: **a decidir com o usuário** (tela "fim da demo", créditos, volta ao menu,
  ou fecha o jogo).

### 9. Som (mínimo)
Vento/silêncio na rua, zumbido das lâmpadas caindo no apagão, a porta batendo, passos arrastados atrás, um estalo/
grito curto no avanço. Ver o que já existe no projeto antes de procurar novos.

### 10. Limpeza de estado de teste
Hoje estão na cena: `TEMP_Cacadora`, `WalkOutTest_TEMP` (relógio travado em 21:59 etc.). O final real substitui os dois;
no fim, rodar `Tools/hunter_test.py clean` e conferir o `BP_GameClock.DebugStartMinutes`.

## Ordem de trabalho sugerida (cada etapa com fotos/medidas e aprovação)
1. Levantar luzes e emissivos de fora; confirmar a direção da rua do print 1 e o ponto da caçadora (fotos da vista).
2. `LookTo` + caminhada automática (F1–F3) com um roteiro de teste no PIE e sequência de fotos.
3. `HeadRaise` no ABP (só a pose, com a cena parada, fotos nas vistas fixas).
4. Caçadora em F4: olhar, tique, passos; apagão F5.
5. Acompanhar atrás + sombra + gatilho de olhar (F6–F7), limites e porta.
6. Tela final, sons, limpeza; teste do usuário.

## Etapa 1 feita (2026-12-16): luzes de fora, direção e ponto da caçadora
Nada foi salvo; os testes foram desfeitos (`TEMP_Cacadora` de volta em (1850, −150), sombra do poste 33 desligada).
Fotos: `Saved/TownShots/finale/` (`etapa1_vistas.jpg`, `sul.png`, `norte.png`, `sombra33.png`, `sombra_cima.png`).
- **Direção confirmada:** o print 1 é a rua **olhando para o sul (−Y)** do meio da rua em frente à porta
  (**(1764, 200)**, olho a 160 cm): hidrante à esquerda, carro e toldo à direita. Para o norte se veem os semáforos da Elm.
- **Ponto candidato da caçadora:** **(1700, −1250, −11)**, yaw ~88 (de frente para o jogador), a 14,5 m, sob o poste
  `PR_StreetLight_16` (1562, −1500), o único da rua que já projeta sombra. Lê bem como silhueta na névoa (cabeça na mão
  e braço comprido aparecem). Na foto ela ficou um pouco à esquerda do centro; dá para pôr em X ~1740.
- **Luzes de fora (não estão no `BP_LightRig`, que só pega os `Light_*` da loja: 70 luzes + 68 vidros):**
  - Postes da Main (`L_Library_Street`, SpotLight móvel, 495 cd, cone 70°, raio 2600, sem sombra): lado da livraria
    X 1562 em Y −2950, −1500 (este com sombra, 173 cd), −330, 1700; lado de lá X 1963 em Y −1650, −250, 1150, 2500.
    Lente acesa: material `MI_Town_PoleLensWarm` no slot 1 do `PR_StreetHead_*` (`SM_Electric_Poles_Set_01aae`).
  - Fachada da livraria: `PR_SignLampLight_06/08/10` (X 1080, Y −300/0/300) e lanternas da porta
    `PR_DoorLanternLight_02/04` (lente `MI_Light_Set_NN_21a`/`_61a`).
  - Lojas: `DZ_*` (diner, loja vazia, King Wash; estáticas), `SH_DinerNeon*` (neon), `CF_PassageLampLight_1`,
    `NP_Fix_*` (igreja, Elm, estacionamento), `AL_PoleLight`, `WD_PoleLight_*`.
  - Janelas acesas: `MI_MS_WinLit_Amber/Dim/Odd/Warm` nos `DB_*`.
  - Casas, igreja, King Wash, trailer: luzes dentro dos subníveis `L_Town_*` (BPs com Point/Spot).
  - **Plano para o apagão de fora:** um coletor no `BP_StreetFinale` (ou no `BP_LightRig`, função nova) que pega as luzes
    por prefixo/subnível numa caixa em volta da cena (X 900–3200, Y −3500…3500 basta), guarda a intensidade e troca as
    lentes e janelas por um material apagado durante o apagão. As luzes `STATIONARY` (`DZ_`, `SH_`, `CF_`) não mudam de
    intensidade em jogo: trocar para móveis ou só apagar o emissivo delas.
- **Sombra (problema a resolver na etapa 5):** com a sombra ligada no `PR_StreetLight_33` (1963, 1150), atrás do
  jogador, e a caçadora 1 m atrás da câmera, **não apareceu sombra dela na rua**, nem vista de cima. O corpo tem sombra
  ligada, mesmo canal de luz, a luz é móvel. Suspeitas: a luz de um poste a 10 m fica fraca perto da luz ambiente da
  névoa e dos outros postes, ou a captura do viewport não mostra a sombra dessa luz. Testar no PIE de verdade e, se
  precisar, usar uma lâmpada mais perto atrás dela (com luminária visível).
- **Fotos:** `town_shot.py` com o Simulate ligado trocou as câmeras (fotos erradas). O que funcionou foi
  `CaptureViewport` com `captureTransform` + decodificar o base64 do resultado. Antes, `r.MotionBlurQuality 0` (o padrão
  é 3): sem isso a foto sai borrada pelo pulo da câmera.

## Etapa 2 feita (2026-12-16): diretor, caminhada e olhar natural (F0–F3; testado no Play, falta o teste do usuário)
- **`BP_StreetFinale`** (`/Game/Library/Blueprints/Story/`, ator `StreetFinale` em `Gameplay/Story`, salvo no mapa com
  `bFinaleTest` **falso**). Gerado por `Tools/finale/finale_dsl.py` (pelo vigia; `FINALE_MODE='replace'` +
  `FINALE_ONLY=[...]` para reescrever só algumas funções; atalho `$Nome` = getter da variável).
- **Fluxo:** `EventTick` → `Refs`, `TestStep`, `TrigStep`, `SceneStep` (`WalkStep`, `KeyStep`, `LookStep`).
  - F0 (`TrigStep`): com `bArmed`, conta o tempo fora (X > 1090); dispara `Begin` quando X > `CurbX` 1380 (pisou no
    asfalto) ou depois de `TrigTime` 6 s fora. **Ninguém arma ainda no jogo normal** (o gancho do estágio 8 do
    `BP_DemoEnding` fica para a etapa que ligar tudo).
  - F1 (`Begin`): trava movimento e olhar (`SetIgnoreMove/LookInput`), parte da rotação atual (`GetBaseAimRotation`),
    vira o rosto para o meio da rua e anda até `Center` (1764, 200) com `AddMovementInput(force)` × `WalkScale` 0,75. Só
    começa a andar quando a primeira virada passou de 45 % (rampa até 85 %), para não andar de costas.
  - F2: chegou (< 30 cm) → olhadas na ordem das listas `KYaw/KPitch/KDur/KHold/KFreq` (yaw absoluto: 0 = leste, 90 = norte,
    −90 = sul): 0) para onde anda, 1) norte 93°, 2) sul −86°, 3) norte 88°, 4) **susto** sul −90° em 0,6 s.
  - F3 = começou a virada de susto (é aqui que as luzes vão piscar na etapa 4). F4 = assentou no sul.
- **Olhar natural (`StartLook` + `LookStep`):** alvo com curva seno (tempo = 0,35 s + 0,75 s por 180°, ou `KDur`), uma
  **mola amortecida** segue o alvo (`KFreq` Hz, `LZeta` 0,55), **subpassos de 1/60 s** (travadas de quadro não estragam a
  curva), mergulho do pitch no meio da virada (até 3°), inclinação da cabeça = velocidade × `RollGain` 0,006 (máx. 1,5°; a
  câmera do jogador usa o roll, conferido) e deriva lenta com Perlin (`DriftAmp` 0,35°).
- **Medido no Play (sem prints):** cada virada passa 3,2–3,9° do alvo e volta (93°: pico 207°/s; 174–178°: 265°/s;
  susto: 478°/s); caminhada da calçada (X 1250) ao meio em ~4 s; do disparo ao F4, ~12 s.
- **Fotos:** `Saved/TownShots/finale/etapa2_sequencia.jpg` (12 quadros; a caçadora que aparece é a `TEMP_Cacadora`
  antiga perto da porta, não a da cena).
- **Teste:** `bFinaleTest` na instância: 2 s depois do Play põe o jogador na calçada (1250, 207) olhando para a loja
  (`TestYaw` 160) e arma. O gravador (`rec.csv`, 50 Hz) e os prints (`Shot` no meio e no fim de cada virada) são scripts do
  scratchpad; refazer se precisar (registro do `get_control_rotation` + variáveis do ator).
- **Armadilhas:** no DSL, `CallFunction|X` com argumento posicional liga no `self` e falha ("Could not connect pin Dt to
  self"): use `:Dt Dt`. O `Shot` trava um quadro (~0,25 s). Variável que não é editável na instância não aceita
  `set_editor_property` no Play (para mexer, desligue o tick do ator: `set_actor_tick_enabled(False)`).
- **Para as próximas etapas:** ao devolver o controle (F6), zerar o roll da câmera e soltar `SetIgnore*Input`.

## Pedido do usuário depois do teste da etapa 2 (2026-12-16)
- Testou a caminhada e o olhar e liberou a etapa 3.
- **A caçadora deve ficar mais longe no susto final, e talvez sair da névoa andando.** Para a etapa 4: ela nasce bem
  no fundo (~25–30 m ao sul, onde a névoa a esconde) e vem andando devagar pelo meio da rua até um ponto de parada sob um
  poste (a decidir com fotos; o de 14,5 m ficou perto demais), e só então levanta a cabeça e encara.

## Perguntas em aberto
- O que aparece depois do preto final?
- O que fazer se o jogador nunca olhar para trás (proposta na seção 4)?
- Confirmar: ela aparece **ao sul** (pelo eixo do print 1, a câmera olha para −Y)?

## Etapa 3 feita (2026-12-16): cabeça levantada (`HeadRaise`)
- **`BP_MH_Hunter`** ganhou `HeadRaise` (0–1, editável por instância) e a pose levantada no CDO: `RaiseW` (−26,4, 37,6, 217,2),
  `RaisePole` (−89,9, −23,75, 208,9), `RaiseRot` (pitch −3,48, yaw −99,29, roll −1,96), todos em espaço do componente `Body`.
- **`ABP_HunterPostProcess`**: o `EventBlueprintUpdateAnimation` lê o `HeadRaise` do dono (cast para `BP_MH_Hunter`), suaviza
  (smoothstep) e mistura a pose antiga (`W0`/`P0`/`R0`, os valores de antes) com a levantada em `EffW`/`EffP`/`WristR`, que
  agora alimentam os pinos `EffectorLocation`/`JointTargetLocation` do `TwoBoneIK_0` e `Rotation` do `ModifyBone_43`.
  Como a cabeça está presa à `hand_r` e os dedos não mudam, o chumaço de cabelo continua certo.
- Pose calculada por busca (cabeça na altura do toco, à direita e um pouco à frente, rosto de pé, cotovelo para fora, folga
  ≥ 16 cm do toco); a mão sobe girando 30° no pulso. Fotos 0 / 0,5 / 1 / perfil em `Saved/TownShots/finale/etapa3_cabeca.jpg`:
  transição suave, sem o cotovelo virar.
- Scripts: `Tools/finale/head_raise_setup.py` (já rodado; não rode de novo, cria nós duplicados) e `head_raise_test.py`.
- ⚠️ Mudar uma propriedade do ator no Simulate/PIE (`set_editor_property`) **reconstrói o ator e solta a cabeça da mão**
  (o `HeadInHand` roda só no BeginPlay). No teste chame `HeadInHand` de novo; no jogo, o `BP_StreetFinale` deve mudar
  `HeadRaise` por Blueprint (não reconstrói).
- Notado no teste: o `TEMP_Cacadora` com yaw 88 está de frente para **oeste** (o corpo olha para o +Y local). Para encarar o
  jogador ao norte, a etapa 4 usa yaw ~178.
- `BP_StreetFinale` dá "Accessed None Player" se `bFinaleTest` estiver ligado no Simulate (não há jogador): pôr guarda na etapa 4.

## Etapa 4 feita (2026-12-16): a caçadora sai da névoa (testado no Play; falta o teste do usuário)
- **Distâncias por foto** (`Saved/TownShots/finale/distancias.jpg`, vista do jogador no meio da rua olhando para o sul):
  a 32 m ela quase some na névoa, a 26 m é silhueta, a 20 m aparece clara. Nasce em `HSpawn` (1740, −2900) (~31 m) e
  para em `HStop` (1730, −1600) (~18 m, entre as poças de luz dos postes de Y −1500 e −1650).
- **`BP_StreetFinale`** (funções novas, `Tools/finale/finale_dsl.py`): no F3 (`KeyStep`) chama `StartFlicker` (piscar das
  luzes de dentro pelo `BP_LightRig.FlickerZone` e das de fora por `OutVis`, que liga/desliga a visibilidade de toda luz
  com X > 1100, por `FlkDur` 1,8 s; no fim todas voltam acesas) e `HStart`. `HunterStep`: fase 1 anda até `HStop`
  (`HMove`, `HSpeed` 130 cm/s, `MH_MF_Unarmed_Walk_Fwd` a `HRate` 0,65), fase 2 parada (`MH_MM_Idle`) levanta a cabeça
  (`HeadRaise` 0→1 em `HRaiseDur` 2 s, depois de 0,6 s), fase 3 tique (duas quedas rápidas do `HeadRaise` para 0,72),
  fase 4 `HApproach` vira para o jogador e anda `AppDist` 220 cm, fase 5 parada (a etapa 5 continua daqui com o apagão).
- `BP_MH_Hunter.PlayBody(Anim, Rate)`: troca a animação do `Body` (o pós-processamento continua por cima).
- `Refs` acha a caçadora (`GetActorOfClass BP_MH_Hunter`) e o `LightRig` e **esconde a caçadora no começo de qualquer jogo**.
- O Tick só roda com jogador (cast para `Character`): sem erros no Simulate.
- **Teste (`bFinaleTest`)**: agora só arma depois de 2 s, sem teletransporte: sair pela porta e passar do meio-fio (X 1380)
  ou ficar 6 s lá fora dispara a cena.
- **Medido no Play:** disparo → ela nasce ~9,5 s depois; anda ~10 s; levanta a cabeça ~2,6 s; tique 0,9 s; vem ~1,7 s.
  Fotos em `Saved/TownShots/finale/etapa4_sequencia.jpg`.
- **Estado de teste salvo no mapa:** `StreetFinale.bFinaleTest` **ligado**, `WalkOutTest_TEMP` na cena (porta aberta, sem
  clientes, relógio 21:59), `TEMP_Cacadora` em (1740, −1250) (a cena a move sozinha). Desligar antes de testadores.
- Armadilhas: a variável de array por Python falhou nesta sessão (`unreal.ContainerType` não existia); `elif` precisa ser
  a última forma e encadeado dentro do anterior; um gravador de Slate com erro no meio do tick nunca se desregistra
  (desregistre achando o dicionário pelo `gc`).
- Falta conferir: pés escorregando na caminhada (o registro falhou), tempo da caminhada (~10 s pode ser longo).

## Etapa 4, versão 2 (2026-12-16, depois do teste do usuário: "ficou meio galhofa")
Pedido: olhar só uma vez para cada lado e segurar no lado dela; luzes piscando e ela saindo da névoa já ali; cabeça no
alto procurando para os lados; ela vê o jogador, corre na direção dele com as luzes piscando de novo e some (vai para
trás dele na etapa 5); animação animalesca e "bugada" como a do monstro da livraria; corrida balançando tudo, cabeça junto.
- **Olhar:** `KYaw` [0, 93, −86], `KHold` [0,4; 1,6; 99]: anda até o meio, olha o norte, vira para o sul e fica preso lá.
  Ao começar a virada para o sul (F3) as luzes piscam (`FlkDur` 1,8) e ela nasce.
- **Caçadora (`HunterStep`, fases):** 1 anda de `HSpawn` (1740, −2800) até `HStop` (1735, −1500) a 150 cm/s, cabeça já no
  alto (`HeadRaise` 1), procurando (`ScanStep`: alvo ±25–55° a cada 0,6–1,5 s); 2 para e procura mais `StopScan` 1,6 s;
  3 (`HLock`) a cabeça trava no jogador com um tranco (−14° → 0) e o tique, encara `StareT` 1,1 s; 4 (`HRun`) corre
  (`MH_MF_Unarmed_Jog_Fwd`, `RunRate` 2,2, 750 cm/s, corpo inclinado `LeanRun` 18° para a frente, tremendo ±5°, cabeça
  chacoalhando `JigRun` 11 cm) com as luzes piscando; 5 (`HVanish`) após `RunDur` 0,85 s some num apagão de 0,45 s
  (`LightRig.Blackout` + luzes de fora) e o controle volta (rotação sem rolagem).
- **"Bugado" (`GlitchStep` → `DoStep`):** a animação fica parada (`PlayBody` com rate 0) e avança aos saltos por
  `ClipPos`, a ~11–12 degraus por segundo com intervalo sorteado, às vezes travando 0,18–0,32 s, às vezes voltando
  (−0,45) ou pulando (1,9×); a posição, o giro e o chacoalhar da cabeça também só mudam nos degraus.
- **Cabeça no ABP:** `BP_MH_Hunter.HeadYaw` (gira o pulso no eixo vertical: a cabeça olha para os lados) e `HeadJig`
  (soma ao alvo do IK: chacoalha), aplicados no EventGraph do `ABP_HunterPostProcess` (`Tools/finale/hunter_scan_setup.py`;
  o texto anterior está em `Tools/finale/abp_eventgraph_v1.txt`). `ClipSet`/`ClipPos` no `BP_MH_Hunter`.
- Valores em `Tools/finale/stage4b_values.py` (CDO; os não editáveis por instância seguem o CDO).
- **Medido no Play:** disparo → ela nasce em ~4,7 s; anda 8,7 s; procura 1,6 s; encara 1,1 s; corre 0,85 s (8 m); some.
  Fotos em `Saved/TownShots/finale/etapa4v2_sequencia.jpg`.
- **Armadilhas:** um `bind` de variável é reavaliado a cada uso (depois de zerar a variável o valor era 0 e ela não
  andava): passe o valor como parâmetro de outra função (`DoStep :Dt $StepAcc`). **Rolagem do ator: roll positivo inclina
  para a frente** quem olha para o +Y local (conferido: roll −16 levou o "para cima" para −Y). Um `str.replace` com um
  pedaço vazio espalhou o texto pelo `finale_dsl.py` inteiro (recuperado removendo o texto inserido).
- Falta conferir em jogo: a inclinação da corrida de lado (corrigida depois das fotos), se o andar em degraus lê como
  "bugado" e não como travamento do jogo.

## Etapa 4, versão 3 (2026-12-16, depois do 2º teste: "a corrida tá beeeeem legal")
Pedido: ela começar mais no fundo da rua; o jogador olhar o sul um tempo antes do piscar; olhos mais nítidos ao longe;
corpo procurando com mais movimento.
- **Espera:** ao chegar à olhada do sul o `KeyStep` arma `WaitT` = `SouthWait` 3 s; o `WaitStep` (novo, chamado no
  `SceneStep`) conta e só então chama `StartFlicker` + `HStart`.
- **Mais longe:** `HSpawn` (1745, −3700) (~39 m do jogador), `HStop` (1735, −1700) (~19 m), `HSpeed` 170, `HRate` 0,9:
  anda ~11,8 s.
- **Corpo procurando:** no `DoStep` o giro do ator soma `BodyScan × HYaw` (o corpo acompanha 45 % da procura da cabeça,
  `BodyScanW` 0,45), balança de lado (`Sway` × sen(2,4·HT), `SwayWalk` 4°), anda curvada (`LeanWalk` 7°) e treme mais
  (`JitWalk` 3°, `JigWalk` 4 cm na cabeça). O `HLock` zera `BodyScan`/`Sway` (ela trava parada). Medido: o corpo gira
  de −20° a +25° andando.
- **Inclinação da corrida corrigida:** `LeanRun` +18 (roll positivo = para a frente; o −16 da v2 a jogava para trás).
- **Olhos de longe:** o brilho do material já satura; a 19 m o olho tem 1–2 pixels e fica sob a franja, então brilhar
  mais não muda nada. Solução: um **halo** em cada olho, `EyeFlareL`/`EyeFlareR` (esfera `/Engine/BasicShapes/Sphere`,
  escala 0,024, filhos do `Face`) com `M_HunterEyeFlare` (aditivo, sem luz, **sem névoa**, centro forte e borda suave
  pelo ângulo de visão, `Intensity` 25, cresce com a distância por WPO até 3× a partir de 3,5 m). Presos aos ossos
  `FACIAL_L/R_Eye`, 1 cm à frente (+Z do osso = direção do olhar; `FlareFwd`), pela função `BP_MH_Hunter.EyeFlares`,
  chamada no `BP_StreetFinale.Refs`. Scripts: `Tools/finale/hunter_eye_flare.py` (material + componentes) e
  `Tools/finale/hunter_eyeflares_fn.py` (função). O `M_HunterEyeGlow` também ganhou reforço por distância
  (`Tools/finale/hunter_eyes_far.py`; reconstruir o material apagou os parâmetros das MIs dos olhos, que agora herdam
  `Intensity` 90 do pai).
- **Medido no Play:** disparo → olha o sul → 3 s → pisca e ela nasce → anda 11,8 s → procura 1,6 s → trava 1,1 s →
  corre 1,2 s → some. Fotos: `Saved/TownShots/finale/etapa4v3_sequencia.jpg`, `flare_cmp.png` (antes/depois a 19 m),
  `flare_close_z.png` (de perto).
- **Armadilhas:** fora do Play/sem jogador a cena final não roda o `Refs`; para ver os halos no Simulate chame
  `EyeFlares` pelo Python (`act.call_method('EyeFlares')`). No DSL, `$Var` de uma variável recém-criada falha
  ("Undefined variable") até compilar o BP; use `(Variables|Default|GetX)` ou compile antes.

### Versão 3b (2026-12-16, pedido do usuário: "ta bem legal")
- **Luzes piscando a caminhada toda:** o `WaitStep` calcula `FlkDur` = distância(`HSpawn`, `HStop`) / `HSpeed` +
  `StopScan` e usa um piscar mais calmo (`WFlkMin`/`WFlkMax` 0,07–0,55 s, luz acesa 72 % do tempo `WFlkOnP`,
  `WFlkChance` 0,35 no `LightRig`); o `HLock` corta o piscar (`FlkT` 0,01, respiro antes da corrida) e o `HRun` volta
  ao piscar rápido (0,04–0,16 s, 45 % acesa, `Chance` 0,55). `FlkStep`/`StartFlicker` agora leem `FlkMin`/`FlkMax`/
  `FlkOnP`/`FlkChance`.
- **Procura com o braço:** a cada novo alvo da procura (`ScanStep`), com 50 % (`ReachP`) ela ergue a cabeça e estica
  o braço: alvo `ReachTgt` somado ao `HeadJig` (alvo do IK do pulso, espaço do corpo: X lateral, Z para cima). Giro
  positivo (rosto para a direita dela) → braço para fora (−`ReachSide` 45 cm, +`ReachUp` 20 cm); giro negativo → mão
  para dentro pela metade (o braço é o direito e cruzaria o corpo). Transição aos degraus no `DoStep` (30–70 % por
  degrau); `HLock`/`HRun` zeram. Conferido com fotos paradas (`reach_cmp.jpg`, `reach_q_z.jpg`) e no Play
  (`v3b_walk.jpg`).
- Scripts: `Tools/finale/stage4c_vars.py` (variáveis) e `stage4c_values.py` (valores no CDO).
- **Armadilhas:** `Math|Vector|Distance` não existe no DSL; use `Math|Vector|Distance2D(Vector)`. Mudar `HeadYaw`/
  `HeadJig` por `set_editor_property` no Simulate solta a cabeça: mude primeiro e chame `HeadInHand` depois.

## Etapa 4, versão 4 (2026-12-16, pedido do usuário: ela chegava perto demais e se mexia demais)
- **Anda em trechos:** `PauseStep` (novo, fase 1) alterna andar `SegWalkMin`–`SegWalkMax` (1,8–2,8 s) e parar
  `SegPauseMin`–`SegPauseMax` (2,2–3,2 s; idle, `HSpd` 0). Só para se ainda faltam > 3 m. A procura (`ScanStep`:
  cabeça para os lados, braço esticado com `ReachP` 0,6) só roda **parada** (`PauseOn` ou fase 2); andando, ela olha
  para a frente e quase não treme (`JigWalk` 1,5, `SwayWalk` 1,5, `JitWalk` 1,2, `BodyScan` 0,15).
- **Mais longe:** `HStop` (1735, −2500), ~27 m do jogador. Procura parada `StopScan` 2,2 s.
- **Ela vê o jogador (`HLock`):** só a cabeça volta para ele (aos degraus do `DoStep`), o corpo não gira, a animação
  congela (`ClipRate` 0) e tremor, balanço e braço zeram; fica imóvel `StareT` 2,2 s. As luzes param de piscar na trava
  (respiro). O tique da cabeça na trava saiu.
- **Corrida:** `RunSpeed` 1100, `RunRate` 2,8, `RunDur` 1,4: corre ~15 m e some a ~10 m do jogador.
- **Luzes mais intermitentes e desiguais:** `OutRand(P)` (novo) sorteia cada luz de fora sozinha (um poste apaga, o
  outro não); o `FlkStep` mistura rajadas (30 %: 0,025–0,06 s), apagões/acesos longos (20 %: 0,4–1,1 s) e o ritmo
  normal, e 15 % das vezes apaga tudo de uma vez. O `FlkDur` da caminhada soma `PauseBudget` 6 s pelas paradas.
- **Medido no Play:** nasce 7,8 s → uma parada de ~2,9 s → chega 20,9 s → procura até 23,1 s → encara até 25,3 s →
  corre → some 26,8 s. Fotos: `Saved/TownShots/finale/v4_seq.jpg`. Scripts: `Tools/finale/stage4d.py` (variáveis e
  valores, CDO e instância), `finale_dsl.py`.

## Etapa 5 feita (2026-12-16): ela atrás do jogador e o fim (testado no Play; falta o teste do usuário)
Decisões do usuário: limite por tempo (70 s) como proposto; andar longe dispara o mesmo; virar de costas dispara na
hora; por enquanto o fim é **tela preta e fecha o jogo**.
- **Apagão (`HVanish`):** depois da corrida, apagão de `BlackDur` 2,2 s (`LightRig.Blackout` + luzes de fora) e a
  porta da livraria **bate** (`BP_ShopDoor.Slam`; conferido: ângulo 95 → 0). O controle continua preso no escuro.
- **`BehindStart` (fase 6):** o controle volta, ela aparece `FollowDist` 100 cm atrás (direção oposta ao olhar daquele
  momento, `BackDir` fixo), virada para as costas dele, cabeça no alto, idle aos degraus.
- **`FollowStep`:** ela acompanha a posição dele mantendo o mesmo deslocamento (não gira em volta); anda quando ele
  anda (`FollowAnim`, ritmo pela velocidade). **Visto** = ângulo entre a frente da câmera e ela (1,5 m de altura) com
  cosseno > `SeeCos` 0,62 (~52°), ou ele encostar (< 45 cm) → avanço. Tempo > `FollowMax` 70 s ou > `RoamMax` 7 m
  do ponto onde o controle voltou → final pelo ombro.
- **Avanço (`LungeStart`/`LungeStep`, fase 7):** controle preso; ela é posta de frente para a câmera a `LungeFar`
  100 cm, cabeça na mão centrada no olhar (`LungeReach` (16,6; −18,5) + altura calculada pela câmera:
  `cz − z_dela − LungeEyeH` 195,7), parada `LungeHold` 0,5 s, avança até `LungeNear` 55 cm (rosto a ~23 cm) em
  `LungeMove` 0,3 s → preto.
- **Pelo ombro (`ShoulderStart`/`ShoulderStep`, fase 8):** controle preso, câmera nivelada (−5°), ela a
  `ShoulderBack` 55 cm atrás virada para o mesmo lado; em `ShoulderDur` 2,5 s a mão vai até `ShoulderReach`
  (5,6; 60) com altura `cz − z_dela − ShoulderEyeH` 197 e o pulso gira até `ShoulderYaw` −120° (rosto para a
  câmera): a cabeça desce pendurada pela direita, olhos acesos; segura `ShoulderHold` 1,2 s → preto.
- **Fim (`EndBlack`, fase 9):** `StartCameraFade` preto segurando, luzes de fora apagadas, `QuitGame` depois de
  `EndHold` 1,5 s.
- **Como as poses foram achadas:** no Simulate, `HeadJig` desloca a cabeça linearmente no espaço do corpo dela
  (X lateral, Y para a frente, Z para cima; medido com os ossos `FACIAL_L/R_Eye`); fotos pela câmera do jogador
  (`lunge28_s.jpg`, `shoulder3_s.jpg`). Fotos no Play: `e5_lunge3.jpg` (com pausa longa de teste) e `e5_shoulder.jpg`.
- **Armadilhas:** a cabeça leva 1–2 quadros para chegar à pose nova (o `HeadJig` só muda nos degraus do `DoStep`),
  então uma pausa de 0,15 s mostrava a pose antiga antes do preto. O `Shot` derruba o jogo para ~4 fps durante as
  fotos. `get_node_type_pins` **cria o nó** no grafo passado (apague depois ou use num grafo que será reescrito).
  `QuitGame` encerra o PIE (o gravador precisa de try/except).
- Scripts: `Tools/finale/stage5.py` (variáveis e valores), `finale_dsl.py`.
- **Não feito:** a sombra dela à frente dele (problema da etapa 1 continua), os sinais aos ~40 s (respiração, passo,
  cabelo no canto: dependem dos sons da etapa 6) e paredes de limite (trocadas pelo `RoamMax`).

## Etapa 5, ajustes depois do teste do usuário (2026-12-16; testado no Play, falta o teste do usuário)
Pedido: ela andava reto demais; três anda-e-procura eram demais; no avanço a cabeça "descia antes de vir"; o rosto
devia vir com tudo e a mão dela ir ao pescoço; a cabeça pendurada pelo ombro estava de lado demais.
- **Zigue-zague (`ZigMove`):** na fase 1 ela anda por uma senoide sobre a reta `HSpawn`→`HStop`
  (`ZigAmp` 85 cm, `ZigLen` 780 cm, some nos últimos 250 cm para chegar certo no `HStop`); a velocidade no chão
  fica constante (o avanço na reta é dividido pelo comprimento da tangente) e o corpo aponta para a tangente
  (`HBaseYaw`). A corrida (fase 4) continua reta (`LineMove`; `GlitchMove` só escolhe entre as duas).
- **Dois anda-e-procura:** a pausa deixou de ser por tempo: **uma só**, na metade do caminho (`PauseAt` 0,5,
  `PauseDone`), de 2,6–3,4 s; a segunda procura é a parada final (`StopScan`). `PauseBudget` 4,4 (inclui o
  caminho mais longo do zigue-zague). Conferido: (1745, −3700) → curvas de ±85 cm → pausa em Y −3093 → HStop.
- **Avanço com tudo:** a pose da cabeça é aplicada no mesmo quadro (`SetHeadJig`/`SetHeadYaw` direto no
  `LungeStart`; antes esperava o próximo degrau e mostrava a pose antiga, a "descida"). Ela nasce a `LungeFar`
  150 cm, segura só `LungeHold` 0,06 s e chega a `LungeNear` 50 cm em `LungeMove` 0,16 s.
- **Mão no pescoço:** no avanço o corpo toca o clipe do empurrão (`PushAnim` = `MH_A_Mixamo_Push`, mesmo
  esqueleto) parado e arrastado de `LungeClip0` 0,92 a `LungeClip1` 1,0 junto com o avanço (é o trecho em que a mão
  esquerda sai do ombro e vai para a frente). Ela afunda `LungeSink` 32 cm para a mão chegar à altura do pescoço
  (os pés não aparecem; a altura do rosto é recalculada depois). Depois do contato, `LungeGrab` 0,45 s: a câmera
  sobe `LungeLift` 9° (é erguido pelo pescoço) com tremida de roll ±1,5° → preto. Medidas da mão no clipe
  (Simulate): t 0,9 mão no ombro; t 1,0 mão 83 cm à frente, 185 cm do chão; t 1,5 braço esticado 150 cm.
- **Cabeça pelo ombro centrada:** `ShoulderYaw` −135° e `ShoulderReach` (18; 60): olhos a ~7 cm do centro da
  vista, de frente para a câmera (olhar (0,12; −0,99)); a linha dos olhos já estava nivelada (5°), o incômodo era a
  posição de lado. Foto: `shoulder4_s.jpg`; no Play: `v5_shoulder.jpg`, `v5_lunge.jpg`, `v5_walk_zoom.jpg`.
- Scripts: `Tools/finale/stage5b.py` (variáveis e valores), `finale_dsl.py` (`ZigMove`, `LineMove`, `GlitchMove`,
  `HStart`, `PauseStep`, `LungeStart`, `LungeStep`).
- **Armadilha:** o editor caiu e foi reaberto; o vigia `ed_watch.py` precisa ser religado a cada abertura (sem
  console: ponha um `BP_PyRunner` com `Cmd` = `py "<projeto>/Tools/ed_watch.py"`, rode o Simulate e apague o ator).
- **Atalho de teste `bBehindTest` (2026-12-16, ligado no mapa, ESTADO DE TESTE):** na instância `StreetFinale`,
  2 s depois do Play põe o jogador no meio da rua (`Center`) olhando para o sul (yaw −88) e dispara o fim do
  apagão: ela já aparece 1 m atrás (pula a caminhada e a corrida). Ligar/desligar: `Tools/finale/behind_test.py`
  com `ON=True/False` (ligar desliga o `bFinaleTest` e vice-versa). Função `BehindTestStep`. Variável bool do BP:
  no DSL é `$BehindTest` (o `b` some; `$bBehindTest` não existe).
- **Avanço de frente (2026-12-16, depois do teste do usuário: "muito de ladinho"):** na pose do empurrão o pulso
  deixava o rosto virado ~38° para o lado. Medido no Simulate (pose do avanço, câmera em (1737, 201, 162)):
  `HeadYaw` 38 deixa o olhar paralelo ao eixo da câmera (0,00; −0,99), e `LungeReach` x 27,2 recentra os olhos.
  Agora `LungeHeadYaw` 38 é aplicado no `LungeStart` (também em `HYaw`/`ScanTgt`, para o `DoStep` manter),
  `LungeReach` (27,2; −18,5), `LungeNear` 62 (rosto a ~27 cm) e `LungeLift` 4° (com 9° a câmera olhava o rosto
  de baixo). Fotos: `lunge_front_s.jpg` (Simulate) e `v6_lunge.jpg` (Play).
- **Fim por tempo/distância refeito (2026-12-16, pedido do usuário; testado no Play):** a cabeça pelo ombro saiu.
  Agora, aos 70 s ou a 7 m, o controle trava e ela aparece **no canto do olho** (`ShoulderStart`/`PeekPlace`):
  lado sorteado, a `PeekDist` 170 cm, deslizando de `PeekAng0` 55° (fora da vista) até `PeekAng1` 41° (beira da tela)
  em `PeekIn` 1,4 s, de frente para ele, olhos acesos no canto. Fica `PeekHold` 1,1 s; aí o personagem **vira
  sozinho** para ela em `PeekTurn` 0,45 s (curva suave, câmera sobe até `PeekPitch` 4°) e dispara o mesmo
  `LungeStart` de quando ele olha para trás. As variáveis `Shoulder*` (menos `ShoulderT`) ficaram sem uso.
- **Física do cabelo nos saltos:** teletransportar a caçadora (atrás do jogador, para o canto, para a frente)
  fazia o cabelo com RigidBody voar e cobrir o rosto. `HairReset` chama `ResetAnimInstanceDynamics`
  (`ResetPhysics`) em todos os `SkeletalMeshComponent` dela, depois do salto, em `BehindStart`, `ShoulderStart`
  e `LungeStart`. Script dos valores: `Tools/finale/stage5c.py`. Foto: `v7_peek2.jpg`.
- **Fim por tempo/distância, segunda versão (2026-12-16, pedido do usuário: "só uma parte da cabeça, não do
  corpo"; testado no Play):** o corpo fica `PeekDist` 55 cm **atrás da câmera** (posição pela câmera, não pelo
  pawn: a câmera fica à frente da cápsula e a cabeça entrava demais), olhando para o mesmo lado; só a cabeça na mão
  entra na beira **direita** da tela: `PeekHeadYaw` −90 (rosto para a câmera), `HeadJig` de `PeekJig0` (−30; 40,
  fora da vista) até `PeekJig1` (−17; 50) em `PeekIn` 1,3 s, altura `câmera − z dela − PeekEyeH` 201 (olhos 5 cm
  abaixo da câmera). Medido no Simulate: (−13,4; 52) põe os olhos a 47° do centro (`peek1_s.jpg`); no Play aparece
  meia cabeça com um olho aceso (`v8_peek2.jpg`). Fica `PeekHold` 1,3 s; aí ela some e o personagem **vira para
  trás sozinho** (`PeekTurnAng` 150° em `PeekTurn` 0,5 s) e vem o mesmo `LungeStart` (que agora também a mostra).
  Valores: `Tools/finale/stage5d.py`.
- **Ajuste seguinte (2026-12-16, teste do usuário: "só apareceu o cabelo" e "flicada devagar"):** `PeekJig1`
  (−10; 53), que mostra meio rosto com os dois olhos na beira direita (`v9_peek.jpg`); com (−17; 50) só aparecia
  cabelo. Avanço mais rápido: sem pausa (`LungeHold` 0), começa a `LungeFar` 115 cm e chega em `LungeMove` 0,1 s com
  curva que já sai rápida (1 − (1 − a)²; antes era a², que começava devagar); `LungeGrab` 0,3 s; virada
  `PeekTurn` 0,35 s. **Armadilha:** o `LungeStart` lia a direção da câmera, que atrasa um quadro da rotação do
  controle; com o jogo lento a virada automática acabava antes e o avanço saía para o lado. Agora, no fim pela
  espiada (`PeekSide` 1), ele usa o ângulo final da virada (`PeekY0 + PeekTurnAng`). `Pawn|GetControlRotation`
  devolveu 0 no DSL (há dois nós com esse nome).

## Volta ao fluxo normal (2026-12-16)
A pedido do usuário: `bBehindTest` e `bFinaleTest` desligados e `WalkOutTest_TEMP` fora da cena; `BP_GameClock.DebugStartMinutes` 0. A `TEMP_Cacadora` ficou (é a caçadora que a cena usa, escondida no começo do jogo). **Ligada ao fim real da demo (mesmo dia):** função nova `ArmCheck` (chamada no começo do `TrigStep`): enquanto
`bArmed` é falso, lê o `Stage` do `BP_DemoEnding` e arma quando chega a 8 (o Estranho saiu e a porta ficou aberta).
Gerada também pelo `Tools/finale/finale_dsl.py`. Testado no Play: jogador na calçada, `Stage` 8 posto só no mundo do Play
→ armou, 6 s fora → `Begin`, e a cena correu até ela ficar atrás dele (fase 5/6). Falta o teste do usuário jogando
os 7 dias inteiros (~80 min reais sem SaveGame).
