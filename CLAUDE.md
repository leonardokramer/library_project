# Library Project — guia para agentes

## O jogo
Começa como um **cozy game** em primeira pessoa: o jogador é o atendente de uma livraria e biblioteca
com café no mezanino. Ele recebe pessoas que vêm pegar ou devolver livros e registra cada operação.
Com o tempo, o jogo vai **se transformando em terror psicológico**, inspirado no teaser jogável *P.T.*
e em *Silent Hill*: anomalias sutis, repetição, um espaço que fica estranho aos poucos.
Avançamos devagar, em muitas etapas pequenas. Veja [docs/ROADMAP.md](docs/ROADMAP.md).

## Decisões fixas
- **Unreal Engine 5.8.** O projeto é **só Blueprints** (não tem pasta `Source/`). Não crie C++ sem o usuário pedir.
- **Câmera em primeira pessoa**, baseada no template First Person.
- Personagens: por enquanto usamos os manequins (Manny/Quinn). **MetaHumans** entram depois.
- Lumen ligado (`r.DynamicGlobalIlluminationMethod=1`, `r.ReflectionMethod=1`).

## Regras de conteúdo
- `/Game/Stationer/` é o pacote de assets da Fab ("Stationer" / Barrel & Bark). **Não edite nem salve nada nele.** Se precisar mudar um asset, duplique para `/Game/Library/`.
- `/Game/Stationer/Levels/L_Stationer` é a **cena original de referência**. Não mexa nela.
- O jogo é montado em **`/Game/Library/Maps/L_Library`**, uma cópia de L_Stationer. Ela é o mapa padrão do jogo e do editor.
- Todo conteúdo nosso fica em `/Game/Library/{Maps,Blueprints,Characters,UI,Data,Input,Materials}`.
- Não edite os assets do template First Person (`/Game/FirstPerson`, `/Game/Input`). Crie filhos ou cópias em `/Game/Library`.
- Prefixos de nome: `BP_`, `WBP_`, `ABP_` (AnimBP), `DT_` (DataTable), `DA_`, `M_`/`MI_`, `L_` (mapas), `E_` (enums), `S_` (structs), `IA_`/`IMC_` (input).

## Git
- **Nunca faça commit (nem push) por conta própria.** Só commite quando o usuário confirmar explicitamente, a cada vez.

## Como trabalhar no editor
- Use o MCP do Unreal (skill `unreal-mcp`). Os detalhes práticos e as pegadinhas estão em [docs/MCP_WORKFLOW.md](docs/MCP_WORKFLOW.md).
- O layout da cena (coordenadas do balcão, da porta, da escada, do café e as pastas do Outliner) está em [docs/SCENE_MAP.md](docs/SCENE_MAP.md). Consulte antes de posicionar qualquer coisa.
- Como clonar ou restaurar o projeto (o pacote Stationer fica fora do git) está em [docs/SETUP.md](docs/SETUP.md).
- Antes de mudanças em massa, confira que os assets estão salvos (`AssetTools.is_dirty`). Salve de novo ao terminar (`AssetTools.save_assets`).
- Os atores de gameplay ficam na pasta `Gameplay/` do Outliner; as câmeras e a sequência originais ficam em `Cinematic/`.

## Equipe de agentes (`.claude/agents/`, desde 2026-12-17)
- A sessão principal é o **diretor**: conversa com o usuário, decide e delega. **O usuário não precisa nomear agentes**: quando ele pede uma feature, um susto, um ajuste de cena ou qualquer mudança que não seja trivial, o diretor roda o fluxo abaixo sozinho.

