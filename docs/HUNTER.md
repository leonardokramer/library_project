# Caçadora (monstro do susto final da demo)

## Conceito (2026-12-02, conversa com o usuário)
- Mulher **muito alta e muito magra**, braços e dedos compridos. Não é o monstro de papel: é uma **caçadora do lado de fora**,
  que está na névoa para caçar o jogador e levá-lo de volta para a livraria.
- **Cabelo muito comprido**, caindo por cima das coisas, com movimento quando ela corre atrás do jogador (sem pesar).
- **Olhos vermelhos brilhando.** **Roupa rasgada.** Pele **não** é de papel (outra lore): algo da rua/da névoa.

## Estado (2026-12-02, primeira versão; falta o teste do usuário)
- `MHC_Hunter` em `/Game/Library/Characters/Metahumans/Hunter/` (fora do git, como Customers/Protagonist).
  Criado por `Tools/mh_hunter.py [A] [B] [k]` (padrão Jelena, Celeste, 0,5: rosto Jelena afinado para longe do rosto cheio
  da Celeste) com o editor no `/Engine/Maps/Entry`; montado com `Tools\mh_build_all.ps1 -Names Hunter` (o `mh_build.py`
  agora usa a pasta Hunter). Saída: `Hunter/MH_Hunter/BP_MH_Hunter`.
- **Corpo:** 2,17 m (Height no limite), gordura, músculo e circunferências no mínimo, braços e pescoço no máximo,
  `Masculine/Feminine` −1,4. Por cima, o `ABP_LongMonster_PostProcess` (braços, dedos e pescoço mais longos, ombro
  direito mais baixo) no `PostProcessAnimBlueprint` da `SKM_MHC_Hunter_BodyMesh`.
- **Visual:** `Tools/hunter_look.py` (rodar de novo depois de cada rebuild): pele cinza-azulada pálida e úmida (parâmetros
  "Post-Bake" dos MIs), olhos com `M_HunterEyeGlow` (`/Game/Library/Materials`, íris vermelha emissiva por distância ao
  centro da UV; `Radius` 0,12, `Intensity` 40), cabelo preto (`hairMelanin` 1) e simulação do groom ligada.
- **Cabelo provisório:** `Hair_L_Straight` do MetaHuman (vai até o meio das costas). Roupa provisória: `WI_KhaosMDF503`
  (top + calça), que não combina.

## Segunda rodada (2026-12-02, depois do pedido "assassina, suja de sangue, rasgada")
- **Expressão:** `ABP_HunterFace` (`/Game/Library/Characters/Metahumans`, cópia do `ABP_StrangerFace`) com curvas de rosnado
  maléfico: sobrancelhas abaixadas e juntas, nariz franzido, lábio de cima levantado (dentes à mostra), canto esquerdo puxado
  (sorriso torto), sem `eyeCheekRaise` (com ele o sorriso fica simpático). `Tools/hunter_face.py` grava as curvas e liga no
  `Face.AnimClass` do `BP_MH_Hunter`.
- **Pele com feridas:** `M_HunterSkin` (`/Game/Library/Materials/Hunter`, `Tools/hunter_skin.py`). Usa os **mesmos nomes de
  parâmetro** dos MIs baked do MetaHuman (`Basecolor Baked VT`, `Normal Baked VT`), então basta trocar o pai dos 3 MIs de pele
  da montagem. Feridas de `T_HunterWounds` (`Tools/hunter_wound_texture.py`: R corte, G halo, B hematoma, A sangue seco) em
  triplanar na **posição pré-skinning** (presas ao corpo, sem UV), `WoundTile` 45 cm. Cores escuras: com halo claro os
  arranhões pareciam fitas vermelhas.
- ⚠️ **Nó Custom com `Tex.Sample` não compila no ray tracing/path tracing** ("Opcode Sample not valid in lib_6_6"): use
  `#if RAYHITGROUPSHADER ... SampleLevel(..., 0) #else Sample #endif`.
- **Roupas na Fab (2026-12-02, nada comprado):** nada grátis com cara de assassina. Pagas que combinam:
  "Horror Blood-Stained Realistic Dress for MetaHuman" (R$ 27,91 pessoal), https://www.fab.com/listings/b231c654-09ff-45ff-8d8c-706d64a19f86 ;
  "Realistic Trench Coat Long Black Outfit" (R$ 55,87), https://www.fab.com/listings/28afc57b-7440-4630-b536-7d1580773fa1 ;
  "Blood Horror Texture - Editable MetaHuman" (pele do rosto com sangue, R$ 61,47), https://www.fab.com/listings/281e1d84-7c18-482d-bcbe-15a426b56e80 .
- **Concepts que o usuário mandou:** o favorito é "the Killer" (túnica listrada longa até o chão, cabelo preto cobrindo o
  rosto até os joelhos, braços longos ensanguentados, **dois pares de braços**). Rosto rachado e seco, boca ensanguentada.

## Aprendizados
- **Medidas de corpo por Python funcionam:** `set_body_constraints(ch, cons)` + **`commit_body_state(ch)`** (um argumento só).
  O `mh_stranger.py` antigo chamava `commit_body_state(ch, get_body_state(ch))` dentro de um `hasattr` que nunca era verdadeiro,
  por isso o corpo do Estranho nunca mudou. Faixas: `get_body_constraints(ch)` devolve `min_measurement`/`max_measurement`.
- **Roupa e cabelo por Python:** `col = ch.internal_collection`, `key = col.try_add_item_from_wardrobe_item('Hair', wi)`,
  `col.default_instance.set_single_slot_selection('Hair', key)`. Os `WI_` de cabelo ficam em
  `/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/` (o mais comprido e liso: `WI_Hair_L_Straight`).
- **Olhos:** override de material na instância e até no asset do rosto **some em jogo** (o MetaHuman reaplica os MIs).
  O que funciona: trocar o **pai** dos `MI_EyeL_Baked`/`MI_EyeR_Baked` da própria montagem.
- ⚠️ **Não chame `AutomationLibrary.take_high_res_screenshot` pelo vigia (`ed_watch.py`):** travou o editor (thread do jogo
  parada para sempre). Use `Tools/town_shot.py` (`run(shots, w, h, delay)`, fila no tick do Slate).

## Cena de teste (ESTADO DE TESTE, salvo no mapa; desfazer com `Tools/hunter_test.py clean`)
- `TEMP_Cacadora` (`Gameplay/Hunter`) parada no meio da rua em (1850, −150), de frente para a porta, em idle.
- `WalkOutTest_TEMP` de volta (`Gameplay`): porta aberta, `maxCustomers` 0, sem susto da porta, relógio travado em 21:59
  (`StopAt` 1319, com `BP_GameClock.DebugStartMinutes` 1319).
- `DemoEnding.bForceNight` **falso** (sem o evento do fim nem o Estranho). Os sustos não nascem no dia 1.

## Próximos passos propostos
1. **Cabelo de verdade (comprido até a cintura ou o chão):** groom próprio feito no Blender (curvas → Alembic → `GroomAsset`)
   preso à cabeça, com a física do groom (simula só as guias, barato). Alternativa mais leve: malha de cards com ossos e
   física no AnimBP. Medir custo com o `BP_PerfDriver`.
2. **Roupa rasgada:** vestido/camisola longa feito no Blender com bainha rasgada e furos, pesos copiados do corpo (mesmo fluxo
   das páginas do monstro), ou recorte por máscara de opacidade numa roupa do MetaHuman.
3. **Pele:** decidir a lore (afogada? da névoa? queimada de frio?) e pintar sujeira, veias e pés/dedos escuros.
4. Animações dela (andar curvada, correr de quatro?) e o susto em si.

