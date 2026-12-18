# Plano de som da demo (2026-12-17, aprovado; fases 1 e 2 feitas)

Item "Som" da lista "Fechar a demo" do [ROADMAP.md](ROADMAP.md).

## O que já existe
- **Porta** (`BP_ShopDoor`): sininho, sininho desafinado, rangidos de abrir e fechar, trancada e batida (`/Game/Library/Audio/Door`).
- **Corpo do jogador** (`BP_LibraryCharacter`): queda e 3 arrastos (`/Game/Library/Audio/Body`).
- Todos vieram do Freesound, com cortes e créditos em `RawAudio/*/CREDITS.md`; os originais ficam em `RawAudio/*/src`, fora do git.
- **Fora isso, o jogo é mudo.** Os pacotes de terceiros (Stationer, Meridian etc.) não trazem nenhum som.

## De onde tirar os sons
1. **Pacotes gratuitos da Fab** (instalo pelo MCP, com o seu OK em cada um). A licença Personal é gratuita.
   - *Essential Footsteps SFX* (Sound Kajiya, 272 arquivos; madeira, concreto, metal, cascalho etc.; nota 4,9): https://www.fab.com/listings/d8833d76-3270-41d5-8fd0-efeae4057750
   - *Essential Ambience SFX* (Sound Kajiya, 96 laços de 10–15 s; sala, cidade, chuva, lugares públicos): https://www.fab.com/listings/c4e9f60e-f1c1-433c-8b1b-fb5867da0d64
   - *Sounds of Horror* (LazerSounds, 102 arquivos de tensão e susto; as duas licenças são gratuitas): https://www.fab.com/listings/d3d4c35a-9921-4014-a3b6-b2c33fd971af
   - Já é seu: *Immersive Dark Ambient Music Pack* (WOW Sound). Só se você quiser música; P.T. e Silent Hill vivem mais de ruído do que de trilha.
2. **Freesound**, para o que os pacotes não têm (livro, papel, carimbo, teclado e mouse dos anos 90, relógio). Precisa de login para baixar, então quem baixa é você; eu corto, normalizo e registro os créditos, como na porta.
3. **Sintetizado por script** (Python): zumbido de lâmpada, estalo de luz piscando e apagão, drones graves de tensão. São sons simples, que ficam bons gerados e não exigem licença.

## Fases (uma por vez, testada no Play antes de passar para a próxima)
**1. Passos.** Jogador e clientes, conforme o piso:
- madeira (salão e mezanino), azulejo (se houver no balcão ou na entrada), escada de madeira (mais oca) e calçada;
- o piso sai de um raio para baixo, pelo material atingido, com reserva pela posição do SCENE_MAP;
- o ritmo acompanha a velocidade, inclusive agachado e na caminhada lenta;
- clientes: notifies na animação de caminhada do `MH_ABP_Customer`, ou um timer pela velocidade;
- o monstro correndo e a caçadora andando entram aqui também, com passos mais pesados e irregulares.

**2. Ambiente.**
- Tom da sala da loja (ar parado, prédio velho) e zumbido fraco das luminárias, que acompanha o `BP_LightRig`: some no apagão e engasga no lampejo.
- Rua: vento e cidade distante abafada, mais vazia e mais grave à noite.
- A porta aberta deixa a rua entrar.
- Reverb de sala dentro da loja (Audio Volume) e seco lá fora.

**3. Detalhes.** Livro pego e posto (na estante e no balcão), leque de livros (Q), teclado e cliques no sistema do PC, bip de abrir o sistema, papel do pedido (F2), carimbo, cadeira.

**4. Sustos.** Revisar um por um; hoje só a porta, a queda e o arrasto têm som.
- Aparição do B (entrada bugada, recuo, perseguição) e E, C, D, F, PC, Drag e a mesa de leitura.
- Luzes piscando e apagão, cliente içado, pele/páginas (farfalhar de papel quando o monstro se mexe).
- Cena final do Estranho e cena final na rua (etapa 6 do STREET_FINALE_PLAN).
- Regra: o susto pede **silêncio antes** (o ambiente abaixa) e um som seco no momento, sem "stinger" de filme em todo susto.

**5. Mixagem.** Sound Classes (passos, ambiente, interface, sustos), atenuação por distância, volumes; teste do usuário com fone.

## Decisões
- Os 3 pacotes gratuitos da Fab: **aprovados e instalados** (2026-12-17).
- Em aberto: música (nenhuma, que é a recomendação, ou o pacote que o usuário já tem, só em momentos) e quem baixa a lista do Freesound para a fase 3.

## Estado
- **Pacotes instalados (2026-12-17, fora do git):** `/Game/Essential_Foosteps_SK` (49 MB), `/Game/Essential_Ambience_SK` (277 MB), `/Game/SoundsOfHorror` (279 MB). Cada pasta tem `CUE/` (cues que sorteiam entre as gravações) e `WAV/`.
- **Pisos medidos com raios:** os três pisos do Stationer são **ladrilho cerâmico**: térreo com `MI_FloorTilesTexture_02/_03` (claros) e mezanino com `_01` (cinza). Só a escada (`StairHalf_02`) é madeira. Calçada e rua ficam além da fachada (X > 1040). O capacho (`Prop_Entrance_DoorMat`) vai de X 944 a 1027 e de Y 143 a 269.