### Fluxo automático de uma feature
0. **Tamanho.** Pergunta, explicação ou mudança trivial (um valor, uma linha, um texto) → o diretor faz direto, sem a equipe. Qualquer outra coisa → fluxo completo.
1. **Plano:** `arquiteto`. O diretor mostra ao usuário um resumo curto (objetivo, passos, riscos, o que será testado) e as **decisões que são dele**. **Este é o único ponto de aprovação obrigatório.** Se houver objeto novo na cena, o plano vem com coordenadas e fotos de antes (preferência do usuário).
2. **Execução, sem parar para perguntar:** cada passo vai para o `implementador-bp` (Blueprints) ou o `cenografo` (cena/scripts), **um escritor por vez**.
3. **Revisão:** `revisor-bp` depois de cada passo. Bug encontrado → volta ao escritor com o achado. No máximo 2 voltas por passo; depois disso, o diretor para e conta ao usuário.
4. **Teste:** `testador` (PIE/Simulate, logs, fotos, limpeza). Falhou → volta ao passo 2 com o log.
5. **Crítica (só se mudou algo visível):** `critico` com as fotos, sem contexto. Nota abaixo de 7 → uma rodada de melhoria com o escritor e nova crítica; depois disso, reporta como está.
6. **Desempenho (só se mudou cena, luz ou cidade):** `medidor-perf`.
7. **Docs:** `escriba` registra o que foi feito, o que falta e as flags de teste.
8. **Relatório final ao usuário:** o que mudou, o que foi testado e como, notas do crítico, fotos, o que **não** foi verificado, flags ligadas. O commit é oferecido aqui; nunca é feito sem o usuário confirmar.

O diretor só interrompe o usuário fora do passo 1 quando: há uma decisão de gosto ou de design que é dele; algo destrutivo ou irreversível (commit, push, apagar); ou o trabalho travou (2 voltas sem resolver, editor caiu, MCP fora do ar). Fora isso, segue até o relatório final. Se o usuário disser "pode seguir sem me mostrar o plano", pule a aprovação do passo 1 só naquele pedido.
- **Um escritor por vez no editor.** `implementador-bp`, `cenografo` e `testador` (atores temporários) nunca rodam juntos. Os outros só leem e podem rodar em paralelo.
- **Quem escreve no Unreal trabalha na pasta principal, nunca num git worktree**: os `.uasset` não se juntam, o editor é um só e os pacotes da Fab ficam fora do git. Worktree só serve para docs e scripts Python. **No Orca**, isso é o workspace **"main"** (ícone de casinha) do `library_project`; ao usar a skill `orchestration`, workers que escrevem no Unreal vão para o "main", nunca para worktree nova.
- Permissões: o Orca abre o Claude em `--permission-mode auto` ("Aprovar por mim"); o `.claude/settings.json` do projeto faz commit, push, `reset --hard`, `git clean`, `rebase` e apagar arquivos sempre pedirem confirmação, e bloqueia edição em `Content/Stationer` e `Content/FirstPerson`.
- O `critico` recebe só as imagens e a pergunta, sem contexto do projeto.
- Opus só no diretor, no `arquiteto`, no `implementador-bp` e no `critico`; o resto em Sonnet/Haiku, porque todos gastam a mesma assinatura.


## Estado atual (atualize ao fim de cada sessão, curto)
Atualizado em 2026-12-17. O registro completo de cada sessão até essa data está em **[docs/HISTORY.md](docs/HISTORY.md)** (leia só o trecho do assunto, buscando pelo título). Aqui fica só o que vale agora; o detalhe vai para o doc do assunto.