## Terceira rodada (2026-12-02, noite): roupa em camadas
- Feito: cópia v1 (`Hunter/v1`: `MHC_Hunter_v1`, `M_HunterSkin_v1`, `ABP_HunterFace_v1`; fotos `Saved/HunterTex/v1_*.png`).
- `MHC_Hunter` remontado **sem a roupa casual** (o MetaHuman apagava a pele debaixo dela); olhos, pele e expressão reaplicados (`hunter_look.py`, `hunter_skin.py`, `hunter_face.py`).
- Sangue no rosto (órbitas, lágrimas, boca e queixo): `Tools/blender/hunter_face_blood.py` → `T_HunterFaceBlood` (UV do rosto), parâmetro `FaceBlood` no `M_HunterSkin` (padrão `T_BlackLinear`; a `Black` da engine é sRGB e derruba o material).
- Vestido único (`Tools/blender/hunter_robe.py` → `SKM_HunterRobe`, `M_HunterRobe`) ajustado e com mangas curtas; está na cena de teste (`TEMP_CacadoraRobe`, mesma idle do corpo).
- **Roupa em camadas no jogo (feito, 2 rodadas com o crítico: 5 → 6,5 roupa, 5,5 → 6 personagem):** `Tools/blender/hunter_outfit.py` (Blender, precisa do corpo exportado em `Saved/HunterRobe/src/HunterBody.fbx` por `Tools/ue_export_body.py`) gera `SKM_HunterOutfit.fbx` + o atlas FX (raw → PNG com Pillow); `Tools/hunter_outfit_ue.py` importa a malha (`/Game/Library/Characters/HunterProps/SKM_HunterOutfit`), as texturas e os 5 materiais `M_HunterCloth_*` (texturas de tecido dos MetaHumans da Fab só referenciadas). O `hunter_test.py` veste a caçadora com ela (`TEMP_CacadoraRobe`).
  - Rodada 2: saia em coluna (`FLARE` 0,035) com 14 tiras verticais na barra; manga sem bufante (continua curta, pedido do usuário); sobressaia aberta de −1,55 a −0,2 rad; dois jatos grandes no corpete e na manga direita, mão arrastada na coxa direita (`uwipes`), 3 arrastos na sobressaia, barra encharcada irregular; linho (0,13; 0,115; 0,09), corpete (0,03; 0,006; 0,005), ataduras sujas.
  - **Lingerie do MetaHuman no colo:** as "alças cinzas" eram a roupa íntima assada na cor da pele (corpo **e** cabeça, que inclui pescoço e colo). O `M_HunterSkin` troca, onde a cor assada tem pouca saturação e é clara, por `CleanFill` (`CleanStr` 1 nos MIs do corpo e do rosto; nó Custom com `CleanSatT` 0,22 e `CleanSatK` 12).
  - **Correções depois do teste do usuário (2026-12-02):** a roupa tocava a própria idle e não recebia o alongamento de braço do post-process do corpo (atadura e barra das mangas ~15 cm acima do pulso, "soltas"): agora `SetLeaderPoseComponent(body)` (o ator final deve fazer o mesmo). Barra das mangas com rasgado macio (ruído suave + 2 entalhes arredondados; o deslocamento aleatório por coluna fazia espetos). Cinto e fivela assentados por raio radial na camada mais externa (`outer_r`/`belt_r`, máximo num arco para não afundar nas pregas); sobressaia sempre ≥ 6 mm fora das dobras da bata. Ainda: a ponta aberta da sobressaia fica um pouco dura. ⚠️ O `hunter_outfit.py` leva **~45–65 min** (o atlas FX em 4096 é a parte lenta; rode em segundo plano).
  - **Falta (crítica da rodada 2):** respingos do peito parecem adesivos (bordas suaves, alongados, satélites, escorrer para baixo, gradiente molhado→seco, mão seca nas mangas); trama da blusa ainda parece tricô fino e há um xadrez de repetição nas mangas; corpete ainda alaranjado sob a luz de sódio; e a presença: pescoço e braços mais compridos, ombros estreitos, cabelo comprido sobre o rosto, braços extras e uma pose (cabeça inclinada, braços meio erguidos).
- Armadilhas: script com `create_asset` rodando durante o Simulate abriu o diálogo "Overwrite" (rodar fora do PIE); `mesh.materials` só muda montando `SkeletalMaterial` novos; o editor fecha sozinho quando aberto com `-ExecutePythonScript` (abrir normal e ligar o vigia pelo console). **Importar malha e compilar materiais com a `L_Library` aberta derrubou a GPU (`DXGI_ERROR_DEVICE_HUNG`)**: faça no `/Engine/Maps/Entry` e só volte para a `L_Library` para fotografar. A primeira saída de um TextureSample é RGB: máscara de alfa precisa da saída `RGBA` (o `msk` do `hunter_outfit_ue.py` já faz isso).

## Quarta rodada (2026-12-13): cabelo comprido, braços extras e roupa encaixada no Play
- **Roupa em pose de montagem no Play (bug do teste do usuário):** o `SetLeaderPoseComponent` feito pelo editor **não é salvo no mapa**. Agora cada peça é um `BP_LeaderFollower` (`/Game/Library/Characters/HunterProps`, filho de `SkeletalMeshActor`): preso ao `Body` da caçadora, no BeginPlay faz `SetLeaderPoseComponent(pai)`. Conferido no Play de verdade (roupa, cabelo e braços com `leader = Body`). O ator final da caçadora deve fazer o mesmo.
- **Cabelo e braços:** `Tools/blender/hunter_hair_arms.py` (Blender, ~15 s; precisa de `HunterBody.fbx`, `HunterFace.fbx` e `SKM_HunterOutfit.fbx`; o rosto se exporta com `ue_export_body.py` e `/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/Face/SKM_MHC_Hunter_FaceMesh`) → `Tools/hunter_hair_arms_ue.py` (rodar no `/Engine/Maps/Entry`).
  - `SKM_HunterHair`: ~460 cards (18 pontos, 3 colunas, levemente curvos), raízes sorteadas por direção (raio de fora até o crânio), queda com gravidade e ruído, colisão com rosto, tronco, roupa e braços extras. Até a cintura atrás, até o peito na frente, uma fresta sobre o olho esquerdo dela. Pesos: `head` acima de 1,93 m, `spine_05`/`spine_04` abaixo. Material `M_HunterHair` (máscara, dois lados, atlas `T_HunterHair` de 8 colunas; a máscara cresce com a distância (`NearBoost` 1,15 + profundidade/`BoostDist` 350) porque os mipmaps apagavam os fios finos de longe).
  - `SKM_HunterArms`: cópias dos braços dela (12 % mais compridos, mãos 8 % maiores), pele `MI_Body_Baked_VT` (mesmas UVs). Pose calculada no script (IK de 2 ossos, torção do antebraço interpolada até a mão, dedos dobrados em volta do pescoço, palma empurrada até encostar). Saem das omoplatas (o toco fica 3 cm dentro das costas), cotovelos para fora, mãos fechadas na garganta. Pesos: mãos em `neck_01`/`neck_02` pela altura, antebraço misturando com `spine_05`, braço em `spine_05`/`spine_04`.
  - O cabelo do MetaHuman (`Hair`, groom) fica escondido na cena de teste (`hunter_test.py`).