### Fase 1: passos (feita e testada no Play; falta o teste do usuário com som)
- **`BPC_Footsteps`** (`/Game/Library/Blueprints`), um componente que vai em qualquer ator. A cada quadro ele soma a distância andada no plano (com a posição, não com a velocidade, então funciona até para quem anda por script). A cada `StrideLen` cm ele lança um raio ao chão (`TraceDown` 250, ignorando o dono) e toca o passo. Parado ou teleportado (> 150 cm num quadro), ele zera para 60 % da passada.
- **`Surface`** decide o piso pela posição do ponto atingido: 2 = rua (X > 1040), 3 = capacho, 1 = escada (X −485…−130, Y 255…480, Z 15…322), 0 = ladrilho.
- **Som por piso** (cues do pacote): ladrilho = `Concrete Walk` (vol 0,55, tom 1,12, mais seco), escada = `Wood Walk` (0,8, 0,95), rua = `Concrete Walk` (0,6, 0,92), capacho = `Dirt Walk` (0,5, 0,9). Cada passo varia o tom em 0,93–1,06. Agachado (`CrouchMul`), o volume cai para 45 %.
- **Jogador:** `b2D` (som sem posição), `StrideLen` 80, `Vol` 0,5 (era 0,9; baixado depois do teste do usuário, "chamava muita atenção"). **Clientes** (`BP_Customer`, herdado pelo `BP_CustomerMH`): 3D com `ATT_Footsteps` (`/Game/Library/Audio/Steps`: natural, raio interno 150 cm, some em 18 m), `StrideLen` 70, `Vol` 0,75 (era 1,0).
- **Testado no Play por script:** o jogador andou 600 cm e deu 8 passos (esperado 7,5); um cliente andou 1.202 cm e deu 17 (esperado 17,2), com o raio acertando o chão (Z 10) e não o corpo do MetaHuman. A `Surface` acertou os 6 pontos de controle. Não ouvi o som: volume e timbre dependem do teste do usuário.
- **Falta nesta fase:** monstro (`BP_MonsterStand`) e caçadora (passos pesados e irregulares, ponha o componente e ajuste `StrideLen`/`PitchMul`), som de parar (`Walk_Stop`) e corrida.
- Scripts em `Tools/sound/` (README com a ordem).

### Fase 2: ambiente (feita e testada no Play em 2026-12-17; falta o teste do usuário com fone)
- **`BP_Ambience`** (`/Game/Library/Blueprints`, ator `Ambience` em `Gameplay/`) com 4 `AudioComponent` 2D sempre tocando; o volume de cada um é ajustado **todo quadro** (`Update` → `Mix`):
  - `Room` = `Ambience_RomeTone_1_Cue` (tom de sala), `RoomVol` **0,2** (era 0,35; "meio alto demais" no teste do usuário), só dentro;
  - `Hum` = **`S_LightHum2`** (gravação do Freesound, ftpalad 119910, laço de 20 s; créditos em `RawAudio/Lights/CREDITS.md`). O sintético `S_LightHum` (`Tools/sound/hum_synth.py`) ficou sem uso; `HumVol` 0,2 (era 0,12; "um pouco fraco" no teste do usuário) × `LightA`. `LightA` (`NearLight`) é a média de `BP_LightRig.LightCur` das luzes a menos de `LightRadius` (9 m) do jogador, com peso pela distância e limitada a 1. Assim o zumbido zera no apagão, engasga no lampejo e cai nas `DarkZone` sem mexer no `LightRig`;
  - `StreetDay` = `Ambience_Suburbs_1_Cue` e `StreetNight` = `Ambience_Snow_Wind_Cue` (× `NightMul` 0,8), trocados por `NightA` (17:30→19:00 pelo `BP_GameClock.GameMinutes`), `StreetVol` 0,6.
- **Dentro e fora:** `InA` vai a 1 dentro da caixa X −900…1040, |Y| < 460, Z < 1000 (`InSpeed` 2/s, cruza em 0,5 s). Dentro, a rua toca em `InVol` 0,12 com passa-baixa de `InLPF` 500 Hz; com a porta aberta e o jogador perto dela (`DoorA`: ângulo 0–60° × distância de `DoorPos` (1040, 207), cheio até 3 m e zero em `DoorRadius` 9 m) sobe até +`DoorBoost` 0,45 e o filtro abre até `DoorLPF` 3,5 kHz.
- **Reverb:** `RE_Library` (decaimento 1,3 s, agudos absorvidos), ligado por `ActivateReverbEffect` (tag `Library`, `ReverbVol` 0,6) quando `InA` > 0,5 e desligado fora, sem Audio Volume (`ApplyReverb`).
- **Testado no Play por script** (`Tools/sound/ambience_test.py`, roda pelo vigia com o PIE ligado e grava `Saved/amb_test.log`):