**O jogo hoje (tudo feito; quase tudo ainda espera o teste do usuário em jogo):**
- **Loja:** jogador `BP_LibraryCharacter` (E interage, Q leque, C agacha, botão direito zoom, até 3 livros); ~1.700 `BP_Book` em 24 estantes por gênero; clientes MetaHuman `BP_CustomerMH` (9 personas da `DT_People`) que entram pela porta, fazem fila, pedem ou devolvem; sistema do PC `WBP_LibrarySystem` estilo Win95 (F2 mostra o pedido). → [ARCHITECTURE](docs/ARCHITECTURE.md), [SCENE_MAP](docs/SCENE_MAP.md), [CUSTOMERS_METAHUMAN](docs/CUSTOMERS_METAHUMAN.md)
- **Dias:** `BP_GameClock`, expediente 16:00–22:00, noite às 19:00, empréstimos com prazo e limite oculto de 3; a tela mostra só "Dia N". → [ROADMAP](docs/ROADMAP.md) (Etapa 3)
- **Terror:** sustos lapidados por ângulo (`BP_Scare_B` e filhos A, C, D, E, F, PC, Drag, Door), sorteados pelo `BP_ScareManager` a partir do dia 4, só à noite; perseguição pelo NavMesh, abdução, clientes içados; monstro de papel com o histórico do jogador na pele. → [MONSTER_METAHUMAN](docs/MONSTER_METAHUMAN.md), [HORROR_SCARES_PLAN](docs/HORROR_SCARES_PLAN.md)
- **Fim da demo:** `BP_DemoEnding` (noite do dia 7, "Make a Wish", o Estranho, porta aberta) e `BP_StreetFinale` (rua, a caçadora `BP_MH_Hunter`, apagão, fim); etapa 6 da cena da rua (sons, limpeza) ainda falta. → [DEMO_ENDING_PLAN](docs/DEMO_ENDING_PLAN.md), [STREET_FINALE_PLAN](docs/STREET_FINALE_PLAN.md), [HUNTER](docs/HUNTER.md)
- **Lado de fora:** porta que abre (`BP_ShopDoor`), Main Street e bairro em subníveis na névoa, montados por scripts `Tools/town_*.py` com validador. → [TOWN_GUIDE](docs/TOWN_GUIDE.md), [TOWN_MASTERPLAN](docs/TOWN_MASTERPLAN.md)
- **Personagens:** protagonista MetaHuman já é o jogador ([PROTAGONIST](docs/PROTAGONIST.md)). Mexa em MetaHuman com o editor no `/Engine/Maps/Entry` (com a `L_Library` aberta a memória de vídeo estoura).
- **Desempenho:** ~21–22 ms dentro da loja (High, PIE); MegaLights desligado por decisão do usuário. → [PERFORMANCE](docs/PERFORMANCE.md)
- **Som:** fases 1 (passos) e 2 (ambiente, luz falhando) feitas. → [SOUND_PLAN](docs/SOUND_PLAN.md)

**Próximo passo: fechar a demo**, na ordem do [ROADMAP](docs/ROADMAP.md) ("Fechar a demo"): som fase 3 (detalhes) → fase 4 (sustos) → fase 5 (mixagem) → névoa e luzes → menu/pausa/opções/SaveGame/onboarding/tela de fim → build empacotada → crítico e teste do usuário.

**Cena no fluxo normal de jogo (conferido em 2026-12-16/17).** Ao ligar algo para testar, anote aqui e reverta antes de salvar o mapa:
- Valores de jogo: `BP_GameClock.DebugStartMinutes` 0, `SecondsPerGameMinute` 2, `bShowDebugClock` **verdadeiro** (desligado, o texto do canto congela em 16:00; conserto pendente); `CustomerSpawner.maxCustomers` 3; `BP_Customer.ReturnChance` 0,4; `AbductChance` 0,35 nas instâncias que perseguem; nenhum susto com `bTestOnStart`/`HoldDebug`/`bDebugLog`; `Scare_PC.bDebugEveryOpen` falso; `DemoEnding.bForceNight`/`bQuickTest` falsos; `StreetFinale.bBehindTest`/`bFinaleTest` falsos; `ScareManager.bSkipCalmDays`/`bDebugHUD` falsos; `ApparitionDirector.bAutoSpawn` falso (decisão de jogo).
- Nenhum ator `*_TEMP` na cena, **menos a `TEMP_Cacadora`, que fica** (é a caçadora da cena final). Não rode `hunter_test.py clean` (liga o `bForceNight`).
- Drivers de teste prontos em `/Game/Library/Debug/` (fora da cena): `BP_TestDriver`, `BP_ScenDriver`, `BP_RequestPaperTest`, `BP_DoorOpenTest`, `BP_WalkOutTest`.