- **Armadilhas:** a malha do rosto exportada vem com os índices de material trocados (os dentes cobrem o crânio): não filtre por material. Os vértices do rosto se concentram na face (poucos na nuca): sorteie raízes por direção. Os nomes dos dedos do pé começam igual aos da mão (`indextoe_01_l`, `ringtoe_02_l`): filtre por `nome + '_'`, senão "mãos" aparecem no chão. No Blender, importe o corpo com `ignore_leaf_bones=False` para ter `head` e as pontas dos dedos.
- **Foto do Play:** com o PIE rodando, um script pelo vigia pega o mundo do jogo (`UnrealEditorSubsystem.get_game_world`), move o pawn e a `ControlRotation` até a caçadora, e o `CaptureEditorImage` fotografa a janela (base64 → `Saved/TownShots/p_*.jpg`).
- **Crítico, rodada 4:** personagem 7 (era 6), cabelo 7, braços extras 4. Forte: o rosto atrás da cortina de cabelo com um olho vermelho. Falta, por impacto: (1) braços extras visíveis de frente (por cima dos ombros, na frente da garganta, mais finos e compridos que os dela, cotovelos para trás e para cima, abrir o cabelo no pescoço; de costas parecem os braços dela erguidos); (2) pele dos braços extras cinza como o rosto (hoje mais rosada) com hematomas, sujeira e sangue perto do pescoço; (3) cabelo: tufo duro no topo (3–5 cm), mais variação de largura, mechas molhadas juntas, fios soltos, mais peso atrás; (4) fresta do olho mais irregular, o outro olho brilhando fraco; (5) pose: cabeça inclinada 10–15°, ombros curvados, dedos dos braços extras apertando devagar; escurecer saia, mangas e o colo.

## Quinta rodada (2026-12-13): braços extras na frente da garganta
- **Pose nova** (`Tools/blender/hunter_hair_arms.py`): toco mais alto nas omoplatas, cotovelos para trás e para cima (pontuação `ZEL` 1,94 e `E.y` > 10 cm atrás), antebraços por cima dos ombros, mãos na frente da garganta (punho em 64°/66°, palma em 24°/26° a partir da frente), mão esquerda mais alta que a direita. Braços 20 % mais compridos (`K_ARM` 1,2) e mais finos (`THIN` 0,78, o pulso alarga até a mão para não ter degrau). Os ossos corretivos do pulso (`wrist_inner/outer`) entram como antebraço (antes ficavam buracos).
- **Cabelo abre no pescoço:** as mechas da frente são empurradas para os lados entre 1,52 e 1,93 m (10 % continuam cruzando); a faixa da garganta tem peso em `neck_02`.
- **Pele:** `MI_HunterArms` (filho do `MI_Body_Baked_VT`, mais cinza: `SkinTint` 0,30/0,31/0,34, `Desat` 0,9, mais hematoma e sangue).
- **⚠️ Armadilha grande: o pescoço do jogo não é o do FBX.** As mãos coladas na pele no Blender ficavam **dentro/atrás** do pescoço no jogo, com qualquer peso (`neck_01/02`, `head`). Motivos: a idle inclina o pescoço ~8–10 cm para a frente e o pescoço do rosto engrossa/avança além dos ossos. O que resolveu:
  1. **Braços no esqueleto do rosto:** `SKM_HunterArmsFace` (importado de `SKM_HunterArms.fbx` com `Face_Archetype_Skeleton`; o antigo `SKM_HunterArms` ficou sem uso, apagar pelo Content Browser), com as mãos copiando os pesos da pele do pescoço mais próxima (ossos `FACIAL_*Neck*`, sem dentes/língua/lábios). O seguidor fica preso ao componente **`Face`** (`hunter_test.py`, coluna de líder em `PARTS`).
  2. **Folga medida:** mãos 3,5 cm fora da pele exportada (`GAP`), dedos 2,2 cm (`FGAP`) e 3 cm à frente (`FWD`). No Blender as mãos parecem soltas; no jogo apertam a garganta.
  - Como medir: Simulate, esconder cabelo/roupa e fotografar só o rosto e só os braços da mesma câmera, depois sobrepor (`Image.blend`).
- **Cuidados do fluxo:** carregar a `L_Library` de novo (sem salvar) desfaz o `hunter_test.py`: salve o mapa logo depois de rodá-lo. Reimportar com outro esqueleto exige asset novo (nunca troque o esqueleto de uma malha existente).
- **Crítico, rodada 5:** personagem 7,5 (era 7), braços extras 5,5 (era 4). Agora leem como membros separados; o close com a mão apertando a garganta pela fresta do cabelo é a melhor imagem até aqui. Falta, por impacto: (1) pegada: dedos finos, longos e dobrados, nós ossudos, pontas afundando na garganta, vãos escuros entre os dedos, polegar pelo lado (hoje parece uma luva); (2) de costas parecem duas hastes: dobra de cotovelo visível, antebraço afinando até o pulso, raiz 20 % mais fina, pose assimétrica; (3) material: mais cinza e sujo nas dobras, feridas, cicatriz escura ou pano rasgado na raiz, sangue onde os dedos apertam.

## Rodadas 6–9 (2026-12-13, noite; falta o teste do usuário)
- Notas do crítico: R6 7,5/6,5 · R7 8/6,5 · **R8 8,5 (personagem) / 7 (braços)**. R9 feita e ainda não fotografada nem enviada ao crítico.
- Braços extras assimétricos: o esquerdo aperta a garganta e o direito arranha o rosto sobre o olho direito. Os parâmetros por braço ficam em `ARMP` (`fwd` compensa o rosto, que no jogo fica 9–13 cm à frente do exportado; `zmax` e `kup` deixam o cotovelo direito baixo e caído). Há o osso do cotovelo (olécrano) e as mãos estão 13 % maiores (`K_HAND` 1,22).
- Por cor de vértice (`M_HunterSkin`): R pinta a cicatriz na raiz, G pinta o sangue.
- `ABP_HunterPostProcess` (cópia da variante comprida) leva a postura: clavículas para a frente, pescoço e cabeça inclinados, antebraços dobrados, dedos em garra. **Não gire a coluna (spine_04/05):** os braços extras seguem o `Face` e as mãos ficariam atrás do pescoço.
- Movimento: o EventGraph calcula `HeadRot` (balanço lento com seno e trancos raros, por potência 10) e o liga ao ModifyBone da cabeça. As mãos extras acompanham o movimento.
- Roupa (R9): manchas claras gastas perto dos rasgos (`Worn*`) e sangue seco na barra (`Hem*`), em `hunter_outfit_ue.py`.
- ⚠️ Nunca importe com o Play rodando: uma caixa "Overwrite Existing Object" fica escondida atrás do editor e trava o MCP (o vigia de scripts continua respondendo). Para destravar, feche a caixa (Cancelar).
- **Rodada 9:** crítico deu 8,5 / 7 (sem mudança).
- **Rodada 10 (2026-12-14):** feita, mas não foi mandada ao crítico porque chegou feedback do usuário: o cabelo cobria as mãos e as roupas e o cabelo pareciam duros.
  - **Braços:** os tocos saem mais baixo nas costas, em `cpt` z 1,58 (esquerdo) e 1,52 (direito; x 0,13, porque com 0,17 o raio passava pelo vão e errava o corpo). O cotovelo fica mais aberto e para fora (`EXW` 0,46 e 0,44). As mãos aumentaram: `K_HAND` 1,45. A pele ficou mais escura: `SkinTint` 0,2.
  - **Cabelo:** 16 mechas na frente. As 2 mechas grossas ficam a 0,20 do centro e a franja abre no pescoço a partir do z 2,03 (`tgt` 0,21). Agora as mãos aparecem de frente.
  - **Olhos:** `M_HunterEyeGlow` com `Intensity` 90.
- **Fotos sem passar imagem pelo MCP:** `HighResShot 1` pelo `execute_console_command` no mundo do PIE, chamado pelo vigia. O arquivo vai para `Saved/Screenshots/WindowsEditor`.
- **Pendente:**
  - movimento do tecido e do cabelo ao andar (proposta: cadeias de ossos e o nó RigidBody no AnimBP);
  - na vista 3/4 o cabelo ainda cobre a garganta.

## Sexta rodada (2026-12-14): física no cabelo e na saia, mãos presas ao pescoço