| Situação | Sala | Zumbido | Rua (dia/noite) | Filtro | Reverb |
|---|---|---|---|---|---|
| Balcão | 0,35 (hoje 0,2) | 0,12 | 0,07 / 0 | 500 Hz | ligado |
| Apagão (`LightRig.Blackout`) | 0,35 | **0** | 0,07 / 0 | 500 Hz | ligado |
| Perto da porta, aberta a 80° (cliente) | 0,35 | 0,12 | 0,27 / 0 | 2,7 kHz | ligado |
| Na calçada | 0 | 0 | 0,6 / 0 | sem filtro | desligado |
| Na calçada às 21:00 | 0 | 0 | 0 / 0,48 | sem filtro | desligado |

  Os 4 componentes seguem tocando com volume 0 (não param nem reiniciam). Não ouvi nada: o timbre dos cues e os volumes dependem do teste do usuário com fone.
- **Para ajustar:** todas as variáveis acima são instance-editable no ator `Ambience`; os padrões ficam em `Tools/sound/ambience_defaults.py`. Para trocar um som, troque o `Sound` do componente no BP.
- **Montagem (só para refazer do zero):** `ambience_assets.py` → `ambience_build.py` → `ambience_setters.py` → `ambience_run.py` → `ambience_place.py` (README de `Tools/sound`).
- **Cena para ouvir (2026-12-17):** `Tools/sound/listen_test.py` (pelo vigia, com `MODE='setup'` ou `'clean'`) põe `WalkOutTest_TEMP` (porta aberta, sem clientes, relógio normal travado em 21:50) e `FlickerTest_TEMP` (`/Game/Library/Debug/BP_FlickerTest`: `LightRig.FlickerZone` no térreo a cada `Every` 5 s, por 1,2–2,8 s, `Chance` 0,7) e põe `BP_GameClock.DebugStartMinutes` em 1260. Com `Chance` 0,4 o zumbido só caía para ~60 % (é a média de várias luzes); com 0,7 cai para 20–40 %. **O mapa não é salvo com esses atores:** rode `clean` (ou apague os dois e volte o `DebugStartMinutes` a 0) antes de salvar.
- **Luz falhando (2026-12-17, testado no Play; falta o teste do usuário):** `S_LightFlicker` (os estalos de 1,55–2,45 s do "Lights Flicker On" do mmaruska, escolhido pelo usuário) e `S_LightPop` (um estalo seco do mesmo arquivo), tocados em 2D pelo `BP_Ambience` (`FlickSfx` → `PopCheck`/`BurstCheck`, todo quadro):
  - `DL` = variação de `LightA` no quadro. Queda de mais de 0,5 (apagão ou rajada forte), com 0,5 s de intervalo, toca o `S_LightPop` (`PopVol` 0,6).
  - Saltos acima de 0,05 por quadro somam em `Act`, que decai a 6/s; as transições suaves das `DarkZone` (~0,01 por quadro) não contam. Com `Act` > `ActThr` (0,15) e o jogador dentro, toca o `S_LightFlicker` a cada 0,55–0,85 s (`FlickVol` 0,5 × 0,8–1,0, tom 0,92–1,08), então ele se repete enquanto as luzes perto piscam.
  - No Play com o `FlickerTest_TEMP`: cada rajada abre com o estalo e segue com 2 a 3 falhas; no apagão, um estalo, e quando a luz volta, uma falha (a lâmpada "religando"). Com o decaimento a 3/s sobrava uma falha depois que a luz estabilizava; com `ActThr` 0,25 ficava espaçado demais.
  - Montagem: `python Tools/sound/lights_cut.py` → `Tools/sound/lights_build.py` (vigia). Como sempre, variável nova chega zerada no ator já posto: aplique os valores na instância.
- **Segundo teste do usuário (2026-12-17):** zumbido mais baixo (`HumVol` 0,2 → **0,12**), vento da noite mais baixo (`NightMul` 0,8 → **0,45**; o `StreetVol` do dia ficou em 0,6). Para que a falha não continue tocando com as luzes já firmes, **a luz pisca até o som acabar**:
  - `BP_LightRig.ExtendFlicker(Center, Extent, Duration, Chance)` (novo): se já está piscando, estica o `FlickEnd` até `Duration`; se não (e não há apagão), começa um `FlickerZone`.
  - `BP_Ambience.TailCheck`: enquanto o som da falha toca (`SndLeft` = `SndLen` 0,9 / tom), chama `ExtendFlicker` em volta do jogador (caixa `LightRadius`×`LightRadius`×400, chance 0,6) e segura novas falhas (`bTail`). Quando o som acaba, zera `Act` e ignora saltos de luz por 0,3 s (`QuietT`), senão a volta da luz ao normal dispararia outra falha, num laço sem fim.
  - No Play: a luz fica firme **no mesmo quadro** em que o som termina, em todas as falhas; entre uma falha e outra, 0,2–0,4 s de silêncio com a luz ainda piscando; na volta do apagão, uma falha com a luz piscando junto. Montagem: `Tools/sound/lights_tail_build.py` (vigia), com `lights_tail_dsl.json` + `ambience_dsl.json`.