**Pendências conhecidas (fora da lista da demo):** teste do usuário com teclado e controle de verdade; corpo do Estranho ainda é o do Otávio (agora dá para mudar por Python com `commit_body_state`); azul nos sapatos de Marcos/Beatriz; apagar a quarentena `C:\Users\krame\LibraryQuarantine_2026-12-17` depois do teste do usuário; relógio de parede e SaveGame.

**Pacotes fora do git** (não edite nem apague; restaurar pelo [SETUP](docs/SETUP.md)): Stationer, PoliceDepartment, JOBSITE, SUBURBS, House_Decor, MERIDIAN, BUILDINGS, LIGHTING, ModularBuildingSet, IndustrialPark_Meshingun, DoubleTriangle, os 3 de som, e os MetaHumans `MH_*`.

## Armadilhas que custaram caro
- ⚠️ **Nunca use "Adicionar ao projeto" do Lyra no `library_project`:** sobrescreve `Config/`, traz `Source/` e `Plugins/` e o editor deixa de abrir. O Lyra fica como projeto separado (`LyraStarterGame`, ao lado deste em `Unreal Projects`); copiamos só os `.uasset` (veja o ANIMATION_NOTES).
- ⚠️ **Não apague assets pelo MCP logo depois de um PIE:** já derrubou o editor. Reabra o editor antes ou apague pelo Content Browser.
- ⚠️ **Nunca apague pastas de assets em lote pelo MCP:** o `list_folders` devolve caminhos sem `/Game/`, uma checagem de "em uso" nunca bate e tudo é apagado (já apagou pacotes inteiros e travou o editor). Limpe pelo sistema de arquivos, com simulação antes e o editor fechado (MCP_WORKFLOW, "Armadilha: limpar pacotes pelo MCP").
- ⚠️ **`ActorTools.set_actor_transform` zera o que você não passar** (rotação ou posição): sempre mande `location`, `rotation` e `scale` completos.
- ⚠️ **`reload_packages` no mapa aberto derruba o editor** (MCP_WORKFLOW).
- ⚠️ **No `write_graph_dsl` o `if` encerra o fluxo** (o que vem depois no mesmo bloco não roda): quebre em funções pequenas e confira nós soltos. `(if (Utilities|IsValid x) ...)` não funciona (é macro).
- **Mudar componentes de um BP que já está na cena exige recolocar o ator.**
- Se o editor abrir **antes** de os assets existirem, o nível carrega com malhas vazias em memória: recarregue com `SceneTools.load_level` **sem salvar**.
- Estados numéricos (`State`/`Mode`/`ZoneType`) ainda são inteiros: ao mexer neles, confira todos os `==` (veja ARCHITECTURE, seção Enums). O `BP_Book` só liga o tick em State 1/2: função nova que ponha um livro nesses estados tem que ligar o tick.
- Reescrever função com `write_graph_dsl` pode deixar nós órfãos, e o read-back mostra `type_id` falsos: veja o MCP_WORKFLOW ("Aprendizados da migração para structs").
- **Teste de regressão do ciclo empréstimo/devolução:** `BP_TestDriver` (`/Game/Library/Debug/`) tem o roteiro pronto (`Poll` a cada 1 s → `Phase0/1/2`). Ele **fica fora da cena**: ponha um ator temporário, rode o PIE, leia `LogBlueprintUserMessages` e remova o ator. Para forçar o tipo de cliente, mude `ReturnChance` no CDO do `BP_Customer` (0 = empréstimo, 1 = devolução) e **restaure 0,4**.