**Física com ossos (RigidBody):**
- O cabelo e a saia ganharam cadeias de ossos: 8 cadeias de 3 ossos no cabelo (pai `head`) e 10 na saia (pai `pelvis`).
- Ficam no esqueleto próprio `SK_HunterPhys` (`SKM_HunterHairPhys`, `SKM_HunterOutfitPhys`), animadas pelo `ABP_HunterPhys`: CopyPoseFromMesh do corpo → RigidBody em WorldSpace → saída.
- Ordem dos scripts:
  1. `Tools/blender/hunter_phys.py` (Blender);
  2. `Tools/hunter_phys_ue.py` (watcher, no `/Engine/Maps/Entry`);
  3. `Tools/hunter_phys_bodies.py` (pelo `ProgrammaticToolset.execute_tool_script`);
  4. `Tools/hunter_phys_joints.py` (watcher).
- As peças com física são `SkeletalMeshActor` com o AnimBP próprio (`hunter_test.py`, `PARTS` com 4 campos), não `BP_LeaderFollower`.
- Custo: 54 corpos simulados, sem colisão com o mundo.

**Armadilha das juntas:**
- O `AddConstraint` do toolset põe os frames da junta na origem de cada corpo, e o Python não consegue mudar esses frames.
- Com cadeias "normais" (cada osso começando na ponta do anterior), a junta linear travada puxava tudo para a origem do pai: o cabelo embolava e a saia sumia.
- **Solução:** cadeias em leque. Os 3 ossos de uma cadeia nascem no mesmo ponto (a raiz), com a mesma orientação, e cada cápsula fica centrada no meio do seu terço (`mid_cm`). Assim os frames padrão já batem com a pose de referência.
- Valores atuais: junta linear travada, ângulo limitado, mola SLERP de orientação que volta à forma de repouso. Cabelo: 30°/10°, rigidez 110, amortecimento 5. Saia: 22°/8°, rigidez 150, amortecimento 8.

**Mãos no pescoço:**
- As mãos copiam os pesos da pele do pescoço, então já seguem o pescoço comprido e inclinado do jogo.
- O deslocamento para a frente medido antes no Simulate (`FWD`, `fwd` 0,13 na mão direita) era somado duas vezes e deixava as mãos soltas, na bochecha. Foi zerado.
- As duas mãos agora estrangulam: a esquerda logo abaixo do queixo (`Z_N1` + 8,5 cm), a direita mais baixa (`Z_N1` + 1 cm).
- Conferido no Play de 6 ângulos, sem o cabelo.

⚠️ **Nunca importe com o PIE rodando:** o diálogo "Overwrite Existing Object" (`M_HunterHair`) trava o editor (aconteceu de novo). Feche com Cancel e repita no Entry.

**Crítico, rodada 11:** personagem 8,5, braços 7,5. Pedidos:
- cabelo em mechas grossas e molhadas (hoje abre em leque de fios);
- saia mais presa à perna;
- 4 braços legíveis a 3 m.

**No viewport do editor (fora do Play):**
- O `BP_LeaderFollower` agora também liga a cópia de pose no Construction Script. Antes, no editor, os braços extras ficavam na pose de montagem enquanto o corpo mostrava o pescoço comprido e inclinado, e as mãos atravessavam o pescoço.
- O cabelo e a saia com física (`ABP_HunterPhys`) só ficam certos no Play. No editor aparecem abertos em leque, mesmo com `set_update_animation_in_editor`.

## Sétima rodada (2026-12-14, tarde, sem supervisão): mãos presas ao pescoço do corpo, cabelo em mechas

**Mãos na pose parada:**
- No Play, os ossos faciais do pescoço (`FACIAL_C_AdamsApple` e outros) ficam parados enquanto `neck_02` e `head` se mexem (medido com `get_socket_location` no Play). As mãos presas a eles ficavam paradas e o pescoço atravessava.
- Agora cada peso `FACIAL_` vai para o ancestral do corpo mais próximo (`body_anc` no `hunter_hair_arms.py`). As mãos seguem `neck_01`/`neck_02`/`head`.

**Cabelo:**
- Os fios espetados que pulavam vinham dos pesos por segmento: os 3 ossos de uma mecha giram em torno da raiz (cadeia em leque), e a troca brusca de osso rasgava o card.
- Agora o peso é uma mistura quadrática ao longo da mecha inteira, (1−u)², 2u(1−u), u² (`hunter_phys.py`). A saia também mistura entre os 2 setores vizinhos, então não sobram abas soltas.
- 686 fios, mais largos, agrupados em 22 mechas-guia (20 % soltas). A abertura na garganta é refeita depois do agrupamento (`PW` 0,2).
- O cabelo tem 12 cadeias e só um corpo cinemático minúsculo na cabeça. Os colisores de cabeça, pescoço e costas encostavam no cabelo parado e o chutavam.
- Juntas: cabelo 18°/8°, rigidez 180, amortecimento 12; saia 18°/6°, 220, 14.

**Mudanças de aparência:**
- Material do cabelo molhado: rugosidade 0,45, especular 0,4.
- Braços extras mais claros (`SkinTint` 0,36), mãos com `K_HAND` 2,1, afinando até o pulso (`ROOT_THIN` 0,72, `WRIST_THIN` 0,4).
- Braço direito mais comprido (`kup` 1,5): o cotovelo subiu para 1,77 m.
- Linho com valor médio (0,105).

**Pipeline completo:** `hunter_hair_arms.py` (Blender) → `hunter_phys.py` (Blender) → `ld0` → `hunter_hair_arms_ue.py` → `hunter_outfit_ue.py` → `hunter_phys_ue.py` → `ld` → `hunter_test.py` → salvar o mapa. Se o número de cadeias mudar, rode `hunter_phys_bodies.py` e `hunter_phys_joints.py`.

**Crítico, rodadas 12–16:** a personagem parou em 8,5 e os braços extras em 7,5, sem aprovação. O que falta pede mudança de desenho, não ajuste fino:
1. Na vista de lado, o braço extra termina "em ponta": a mão fica atrás do cabelo, do outro lado do pescoço. Precisa de uma pose em que pelo menos uma mão fique à vista de lado (por exemplo, agarrando a nuca ou o topo da cabeça).
2. A 2–3 m o estrangulamento não se lê. Faltam contraste (pescoço e sombra sob o queixo mais escuros) e uma silhueta de 4 braços vista de frente.
3. Um leve tremor nos braços extras (eles não têm animação própria).

**Viewport do editor:** o `BP_LeaderFollower` também copia a pose no Construction Script. O cabelo com física só fica certo no Play.

