# Plano de som da demo (2026-12-17, aprovado; fase 1 feita)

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