## Como trabalhar bem aqui (aprendizados)
- Leia o [docs/MCP_WORKFLOW.md](docs/MCP_WORKFLOW.md) **antes** de editar Blueprints pelo MCP (comece pelo **"Índice por assunto"** no topo e leia só as seções do tema; o arquivo inteiro tem ~25 mil tokens).
- **Docs grandes, leia só o trecho:** `MONSTER_METAHUMAN` (~55 mil tokens), `SCENE_MAP` e `HISTORY` (~22 mil cada), `ROADMAP` (~13 mil). Liste os títulos primeiro (`Grep "^#" <doc> -n`) e leia só a seção do assunto com `Read offset/limit`.
- **Teste sozinho antes de pedir teste ao usuário:** monte um roteiro temporário no BeginPlay (Delay → SetControlRotation/FindLookAt → chamadas), rode o PIE, confira o estado com `find_actors`/`get_properties` e tire fotos com `CaptureEditorImage`. **Remova o roteiro no fim.** Tecla simulada não chega ao PIE.
- Sempre confira as coordenadas no [docs/SCENE_MAP.md](docs/SCENE_MAP.md) antes de posicionar algo. Esquerda/direita = vista do balcão para a porta (+Y direita, −Y esquerda).
- Fotografe a rua e a noite com o **Simulate** ligado (o `BP_GameClock` aplica luz e névoa em tempo de execução); às 21:00 use `DebugStartMinutes` 1260 e volte a 0.
- **Meça desempenho com o Unreal em primeiro plano.**
- Salve (`save_assets`) depois de cada etapa. O usuário versiona no git (veja [docs/SETUP.md](docs/SETUP.md)).

## Onde está cada assunto
| Assunto | Doc |
|---|---|
| Blueprints, convenções, como adicionar livro/tela, dívida técnica | [ARCHITECTURE](docs/ARCHITECTURE.md) |
| Armadilhas do MCP, Python do editor, desempenho no editor | [MCP_WORKFLOW](docs/MCP_WORKFLOW.md) |
| Coordenadas, Outliner, estantes por gênero, porta, NavMesh, rua | [SCENE_MAP](docs/SCENE_MAP.md) |
| Etapas e o que falta | [ROADMAP](docs/ROADMAP.md) |
| Monstro, aparições, todos os sustos, zonas escuras, abdução | [MONSTER_METAHUMAN](docs/MONSTER_METAHUMAN.md), [HORROR_SCARES_PLAN](docs/HORROR_SCARES_PLAN.md) |
| Fim da demo, cena da rua, caçadora | [DEMO_ENDING_PLAN](docs/DEMO_ENDING_PLAN.md), [STREET_FINALE_PLAN](docs/STREET_FINALE_PLAN.md), [HUNTER](docs/HUNTER.md) |
| Clientes, protagonista, animações | [CUSTOMERS_METAHUMAN](docs/CUSTOMERS_METAHUMAN.md), [PROTAGONIST](docs/PROTAGONIST.md), [ANIMATION_NOTES](docs/ANIMATION_NOTES.md) |
| Livros e capas | [BOOK_COVERS](docs/BOOK_COVERS.md) |
| Cidade (guia, plano-mestre, lojas) | [TOWN_GUIDE](docs/TOWN_GUIDE.md), [TOWN_MASTERPLAN](docs/TOWN_MASTERPLAN.md), [docs/town/PLANO_LOJAS.md](docs/town/PLANO_LOJAS.md) |
| Som | [SOUND_PLAN](docs/SOUND_PLAN.md) |
| Desempenho | [PERFORMANCE](docs/PERFORMANCE.md) |
| Clonar, restaurar pacotes, limpeza | [SETUP](docs/SETUP.md), [FAB_LIBRARY](docs/FAB_LIBRARY.md) |
| Registro de todas as sessões até 2026-12-17 | [HISTORY](docs/HISTORY.md) |

## Mantenha estes docs vivos
- Quando descobrir algo que funciona (ou que não funciona), registre no `.md` certo dentro de `docs/`.
- Quando uma etapa do roadmap for concluída, atualize o [docs/ROADMAP.md](docs/ROADMAP.md).
- **Este arquivo fica curto.** No fim da sessão, atualize a seção "Estado atual" em poucas linhas e mande o detalhe para o doc do assunto. Diário de sessão vai para o fim do [docs/HISTORY.md](docs/HISTORY.md), não para cá.