## Oitava rodada (2026-12-14, tarde): caçadora com cabelo e roupa nativos do MetaHuman
O usuário achou a versão do Blender (cabelo em cards, braços extras, roupa em camadas) de qualidade mais baixa que os NPCs. Decidimos ficar no MetaHuman nativo (o Tripo foi descartado: malha e textura de IA não aguentam o close, sem rosto animado). A roupa paga da Fab foi recusada (sensual ou cara); usamos o que já existe no projeto.
- **Cabelo:** `Hair_L_StraightBangs` (franja até os olhos), preto (`hairMelanin` 1). **Física:** `Tools/hunter_hair_sim.py` liga a simulação do groom da montagem e amacia (`bend_stiffness` 0,002, colisão ligada). Sem ela o cabelo ficava preso à cabeça e "espetava" quando ela inclinava (o `hunter_look.py` ainda aponta para o `Hair_L_Straight`).
- **Roupa:** gola alta sem manga (`WI_SleevelessTurtleneck`) + `WI_OA_Cargopants` + `WI_OA_Boots`, escolhidas por `Tools/hunter_native.py` (vários itens no slot Outfits: `try_add_slot_selection(MetaHumanPipelineSlotSelection)`).
- **Envelhecimento:** `Tools/hunter_native_cloth.py` copia o mestre da Fab para `/Game/Library/Materials/Hunter/Native/<pacote>_<mestre>_Age` e põe um nó Custom "Age" antes do BaseColor/Roughness: sujeira por ruído (mais forte embaixo), sangue em escorridos verticais e respingos, tudo na posição pré-skinning. A calça também é **cortada** acima de `ClipZ` 133 (a cintura furava a barra da blusa; 128 abria vão nas costas, 137 mostrava a faixa na frente). As botas ficam no pai da Fab (a cópia do mestre virava manchas de oncinha), só escurecidas.
- **Armadilhas:** `PreSkinnedPosition` só existe no vertex shader (passe por um `VertexInterpolator`). Mestres com `use_material_attributes` ignoram os pinos BaseColor/Roughness/OpacityMask: o script quebra os atributos (`BreakMaterialAttributes`) e liga cada pino. Calça e botas têm um `M_fabric_simpler` cada, com o mesmo nome (o duplicado colidiu e abriu o diálogo "Overwrite" escondido atrás de outra janela: o editor congela; `%TEMP%\dlg.ps1` acha e clica). Rodar o script com o PIE ligado falha ao salvar.
- **Ordem depois de um rebuild:** `hunter_native.py` → `mh_build_all.ps1 -Names Hunter` → `hunter_pp_dup.py` → `hunter_look.py` → `hunter_skin.py` → `hunter_face.py` → `hunter_native_cloth.py` → `hunter_hair_sim.py` (no Entry) → `hunter_test.py` (na `L_Library`). O `hunter_test.py` agora não põe as peças do Blender (`BLENDER_PARTS` falso) nem esconde o groom.
- **Sobras:** `M_SleevelessTurtleneck_Master_Aged` e `M_fabric_simpler_Aged` em `Native/` são cópias quebradas da primeira tentativa, sem uso: apagar pelo sistema de arquivos com o editor fechado. As peças do Blender (`HunterProps`) ficaram guardadas.
- **Crítico (N1):** 7/10 contra o nível dos NPCs e 6/10 contra o terror. O rosto é o melhor de todas as rodadas. Falta, em ordem: roupa ainda com cara de "sobrevivente" (escurecida e com mais sangue depois disso, sem foto); pose predatória (cabeça baixa e inclinada, ombros curvos, joelhos dobrados, dedos em garra; alongar braços e pescoço mais 10–15 %); tique ou tremida no corpo; mechas sobre o rosto; feridas mais fundas no pescoço, na clavícula e nos antebraços.
- **Rodada N2 (mesmo dia):** o cabelo continuava duro porque os LODs em cards (2–4) vêm com `Simulation=Disable`/`Auto`. O `hunter_hair_sim.py` agora força `Simulation=Enable` em todos os LODs de strands e cards (não nos de malha). Agora o cabelo cai para a frente sobre o rosto. **Pose predatória** no `ABP_HunterPostProcess`, feita pelos nós existentes (valores nos pinos e nos nós):
  - `spine_04`/`spine_05` pitch 8;
  - `neck_01` (17, 0, 12);
  - `head` pitch 10, roll 4;
  - clavículas yaw ±26;
  - braços e pescoço ×1,12, dedos ×1,1;
  - garras: yaw dos dedos ×1,3.
  
  Girar a coluna agora pode, porque os braços extras saíram. Crítico: **7,5/10**. Falta:
  1. tique (balanço lento, estalos de cabeça, dedos flexionando): é o que mais falta para o 9;
  2. uma fresta no cabelo para um olho, com o brilho ~1,5× mais forte, para os olhos aparecerem a 3 m;
  3. roupa de "caçadora": camada externa escura (casaco rasgado ou correias) e tronco com valor diferente das pernas.
- ⚠️ Ao abrir a `L_Library` depois de mexer em groom e materiais, o editor compila ~1.300 shaders (a janela "Compiling Shaders" parece travamento). O `%TEMP%\wl.ps1` lista as janelas do editor.

## Nona rodada (2026-12-15, em andamento): cabeça na mão

Ideia do usuário: a cabeça solta do corpo, carregada pela mão direita, segurada **por trás** (palma na nuca, dedos abertos em garra envolvendo o crânio). Mais tarde, ela levanta o braço e "mira" a cabeça para procurar o jogador. Referências: ilustrações "mão segurando cabeça separada por trás" (3 vistas) e "apenas a mão" (garra aberta, sem cabeça).

**O que já funciona (salvo):**
- **Cabeça solta.** O componente `Face` é preso ao socket `hand_r` do `Body`. O transform é calculado por `Saved/hgrip.py` a partir de `Saved/hgrip.txt`, com os campos: ponto do rosto, ponto da mão (no espaço local da mão) e deslocamento.
- **Corte do pescoço no material.** No `M_HunterSkin` (`Tools/hunter_skin.py`), o parâmetro `NeckCut` = 137 nas MIs do rosto: borda serrilhada, aro molhado e interior escuro; o material é Masked e TwoSided.
- **`ABP_HunterFace_PostProcess`** (`/Game/Library/Characters/Metahumans/Hunter/`) é cópia do post-process do plugin e está ligado ao `SKM_MHC_Hunter_FaceMesh`. Ele trava em repouso, nesta ordem:
  - `spine_04`
  - `spine_05`
  - `neck_01`
  - as clavículas
  - os upperarms
- **Braço levantado** no `ABP_HunterPostProcess`:
  - `TwoBoneIK_0` no `hand_r`;
  - `ModifyBone_43` no pulso (Replace, espaço de componente);
  - `ModifyBone_76/77` no polegar.

**Estado ruim, a refazer:**
- **Pulso:** parece torcido, "deu uma volta". Suspeita forte: o `ModifyBone_51` (`lowerarm_r`, roll aditivo −80), posto sem querer pelo `fist.json`, e/ou o pulso em Replace sem girar os ossos de torção do antebraço.
- **Dedos:** estão fechados (70/50/20). A referência pede palma aberta e garra: dedos separados, cada articulação pouco dobrada.

**Armadilhas desta rodada:**
- **Pino exposto vence a struct.** Ao mudar um `ModifyBone`/`TwoBoneIK` por Python (export/import_text), mude também o pino (`set_pin_value`, índice 3 = Rotation "P,Y,R" e 2 = Translation; no IK, 2 = Effector e 3 = JointTarget). Senão o valor antigo continua valendo e nada muda.
- **`ModifyBone` em espaço de componente move os filhos.** A trava de um osso pai tem que vir **antes** das travas dos filhos na corrente. Com `spine_04` depois do pescoço, a cabeça desceu 45 cm.
- **Sobra pálida perto da cabeça:** era pele de trás do rosto presa a `spine_04` fora do lugar. Achada comparando cada osso do rosto com a pose de repouso (`Saved/fdev.py`).
- **Eixos da mão direita** (medidos): −X local = direção dos dedos, +Y = palma (os dedos dobram para +Y com yaw **negativo** nos nós 64–75), +Z = lado do indicador.
- **Para ver bem:** `Saved/iso.py` esconde as roupas, as pernas e o braço esquerdo. `Saved/std6.sh <nome>` tira 6 vistas fixas da cabeça com FOV 30, sem profundidade de campo. A câmera é o 1º `CameraActor` da cena, tornado móvel só no PIE.
- **Encaixe sem atravessar:** `Saved/hfit.py` + `$TEMP/sval.py` dão, por dedo, o quanto cada junta está fora do crânio (elipsoide C (0,5; 3,5; 160), R (8; 10; 10,2) no espaço do rosto; < 1 = dentro).

**Plano combinado com o usuário (fazer nesta ordem):**
1. **Só a mão, sem cabeça.**
   - Zerar a torção do antebraço (`ModifyBone_51`).
   - Orientar o pulso de modo que a torção entre antebraço e mão fique < 30°, medida em números.
   - Abrir a mão em garra: knuckle ~15–25°, meio ~25–35°, ponta ~15–20°, dedos afastados.
   - Fotos nas 3 vistas da referência "apenas a mão" (3/4 frontal, perfil, traseira), aprovadas pelo usuário.
2. **Só depois, encaixar a cabeça:** a esfera que cabe na concha da garra define onde fica o crânio. Medir a penetração e tirar as 6 vistas.
3. **Gravar no `BP_MH_Hunter`:** um `bHeadInHand` no BeginPlay, com o attach e o transform relativo.
4. **Crítico** (`ab94d3342853c1113`) e documentação.

**Passo 1 feito (2026-12-15, salvo no `ABP_HunterPostProcess`; falta a aprovação do usuário):**
- **Causa da torção:** com o `ModifyBone_51` zerado, o antebraço ficava 69° torcido em relação à mão. O pulso em Replace pede a palma para a frente e os dedos para cima, e o cotovelo do IK estava para fora. A correção é o **JointTarget do `TwoBoneIK_0`, que passou de (−60, 30, 120) para (−40, 55, 102)**. Assim o cotovelo fica à frente do peito, em (−30, 25, 115), e o antebraço sobe quase na vertical.
- **Medida (swing-twist em torno do X do antebraço):** a torção `lowerarm_r→hand_r` ficou entre −19° e −23°, com o pulso quase reto (swing 4°). A torção `lowerarm_twist_02_r→hand_r` ficou em −24°.
- **`ModifyBone_51`:** (0, 0, 0). **`ModifyBone_43`** (pulso) não mudou: (−70, −90, 90), Replace.
- **Dedos:** os dedos da idle já vêm dobrados (yaw relativo de −33 a −44 na junta da base), então o aditivo é calculado como `alvo − base`. Os valores estão em `Saved/rh_calc.py`, e a base em `Saved/rh_base.json`, medida com o aditivo zerado.
  - **Dobra final, de dedo reto (base / meio / ponta):** indicador 19–25 / 27–32 / 15–20, médio 20 / 30 / 17, anelar 22 / 32 / 18, mínimo 23 / 34 / 20. Os valores oscilam uns graus porque a idle mexe os dedos.
  - **Afastamento:** pitch nos nós `_01` = indicador −12, médio −1, anelar +1, mínimo +15. Pitch positivo leva o dedo para o lado do mínimo. Isso dá um leque de ~15°/18°/14° entre dedos vizinhos, no plano da palma.
- **Polegar:** `ModifyBone_76` = (−22,2, −15,3, 19,6), aditivo em espaço de componente, e `ModifyBone_77` = 0. A direção pedida no espaço da mão é 0,5 ao longo dos dedos + 0,72 para o lado do indicador + 0,48 para a palma (`Saved/rh_thumb.py`, que zera e mede antes).
- **Scripts:**
  - `Saved/rh_set.py` muda a struct e o pino a partir do `rh_set.json`.
  - `Saved/rh_ik.py` faz o mesmo no IK.
  - `Saved/rh_tw.py` mede a torção.
  - `Saved/rh_jang.py` mede as juntas.
  - `Saved/rh_iso.py` esconde também o rosto e o cabelo.
  - `Saved/rh_cam.py` monta a câmera na mão.
- **Fotos:** só no **PIE**, porque no Simulate a câmera do `CameraActor` não vira a vista. Ficam em `Saved/TownShots/hand/mao_v1.jpg` (3/4 frontal, perfil e traseira).

**Pulso fino (2026-12-15, corrigido e salvo):** o pulso parecia "papel dobrado" porque os ossos de torção do antebraço ficavam com a torção da idle: `lowerarm_twist_01_r` em +25° e `lowerarm_twist_02_r` em +8°, enquanto a mão, em Replace, ia para −28°. Eram 53° concentrados no pulso.
- **Correção:** os nós `ModifyBone_24`/`_25`, que já existiam na corrente de alongamento, passaram de Ignore para **Additive** em espaço de osso, com roll **+43** (`twist_01`, perto do pulso) e **+16** (`twist_02`, no meio). Agora `twist_01` fica em −20°, `twist_02` em −10° e a mão entre −20° e −40°, porque a idle mexe o antebraço. Roll positivo no nó dá torção negativa na medida do `rh_tw.py`.
- ⚠️ **Armadilha:** os ossos de torção só existem no LOD0. Com a câmera longe (o jogador no balcão, logo depois de reabrir o PIE), o `LODSync` põe o corpo no LOD2, os nós 24/25 não rodam e a medida não muda. **Ponha a câmera perto (`rh_cam.py`) antes de medir.**

**Passo 2, cabeça na garra (2026-12-15, primeira versão; falta a aprovação do usuário):**
- **Otimizador:** `Saved/rh_opt.py` (numpy, sem scipy) lê as juntas no espaço da mão (`Saved/rh_hpts.py` → `rh_hpts.json`). Ele procura a posição e a rotação do `Face` presas ao `hand_r` de modo que cada junta fique ~1 cm fora do elipsoide do crânio (s 1,03–1,12) e a palma fique na nuca, em (0,5; −7; 153) no espaço do rosto. Nenhum dedo pode cobrir o rosto.
- **Resultado:** relativo ao `hand_r`, a posição é **(146,11; 14,14; 2,03)** e a rotação (roll, pitch, yaw) **(−99,57; 86,51; −97,09)**. A matriz está em `Saved/rh_grip.json`; aplica com `Saved/rh_grip.py`.
- **Ajustes para a garra abraçar o crânio:** os dedos dobraram um pouco mais no meio e na ponta. Os alvos são indicador 18/33/22, médio 20/35/23, anelar 22/36/23 e mínimo 24/38/25. O polegar vai mais para a palma (0,45; 0,55; 0,70; `ModifyBone_76` = (−19,1; −5,7; 30,8)).
- **Penetração (`hfit.py` + `sval.py`):** nenhuma junta fica dentro do crânio (s mínimo 1,01). As pontas ficam em s 1,22–1,30, de 2 a 3 cm acima do cabelo no topo.
- **Fotos:** `Saved/TownShots/cabeca_v2.jpg` (6 vistas). Visto de frente, aparecem duas pontas de dedo acima do topo da cabeça e a ponta do polegar perto da têmpora.

**Passo 3, no Play (2026-12-15, feito; falta o teste do usuário):** o `BP_MH_Hunter` agora tem a variável `bHeadInHand`, verdadeira no CDO e na `TEMP_Cacadora`, e a função `HeadInHand`, chamada pelo `EventBeginPlay`.
- **O que a função faz:** prende o `Face` ao socket `hand_r` do `Body` com `SnapToTarget` e põe a transformação relativa (146,108; 14,144; 2,031) / `MakeRotator`(roll −99,5695, pitch 86,5135, yaw −97,0907).
- **Conferido no PIE sem script nenhum:** o `Face` fica preso ao `hand_r` e a penetração é igual à do passo 2.
- **Para desligar:** `bHeadInHand` falso.
- **Armadilha do DSL:** a variável `bHeadInHand` aparece como `Variables|Default|GetHeadinHand` (sem o "b"; confira com `find_node_types`). O enum vai entre aspas: `"SnapToTarget"`.

**Ajustes depois do 1º teste do usuário (2026-12-15, conferidos num Play novo; falta o teste do usuário):**
- **Braço mais alto e afastado:** o `TwoBoneIK_0` foi para **Effector (−55, 50, 190)** (era (−28, 40, 165)) e **JointTarget (−65, 52, 115)**. A mão fica na altura da cabeça, à frente e para fora do ombro, e o cotovelo fica em (−51, 39, 139).
  - A torção entre o antebraço e a mão fica entre −2° e −22° (a idle mexe o antebraço), com o pulso a 9°.
  - Os ossos de torção foram recalibrados: `ModifyBone_24` roll **+28** e `_25` roll **+8**. Com isso, `twist_01` fica em −5° e `twist_02` em −2°.
- **Dedos presos:** os nós 64–77 (dedos e polegar) passaram de Additive para **Replace em `BCS_ParentBoneSpace`**. Cada um recebe a rotação local média de 6 amostras da pose aprovada (`Saved/rh_sample.py` → `rh_freeze.py`; valores em `Saved/rh_frozen.json`). A idle não abre mais os dedos.
- **Cabeça presa à mão:** no `ABP_HunterFace_PostProcess`, os nós novos `ModifyBone_7` (`neck_02`) e `ModifyBone_8` (`head`) entram depois do `ModifyBone_5` e travam esses ossos em Replace no espaço de componente, numa amostra da idle:
  - `neck_02`: (0; 0,31; 143,80) / (77,74; 78,78; 83,46);
  - `head`: (0,44; 2,53; 154,21) / (82,52; 105,15; 113,42).
  - Antes, o rosto copiava o `neck_02`/`head` do corpo, e a cabeça girava solta dentro da mão. As expressões do rosto (RigLogic) continuam.
- **Corte do pescoço mais alto:** `NeckCut` foi de 137 para **188** nas duas MIs do rosto (`Tools/hunter_skin.py`, `NECK_CUT`). O `NeckCut` fica no espaço pré-skinning da malha do rosto, onde a malha vai de z 171 a 213. Com 137 o corte nem chegava na malha, e por isso aparecia o pescoço inteiro com começo de ombro. Com 188 sobra só um toco de pescoço abaixo do queixo.
- **Penetração:** o encaixe da cabeça continua o mesmo (nenhuma junta entra no crânio, s mínimo 1,02). O otimizador refeito mudou menos de 2,5 cm e 3°, então os valores do BP ficaram.
- ⚠️ **Salvar MI durante o PIE** devolve `False` (`save_asset`): pare o PIE antes. ⚠️ Um MI com parâmetro mudado leva uns 5 s no vigia (recompilação de shaders).
- **A mão acompanha a respiração (2026-12-15):** o alvo do `TwoBoneIK_0` deixou de ser fixo no espaço de componente. Agora ele fica no espaço do osso `spine_05` (`EffectorLocationSpace=BCS_BoneSpace`, `EffectorTarget` = `spine_05`), em **(40,74; 57,63; 22,50)**, que é a mesma posição (−55, 50, 190) medida na pose média de 16 amostras da idle (`Saved/rh_br.py`, `rh_ikb.py`).
  - **Movimento da mão com a idle:** 2,2 cm para cima e para baixo, além do balanço do tronco (4 cm de lado, 2,5 cm de frente). Com `clavicle_r` o movimento era de 5 cm e o `spine_03` dava o mesmo que o `spine_05`.
  - Os dedos e a cabeça continuam travados: o conjunto se move inteiro, sem a cabeça girar na mão. Torção e encaixe conferidos de novo.

**Crítico da cabeça na mão (2026-12-15):** crítico novo, sem contexto (o `ab94…` era de outra sessão e não pôde ser retomado), com as notas antigas para comparar. Fotos: `Saved/TownShots/critico_cabeca_mao.jpg` (8 vistas no PIE, rua à noite; avulsas em `cr1..cr8.jpg`, câmera por `Saved/camshot.py` com alvo `spine_03` para o corpo inteiro).
- **Notas:** personagem **7/10** (era 7,5), cabeça na mão **6/10**. A silhueta (sem cabeça, braços longos, cabeça na mão) é forte e se lê na hora; a nota caiu porque o rosto, o melhor da personagem, virou secundário e a pegada não convence de perto. Para ele, **não está pronta para a demo** como está; com os itens 1–3 resolvidos, fica aceitável.
- **Corrigir (em ordem):**
  1. Pontas dos dedos no topo da cabeça (`cr6`): parecem 3–4 tocos ou chifres rosados saindo do cabelo, curtos, sem nós dos dedos nem unhas, sem ligação visível com a mão. Ou mostrar a mão inteira (palma na nuca, dedos longos curvando sobre a coroa, 2–3× mais compridos e com juntas), ou esconder as pontas no cabelo.
  2. A mão quase nunca aparece (`cr2` e vistas de frente): a cabeça parece flutuando ou presa por ímã. A pegada na nuca precisa aparecer de pelo menos um ângulo principal (mão abaixo ou ao lado do crânio).
  3. Toco do pescoço no corpo (`cr5`): parece a gola alta cortada, um colar marrom de tecido. Falta ferida: aro vermelho escuro, interior (carne, traqueia, osso) e sangue escuro na gola e no peito.
  4. Corte sob o queixo (`cr6`): lê como escorridos de sangue, não como carne rasgada.
  5. Olhos: a franja cobre as sobrancelhas e o alto dos olhos; só aparecem dois pontos laranja, sem olhar (pedido antigo, ainda aberto).
- **Seria bom:** abaixar a cabeça ~15 cm e dobrar um pouco o cotovelo, para o peso aparecer (o braço está reto, parece um tubo); camada externa escura ou correias (tronco e pernas no mesmo marrom); na mão esquerda, curvar 1–2 dedos (hoje todos abertos por igual).
- **Pedidos antigos:** o tique continua valendo e conta mais agora (a cabeça na mão pode girar ou tremer contra o braço parado); a fresta no cabelo e o brilho 1,5× também; a camada escura também.

**Correções do crítico (2026-12-16, no jogo; falta o teste do usuário):** os 3 defeitos obrigatórios foram atacados e estão gravados nos assets.
- **Dedos e mão visível (itens 1 e 2):** falanges 1,45× (polegar 1,3×), flexão extra 01/02/03 = +34/−3/+46° sobre o `rh_frozen.json`, polegar curvado (+25° no `thumb_02`), pulso girado 18° para trás (`MB43` = −85,45/−147,95/147,95). Tudo no `ABP_HunterPostProcess` (salvo). Os valores finais estão em `Saved/fl_final.json`. O encaixe da cabeça na mão (`HeadInHand` do `BP_MH_Hunter`) passou a **(150,078, −1,463, 21,375)**, roll −137,0435, pitch 79,7422, yaw −140,2422, relativo ao `hand_r`. De 3/4 e de perfil a mão aparece inteira em garra; o rosto fica em pé e os olhos aparecem sob a franja. De frente, as pontas dos dedos ainda aparecem sobre o crânio (é o limite de uma pegada por cima).
  - **Como refazer:** edite `Saved/fl.json` (+ `fl_wrist.json`) e rode `bash Saved/fl_iter.sh` (com `TIPZ`/`TW`/`PALM` opcionais para o `fl_opt2.py`); fotos com `bash Saved/fl_shots.sh <nome>`.
  - **Aprendizados:** (1) depois de compilar o ABP, **reinicie o PIE** (no Play aberto só parte dos nós muda). (2) A ponta do dedo sai do eixo X do osso `_03` (`rh_hpts.py` grava `<dedo>_03_dir`; no Python, `Quat.get_axis_x`, não existe `get_forward_vector`). (3) A orientação da cabeça vem da mão: com a palma mais alta, a cabeça tombava 30–40°; a correção é girar o pulso para trás, e o `fl_opt2.py` tem um custo para o rosto ficar em pé (`OW`). (4) Baixar a palma para z 155 com `TIPZ` forte entortou a cabeça (custo 410–500): ficou a palma em 158.
- **Toco do pescoço (item 3):** `SM_HunterStump` (`/Game/Library/Characters/HunterProps/`, de `Tools/blender/hunter_stump.py` → `Tools/hunter_stump_ue.py`) com `M_HunterStump` (cor de vértice, `Brightness` 0,45; a pele do aro foi escurecida, porque clara parecia plástico). É o componente **`NeckStump`** do `BP_MH_Hunter`, filho do `Body`, preso ao osso `neck_02` na função `HeadInHand` (AttachComponentToComponent, KeepRelative), com relativo (−6, 0, 0), rotação pitch 65,76 / yaw 93,78 / roll −85,92 e escala (1,05, 1,05, 1,1). Ajuste rápido: `Saved/st_tpl.json` + `bash Saved/st_go.sh <nome>` (grava no template do BP, reinicia o PIE e tira 4 vistas).
  - **Armadilhas:** o Python não cria componente em ator de Play (`add_component_by_class` não existe e o componente criado por `new_object` não renderiza) nem lê o `SimpleConstructionScript`; o componente foi criado no BP com o `SubobjectDataSubsystem` e o soquete é definido no grafo. Reimportar a malha com o PIE aberto abre diálogos que travam o editor: pare o PIE antes.
- **Sangue na gola:** a blusa (`SleevelessTurtleneck_..._Age`, `BloodTop` 200) ganhou uma faixa encharcada no alto da gola, com escorridos (`Tools/hunter_native_cloth.py`, rodado no `/Engine/Maps/Entry`).
- Fotos: `Saved/TownShots/critico_cabeca_mao2.jpg` (8 vistas) e `cr2_1..8.jpg`. O `r.DepthOfFieldQuality` foi zerado só para as fotos e voltou a 2.
- **Crítico (2026-12-16):** personagem **7,5/10** (era 7), cabeça na mão **6,5/10** (era 6). Os 3 itens melhoraram, mas nenhum ficou resolvido de vez. (1) De frente, os dedos ainda parecem chifres: falta palma e nós dos dedos, e o tom da pele dos dedos destoa do braço. (2) A mão aparece de 3/4 e de perfil, mas de frente e de costas a cabeça ainda parece flutuar. (3) O toco agora lê como ferida, mas é pequeno e escuro demais para a distância de jogo. Veredito: dá para ir na demo; o risco é a pegada parecer cômica de perto. As 3 próximas melhorias, por impacto: (a) palma e nós visíveis, com um tufo de cabelo puxado entre os dedos, dedos mais grossos e da mesma pele do braço; (b) ferida maior e molhada, com sangue escorrendo pelo peito e pingando; (c) cabeça ~15 cm mais baixa com o cotovelo dobrado e balanço ao andar. O corte sob o queixo continua invisível.

**Décima rodada: cabeça pelos cabelos (2026-12-16; falta o teste do usuário):** a pegada por cima do crânio deixava os dedos separados da cabeça (o cabelo é um volume rígido sobre o crânio). Agora ela segura a cabeça **pelos cabelos, como o Perseu com a cabeça da Medusa**: braço direito esticado para a frente e para o lado, punho fechado com o polegar para cima, e um chumaço do próprio cabelo dela atravessando o punho na vertical, com a cabeça pendurada uns 15 cm abaixo. A pegada antiga (garra) ficou em `Saved/fl_final.json` + `Saved/arm_orig.json` (IK e pulso originais).
- **Braço (`TwoBoneIK_0`):** o efetor voltou para o **espaço de componente**, em W calculado por `Saved/arm_set.py` a partir de `Saved/arm.json` (`edir` = direção do braço a partir do ombro em fora/frente/cima, `ext` = extensão do pulso, `fd` = direção dos dedos, `pn` = normal da palma, em componente). Valores atuais: `edir` (0,65; 0,55; −0,15), `ext` 0, `fd` (−0,35; 1; −0,05), `pn` (1; 0; 0). O script também escreve o pulso (`MB43`) e o JointTarget (polo). Último resultado em `Saved/arm_last.json`.
  - Aprendizado: com a mão apontando para baixo e os dedos dobrados, o gancho abre para **cima** e o cabelo não tem por onde entrar. Para segurar uma corda (ou um chumaço) na vertical, a linha dos nós dos dedos tem que ficar vertical (polegar em cima, mindinho embaixo): o chumaço passa pelo túnel do punho.
- **Dedos:** punho com falanges 1,2× (polegar 1,15×) e flexão extra 01/02/03 = +85/+85/+55°, polegar +30/+50° (`Saved/fl_fist.json`, aplicado com `fl_set.py`).
- **Cabeça:** `HeadInHand` grava o Face relativo ao `hand_r` em **(7,582; −3,617; −185,945)**, roll 3,947, pitch −0,6051, yaw 69,3289. Calculado por `Saved/hk_head.py` (`Saved/hk_head.json`: ponto do topo do crânio no espaço do Face (0,5; −1; 171) posto 15 cm abaixo do centro do punho, 4 cm para trás e 1 cm de lado; o rosto fica em pé, virado para a frente dela).
- **Tufo (`SM_HunterTuft`, componente `HairTuft` filho do `Hair`, transformação identidade):** são **120 cards do próprio cabelo dela** (`Hair_L_StraightBangs_CardsMesh_Group1_LOD0`, exportado do UE), com a raiz no alto da cabeça, dobrados por uma curva de Bézier até o pé do punho, atravessando o túnel e saindo 2–3 cm por cima, abertos. A largura afina até 45 % no punho. Scripts: `Saved/hk_local.py` (pontos da mão no espaço local do `Hair` → `Saved/HunterTuft/hand_local.json`) → `Tools/blender/hunter_tuft.py` → `Tools/hunter_tuft_ue.py` (pare o PIE antes). **Se mudar a pose do braço, da mão ou da cabeça, rode os três de novo.**
  - O material dos cards do MetaHuman (`M_hair_v4`) lê atributos do groom e **não aparece numa malha estática**: o tufo usa o `M_HunterTuft` (mascarado, dois lados, canal R do `CardsAtlas_Attribute` = cobertura dos fios, cor quase preta).
  - Coordenadas: o FBX dos cards sai do UE com o Blender em (x, −y, z); o espaço local do `Hair` tem +Y para a frente do rosto.
- Fotos: `Saved/TownShots/pegada_cabelo.jpg` (9 vistas, Play limpo, sem script de teste) e `tuft1..4.jpg` (progresso).
- **Segunda versão, depois do teste do usuário (2026-12-16):** o chumaço comprido entre o crânio e o punho parecia falso. Agora a cabeça fica **encostada embaixo do punho**: o Face fica relativo ao `hand_r` em **(25,219; −10,138; −174,175)**, roll 11,947, pitch −0,6051, yaw 69,3289 (`hk_head.json`: `crown` (0,5; −5; 169), `off` (−4; 1; −7,5), `roll` 8). A cabeça é pega um pouco atrás do topo e tomba levemente para a frente. As mechas atravessam o punho e caem **por fora da mão**: ~78 % para trás dos dedos, como rabo de cavalo, 10–24 cm; o resto, curto, cai sobre os dedos. As que iriam para o lado do antebraço são desviadas. O tufo usa 133 cards (raiz a até 10,5 cm do topo). O comprimento inteiro de cada card é distribuído no caminho, então as pontas ficam naturais, sem corte reto. Fotos: `Saved/TownShots/pegada_cabelo2.jpg` (Play limpo) e `drape1..3.jpg`.
- **Correções do crítico na pegada (2026-12-16):** depois da segunda versão, o crítico deu 7,5 no geral e 7 na pegada. Foram feitas três correções:
  - **Punho mais fechado:** flexão 01/02/03 = +95/+100/+70°, polegar +50/+65° (`Saved/fl_fist.json`). A cabeça foi regravada em (25,297; −10,79; −174,167), mesma rotação.
  - **Chumaço escuro e torcido:** as mechas ficam com 30 % da largura dentro do chumaço, a largura gira ao longo dele (`phase` + 0,55 rad/cm) e a cor do `M_HunterTuft` ficou quase preta (`HairLite` 0,0065, rugosidade 0,75, especular 0,12).
  - **Queda mais cheia:** 150 cards, 85 % caindo para trás dos dedos, com 12–26 cm.

  Resultado: **8/10 no geral e 7,5 na pegada**, pronta para a demo. Fotos em `Saved/TownShots/pegada_cabelo3.jpg`.
  - Sobraram uns fios finos espetados acima dos nós dos dedos e o chumaço ainda lembra faixas paralelas de muito perto. Uma tentativa de baixar o arco por cima do punho e apertar a corda (`fix2.jpg`) não tirou os fios e deixou o chumaço ralo, então foi desfeita. Os fios provavelmente são **fios soltos do groom de verdade** (a cabeça agora encosta no punho) e não do tufo. Para tirá-los, seria preciso esconder esses fios do groom perto do topo.
