# Unreal MCP — o que funciona neste projeto

Servidor `unreal-mcp` em `http://127.0.0.1:8000/mcp` (configurado em `.mcp.json`). O editor precisa estar aberto.

## Índice por assunto (leia isto, depois só as seções do seu tema)
Este arquivo é grande (~25 mil tokens). **Não leia inteiro:** leia sempre "Fluxo básico", "Tools mais usadas" e "Pegadinhas já descobertas" (curtas), e depois só as seções do assunto da tarefa. Ache cada uma com `Grep` pelo título (ex.: `Grep "^## Python do editor" docs/MCP_WORKFLOW.md -n`) e leia a partir da linha com `Read offset/limit`. Na dúvida sobre um nó ou tool específico, procure o nome dele no arquivo todo.

| Assunto | Seções (títulos) |
|---|---|
| **Escrever Blueprint (`write_graph_dsl`, nomes de nós, `if`, nós puros, órfãos)** | "Escrevendo lógica de Blueprint", "Aprendizados da Etapa 2a", "Aprendizados de 2026-11-07", "Aprendizados da migração para structs", "Aprendizados de 2026-11-30 (fim da demo", "Aprendizados de 2026-12-01", "Aprendizados do som (2026-12-17, passos)", "Aprendizados do som (2026-12-17, ambiente)" |
| **Atores na cena (transform, grupos, overrides de material, `find_actors`)** | "Pegadinhas já descobertas", "Aprendizados da Etapa 2f", "Aprendizados de 2026-11-30 (lojas" |
| **UI / UMG / telas do sistema** | "Aprendizados da Etapa 2c", "Aprendizados da Etapa 2d", "Aprendizados do visual Win95", "Aprendizados do bilhete + carteirinha" |
| **Input e testes no PIE/Play** | "Enhanced Input pelo MCP", "Testes de input", "Aprendizados de 2026-11-22", "Aprendizados de 2026-11-30 (fim da demo" (testar pelo Python), "Aprendizados de 2026-12-01" (pegar livro, print), "Aprendizados de 2026-12-02" (foto do Play) |
| **Animação / AnimGraph / MetaHuman** | "Aprendizados do agachar", "Aprendizados de 2026-12-02 (caçadora)", "Peça presa ao pescoço de um MetaHuman" |
| **Materiais, texturas, decalques, áudio importado** | "Armadilhas de material e áudio", "Aprendizados de 2026-11-30 (lojas" (decalque, grayscale, `If`), "Aprendizados da Etapa 2f" (textura nova, PNG) |
| **Python do editor, vigia de scripts, fotos sem MCP** | "Python do editor pelo console", "Vigia de scripts e fotos sem MCP", "Aprendizados de 2026-11-30 (fim da demo" (`dsl_run.py`), "Aprendizados de 2026-12-02" (foto que trava) |
| **Subníveis, cidade e salvar pacotes** | "Subníveis duplicados e medição de desempenho", "Aprendizados de 2026-11-30 (lojas" |
| **Desempenho** | "Medir desempenho", "Subníveis duplicados e medição de desempenho" |
| **Som (componentes, volume, reverb, Freesound)** | "Aprendizados do som (2026-12-17, passos)", "Aprendizados do som (2026-12-17, ambiente)", "Armadilhas de material e áudio" |
| **Apagar/limpar assets, fechar o editor, coisas só pela interface** | "Armadilha: limpar pacotes pelo MCP", "Fechar o editor sem", "O que só dá para fazer pela interface do editor" |

Ao registrar um aprendizado novo, ponha numa seção com título claro e **acrescente-a a esta tabela**.

## Fluxo básico
1. `list_toolsets` e `describe_toolset` para ver os parâmetros de cada tool.
2. `call_tool` com `toolset_name` + `tool_name` + `arguments`.
3. Para muitas operações, use **`editor_toolset.toolsets.programmatic.ProgrammaticToolset.execute_tool_script`**. Ele roda um script Python que define `run()` e devolve um dict. Dentro do script, chame `execute_tool('<toolset completo>.<tool>', json.dumps(args))['returnValue']`. Só dá para importar `json`, `re`, `math`, `copy`, `time` e `datetime`.

## Tools mais usadas
- `SceneTools`: `find_actors`, `add_to_scene_from_class`, `add_to_scene_from_asset`, `set_actor_folder`, `rename_folder`, `get_folders`, `load_level`, `get_current_level`, `trace_world`.
- `ActorTools`: `get_label` e `set_label`, `get_actor_transform` e `set_actor_transform`, `get_actor_bounds`, `get_components`, `add_component`.
- `AssetTools`: `duplicate`, `create_folder`, `exists`, `save_assets`, `is_dirty`, `find_assets`.
- `ObjectTools`: `list_properties`, `get_properties`, `set_properties`. Use para editar propriedades de atores e componentes.
- `BlueprintTools`: criar e editar Blueprints.
- `EditorToolset.EditorAppToolset`: PIE, câmera do viewport, seleção. `EditorToolset.LogsToolset`: ler o Output Log.

## Pegadinhas já descobertas
- `find_actors` **exige** `name`, `tag` e `collision_channels`, mesmo vazios: `{'name':'','tag':'','collision_channels':[]}`. O filtro opcional `bounds` precisa de `isValid: true`.
- Caminho de classe errado em `actor_type` derruba o **script inteiro**, e o `try/except` dentro do script **não segura** o erro. Caminhos válidos:
  - `/Script/Engine.PlayerStart`, `/Script/Engine.TargetPoint`, `/Script/Engine.PostProcessVolume`
  - `/Script/CinematicCamera.CineCameraActor`
  - `/Script/LevelSequence.LevelSequenceActor` (**não** `/Script/Engine.`)
  - `/Script/NavigationSystem.NavMeshBoundsVolume`
- ⚠️ **`ActorTools.set_actor_transform` com só `rotation` ZERA a posição**, porque manda o ator para (0,0,0). A descrição diz que os campos omitidos "não mudam", mas isso não é verdade. **Sempre passe `location`, `rotation` e `scale` juntos.**
- Os manequins (`SKM_Manny_Simple` e `SKM_Quinn_Simple`) num SkeletalMeshActor ficam com a frente para **+Y**. Para o NPC olhar na direção do yaw θ desejado, use `yaw = θ + 90`. Exemplo: para olhar para -X, use yaw 90.
- Animação de pose parada num SkeletalMeshActor: `ObjectTools.set_properties` no SkeletalMeshComponent com `{"AnimationMode":"AnimationSingleNode","AnimationData":{"AnimToPlay":"/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle.MM_Idle","bSavedLooping":true,"bSavedPlaying":true}}`.
- Criar um Blueprint filho: `BlueprintTools.create` com `asset_type` igual à classe gerada do pai (`/Game/.../BP_X.BP_X_C`). Para mudar defaults: `get_default_object` + `ObjectTools.set_properties`.
- Para mexer em componentes herdados (como o CharacterMovement) no CDO de um Blueprint, use `{'refPath': cdo['refPath'] + ':CharMoveComp'}` com `ObjectTools.get_properties` e `set_properties`, e depois `compile_blueprint`. O `ActorTools.get_components` aceita o CDO, mas **não** o asset Blueprint.
- Não edite os Blueprints do template (`/Game/FirstPerson`). Crie filhos em `/Game/Library/Blueprints` e mude ali.
### Escrevendo lógica de Blueprint (`BlueprintTools.write_graph_dsl`)
- Leia `get_graph_dsl_docs` uma vez. Descubra os type_ids com `find_node_types` e os nomes de pinos com `get_node_type_pins`. O `get_node_type_pins` **cria um nó de verdade no grafo**: apague-o depois com `delete_node`.
- `(event X)` só funciona para eventos nativos (`EventBeginPlay`, `EventTick (DeltaSeconds)`). **Custom events e eventos de tecla (`Input|KeyboardEvents|E`) dão erro.** Para contornar:
  - Lógica chamável: use `(fn Nome () ...)` dentro de um grafo criado com `add_function_graph`. Ela é chamada de outro BP com `Class|BPBook|PickUp :self ref`; o nome da classe aparece sem underscore.
  - Tecla: `create_node` com `Input|KeyboardEvents|E`, outro `create_node` com `CallFunction|Interact`, e `connect_pins` de `Pressed` para `execute`.
- Saída com vários pinos: `(bind (a b) (Node ...))` segue a ordem dos pinos de saída. Para pegar o 10º (`HitActor` de `BreakHitResult`), escreva `(bind (b1 b2 ... b9 hitActor) ...)`.
- `Set` de variável sem argumento (`(Variables|Default|SetHeldBook)`) grava None.
- `read_graph_dsl` mostra nós puros "inline" e repetidos. É só exibição: confira as ligações reais com `find_nodes` + `get_node_infos`.
- ⚠️ **Valores default no CDO podem voltar ao padrão** depois de mudanças estruturais (nova função, variável ou nó) e recompilação. Sempre ajuste os defaults **por último**: compile, `set_properties` no CDO, `save_assets`, e confira com `get_properties`.
- Variáveis que você quer mudar por instância no nível precisam de `set_variable_instance_editable`. Sem isso, o `set_properties` no ator falha.
- Componente raiz de um BP: `add_component` cria o componente embaixo do DefaultSceneRoot. Para ele virar a raiz, chame `set_parent_component(component=DefaultSceneRoot, parent=NovoComp)`.

- Para trocar um nó por outro mantendo as ligações: `create_node` do novo, depois `break_pins` e `connect_pins` de cada ligação do antigo, pelo nome do pino, e por fim `delete_node` do antigo.
- **Pino de array** (ex.: `ObjectTypes`) não aceita `set_pin_value`. Crie `Utilities|Array|MakeArray`, ligue `Array` no pino e use `set_pin_value` no item `[0]`.
- Mudar a **categoria** de uma variável muda o type_id dos nós dela: `Variables|Default|GetX` vira `Variables|<Categoria>|GetX`.
- Colisão via `set_properties`: `{"BodyInstance":{"collisionProfileName":"PhysicsActor","objectType":"ECC_PhysicsBody"}}`. Só o nome do perfil **não** muda o objectType, então passe os dois.
- Widget: `UMGToolSet.CreateWidgetBlueprint`, `AddWidget` (CanvasPanel como raiz, depois os filhos) e `ObjectTools.set_properties` no slot (`LayoutData` com anchors, alignment e offsets) e no widget (`Brush`, `ColorAndOpacity`). Termine com `CompileWidgetBlueprint`.

- ⚠️ **Nós puros são reavaliados a cada uso.** `Get` de array, `Length` e getters de variável são lidos de novo no momento em que o nó impuro que os consome executa. Por isso:
  - Use o valor **antes** de mudar o array: primeiro `PlaceAt` / `Drop`, depois `RemoveIndex`.
  - Para guardar um valor "antigo" (ex.: a zona do frame anterior), copie-o para uma variável com um `Set` **antes** de sobrescrever a original.
- ⚠️ **`if` e nós multi-exec (IsValid, Cast) encerram o fluxo:** nada depois deles no mesmo bloco roda. Para fazer duas coisas em sequência, use `(Utilities|FlowControl|Sequence (:then_0 ...) (:then_1 ...))`.
- ⚠️ **Apagar os nós `ReturnNode` de uma função apaga os parâmetros de saída dela.** Ao limpar uma função para reescrever, recrie as saídas com `add_function_param(input_param=False)` antes de rodar o DSL.
- Nós de **outra classe** (`Class|BPPlaceZone|...`) só aparecem no `find_node_types` depois que o BP tem uma variável daquele tipo.
- Variável bool `bAlgo`: o nó vira `Variables|Default|GetAlgo` (sem o "b"). Às vezes o nome também muda de caixa (`bPhysicsOnArrive` → `SetPhysicsonArrive`). Confira com `find_node_types`.
- `(bind x 15.0)` com um literal **falha** ("produced no output pin"). Use o literal direto na expressão.
- Variável **local** de função: `add_variable(..., graph=<função>)`. O nó continua sendo `Variables|Default|GetX` / `SetX`, e o valor volta ao padrão a cada chamada. Isso é útil para acumular valores num `for`.
- `(for i (range n) ...)` vira um ForLoop de 0 até `n-1`.
- Funções são impuras por padrão. `(bind (a b) (Class|X|Func :self obj))` funciona como statement.
- Uma exceção dentro de `execute_tool` **não** é capturada por try/except: o script inteiro para. Um `write_graph_dsl` que deixa o BP sem compilar (ex.: falta o MakeArray) ainda **grava o grafo**. Ligue o MakeArray num **segundo** script e compile.
- **Não use espera ocupada** (`while time.time()...`) no execute_tool_script: o script roda na game thread e congela o PIE.
- Retorno do `run()`: as chaves do dict precisam ser strings.
- **Canal de colisão novo:** precisa de `+DefaultChannelResponses=(Channel=ECC_GameTraceChannel1,...)` e, de preferência, um `+Profiles=(...)` no `DefaultEngine.ini`, seguidos de **reinício do editor**. Antes do reinício, o perfil não existe e o componente fica como "Custom" com respostas padrão. Depois, aplique de novo o `collisionProfileName`.
- `set_properties` de propriedades de **componente de instância** (ex.: BoxExtent) pode voltar ao padrão do template quando o construction script roda. Para valores por instância, use uma **variável do ator** (instance editable) e aplique no construction script.
- Física: um ator Movable com SimulatePhysics que nasce dentro de outro corpo é ejetado com uma velocidade absurda e atravessa o piso. Ignore o Pawn e zere as velocidades ao ligar a física.

### Aprendizados da Etapa 2a (cliente)
- **Assinaturas das tools que confundem:**
  - `ObjectTools.set_properties` recebe `{"instance": ref, "values": "<JSON em string>"}`, e não um dict `properties`.
  - `get_properties` recebe `{"instance": ref, "properties": [...]}`.
  - `find_assets` exige `folder_path` e `name`.
- **Não existe tool para criar UserDefinedStruct.** Sem struct, não dá para fazer um DataTable próprio. Alternativa usada: `add_variable(type_name='string', container_type='MAP')` (a chave do MAP é sempre string) e preencher no CDO com `set_properties` mandando um objeto JSON.
- **Valores de Map/Array no CDO propagam** para as instâncias já colocadas no nível que não sobrescreveram o valor.
- **`write_graph_dsl` que falha no meio deixa nós órfãos no grafo.** Uma segunda escrita **soma** nós, e não substitui. Depois de qualquer falha:
  - Varra os grafos procurando nós impuros com o exec de entrada desligado.
  - Ou apague tudo menos a entrada da função (`find_nodes` + `delete_node`) e escreva de novo.
- **Parâmetros novos de função só aparecem nos nós `CallFunction|X` depois de `compile_blueprint`.** Escreva e compile primeiro as funções chamadas, e só então as que chamam.
- O `switch int` do DSL só tem os pinos 0–2. Para mais casos, use `if`/`elif`.
- `Math|Vector|vector+vector` **não** existe como type_id na escrita (ele só aparece no read-back). Use `(+ a b)` e `(* v s)`.
- O read-back mostra chamadas de outra classe como `CallFunction|Interact`, o que é ambíguo. Confira o pino `self` com `get_node_infos`.
- Separador de string com quebra de linha: escreva um marcador no DSL e depois faça `set_pin_value(pin, "\n")` no pino `Separator` do `JoinStringArray`.
- `Utilities|FlowControl|Delay x` funciona como statement em sequência, dentro de eventos.
- `Actor|GetAllActorsOfClass "<classe>_C"` devolve o array já tipado (dá para chamar funções do BP direto em cada elemento).
- **Character + IA:**
  - `AutoPossessAI = PlacedInWorldOrSpawned` e `AIController` (é o padrão do Character).
  - `AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController) :Goal loc`.
  - Para girar com `SetActorRotation`, desligue `bUseControllerRotationYaw` no CDO.
  - Subobjetos no CDO: `:CharacterMesh0` (`SkeletalMeshAsset`, `AnimClass`, `RelativeLocation/Rotation`) e `:CharMoveComp`.
- **Dobrar um osso no ABP por código:** `BlueprintTools.create_node` com `Animation|SkeletalControls|Transform(Modify)Bone` (precisa de `Animation|ConvertSpaces|LocalToComponent` antes e `ComponentToLocal` depois) e `connect_pins` (pino 0 = pose, 1 = Alpha, 3 = Rotation). A rotação **não** vem do `set_properties` (o pino exposto manda): use `set_pin_value` com a string `"pitch,yaw,roll"`. Alvo da animação: `ObjectTools.set_properties` em `{"node":{"boneToModify":{"boneName":"lowerarm_r"},"rotationMode":"BMM_Additive","rotationSpace":"BCS_ParentBoneSpace"}}`. No `lowerarm_r` do Manny, o yaw (2º valor) é a dobra do cotovelo (80 = antebraço horizontal para a frente) e o pitch (1º) abre/fecha o antebraço para os lados.
- **Medir a pose em números:** uma função do ABP que lê `GetSocketLocation(hand_r)` e converte com `InverseTransformLocation(GetActorTransform)` numa variável vetor, lida no Simulate com `get_properties` em `<ator>.CharacterMesh0.ABP_Customer_C_0`. Depois de compilar o ABP durante a simulação, o AnimInstance muda e o valor para de atualizar: pare e inicie o Simulate de novo antes de ler.
- **Objeto "na mão" do jogador sempre atrás da mão (UE 5.8):** a `FirstPersonMesh` do template usa `FirstPersonPrimitiveType = FirstPerson` e é desenhada na frente do mundo. Qualquer objeto segurado precisa do mesmo tipo (`Rendering|SetFirstPersonPrimitiveType`, valor `FirstPerson`) enquanto está na mão, e voltar a `None` ao soltar. Antes de mexer em offsets, meça as posições reais (sockets + bounds do objeto); aqui o livro já estava sobre a palma e o problema era só a renderização.
- **Testar o jogador com objetos na mão:** `BP_TestDriver` no BeginPlay (Delay → `PickUp` + `Array|Add` em `HeldBooks` → Delay → `Pawn|SetControlRotation` com o pitch desejado) e `CaptureEditorImage` durante o PIE; espere ~2 s depois do warmup (a primeira captura sai borrada de motion blur).
- **Ajustar pose/livros ao vivo no Simulate:** (1) o ABP só avalia a pose do NPC quando ele é **renderizado**; chame `CaptureViewport` (dentro de um `execute_tool_script`, que devolve só a imagem) antes de ler medidas; (2) variáveis do ABP `instance editable` podem ser mudadas com `set_properties` em `<ator>.CharacterMesh0.ABP_Customer_C_0`; (3) para prender um livro de teste: `ActorTools.get_root_component` + `set_parent_component(root, mesh)` e `set_actor_transform(..., worldspace=False)` dá o transform relativo ao Mesh (espaço do mesh: +Y frente, -X direita); (4) imagens do `CaptureViewport` dentro de script saem em base64 num arquivo grande: decodifique com Python (maior string base64 do arquivo).
- Compilar o `BP_Customer` com um Simulate recente pode devolver o erro "REINST_BP_Customer_C ... not valid" como exceção, abortando o script; é só um aviso. Rode os passos seguintes (salvar, etc.) em outra chamada.
- **Caminhada picotada com `bUseAccelerationForPaths`:** a aceleração do path following chega zerada em quadros alternados, por causa da ordem de tick. O `ShouldMove` (que exige aceleração ≠ 0) pisca, e o state machine fica alternando Idle/Walk. A correção foi uma cópia do ABP (`/Game/Library/Characters/ABP_Customer`) com o pino B do AND do `ShouldMove` em `true` (o `NotEqual(Acceleration)` foi apagado) e o limiar de velocidade em 3. Não edite o `ABP_Unarmed` do template.
- **NPCs travando uns nos outros (porta, corredor):** um jeito simples é trocar o ObjectType da cápsula no BeginPlay (`Collision|SetCollisionObjectType :Channel "ECC_Vehicle"`) e mandar ignorar esse canal (`Collision|SetCollisionResponsetoChannel :Channel "ECC_Vehicle" :NewResponse "ECR_Ignore"`). Eles se atravessam, mas o jogador (Pawn) continua batendo neles. Mapeamento dos ObjectTypeQuery: 1 WorldStatic, 2 WorldDynamic, 3 Pawn, 4 PhysicsBody, 5 Vehicle, 6 Destructible, 7 PlaceZone (nosso).
- **Fotografar NPCs em jogo:** durante o PIE, o `CaptureViewport` renderiza o mundo do **editor** (sem os atores spawnados), e o `ControlRotation` do jogador não é editável. Use **Simulate** (`StartPIE` com `bSimulate: true, playMode: PlayMode_Simulate`): a IA, as animações e os drivers rodam, e `SetCameraTransform` + `CaptureViewport(captureTransform)` fotografam o mundo simulado de qualquer ângulo. Drivers que dependem do jogador (cast do PlayerCharacter) falham no Simulate.
- **Ajustar um objeto preso a um osso:** prenda com `SnapToTarget` (posição e rotação). Assim, a rotação do objeto no mundo é a do osso. Leia essa rotação, calcule a rotação relativa desejada com matriz (Python local: eixos do FRotator, `rel = Hᵀ·desejado`), aplique com `set_actor_transform(worldspace=false)` e confira com foto. Variáveis que não são instance-editable (ex.: `State`) não aceitam `set_properties` na instância.
- **Driver de teste reutilizável:** `/Game/Library/Debug/BP_TestDriver`. Reescreva o EventGraph dele (apague todos os nós antes), coloque na cena, rode o PIE e depois tire o ator da cena. **Não apague o asset.**
- Para pôr livros na mão do jogador por script: `Class|BPBook|PickUp :self b :Index i :StackZ (i*4.5)` + `Utilities|Array|Add (Class|BPLibraryCharacter|GetHeldBooks :self pc) b`.
- **NPC deslizando sem animar:** o `ABP_Unarmed` (e o ABP do Third Person) calcula `ShouldMove = GroundSpeed > 0 && CurrentAcceleration != 0`. Movimento por IA só gera aceleração com `CharMoveComp.NavMovementProperties.bUseAccelerationForPaths = true` (no UE 5.8 isso fica dentro desse struct, e não solto no componente).
  - ⚠️ Mudar um **struct** de componente no CDO **não propagou** para a instância já colocada no nível. Aplique também na instância (`<ator>.CharMoveComp`) e salve o mapa.
  - Para depurar no PIE, leia o AnimInstance: `<ator>.CharacterMesh0.ABP_Unarmed_C_0`, propriedades `GroundSpeed`/`ShouldMove`. (`AnimScriptInstance` não é legível pelo get_properties.)
- **Widget em PIE:** o widget criado fica em `/Engine/Transient.UnrealEdEngine_0:GameInstance_1.WBP_X_C_0`. Leia as variáveis dele (ex.: `ListText`) para pegar a referência do TextBlock e depois `get_properties(['Text'])`.
- **Roteiro de teste sem mexer no personagem:** crie um ator temporário `BP_TestDriver` com o roteiro no BeginPlay (Delay → cast do player → SetControlRotation → chamadas). Coloque na cena, rode o PIE e consulte o estado. No fim, **apague o ator e o asset**. É mais seguro do que reescrever o BeginPlay do personagem.
- ⚠️ **CRASH:** `AssetTools.delete` de um Blueprint que acabou de ser usado no PIE (logo depois de `StopPIE` e de remover o ator) derrubou o editor com EXCEPTION_ACCESS_VIOLATION no "Force Deleting". **Salve antes** e apague o asset temporário **numa chamada separada, bem depois do PIE**. Melhor ainda: deixe o asset de teste para o usuário apagar, ou reaproveite-o.
- **Reescrever um grafo sem duplicar:** antes do `write_graph_dsl`, apague todos os nós menos a entrada (`|NomeDaFuncao`) e o `|ReturnNode` (`find_nodes(title='')` + `delete_node`). No EventGraph, apague tudo, inclusive os eventos.
- `Utilities|Array|MakeArray` no DSL aceita **1 elemento só**. Para arrays maiores, use uma variável local e vários `Utilities|Array|Add`.
- O getter de variável **da própria classe** (`Variables|Default|GetX`) não tem pino de alvo, então não dá para ler a variável de **outra instância** da mesma classe. Crie uma função (ex.: `GetRequested()`), que tem `self`. Entre classes diferentes use `Class|BPX|GetY :self obj`, que funciona.
- Setters entre classes funcionam com `(Class|BPCustomer|SetSpawner :self c :Spawner self)`. O read-back mostra `Variables|Default|SetX`, mas o `self` do nó aponta para o alvo certo (confira com `get_node_infos`).
- `Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "F" :Time t :bLooping false` funciona para timers que se rearmam sozinhos (intervalos variáveis).
- `Game|SpawnActorfromClass :Class "<BP>_C" :SpawnTransform ... :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"` devolve a referência já tipada. O BeginPlay do ator spawnado roda **antes** dos setters; o que depende de referências fica para uma chamada explícita depois (aqui, `StartPath`).
- `ActorTools.set_actor_transform` usa o parâmetro **`xform`**, e não `transform`.
- **NPC parando antes do alvo:** o `SimpleMoveToLocation` para por volta de 40 cm antes. Para encostar (ex.: no balcão), faça a aproximação fina: `AI|Navigation|StopMovement :self (Pawn|GetController)` + `Pawn|Input|AddMovementInput` a cada tick até ficar a menos de 6 cm, com timeout.
- `CaptureViewport` aceita `captureTransform` e fotografa de qualquer ponto **sem mover a câmera do editor**. Foi assim que lemos as lombadas dos livros.

### Aprendizados de 2026-11-07 (entrada do monstro, cliente travado)
- `write_graph_dsl` recebe o parâmetro **`code`** (não `dsl`); `add_function_graph`/`remove_function_graph` usam `graph_name`; `add_function_param` usa `graph`, `param_name`, `param_type`, `input_param`; `create_node` usa `pos`; `connect_pins` usa `output_pin`/`input_pin` (PinID `{direction, index_id, node}`). Parâmetros novos só funcionam em `(CallFunction|X self Dt)` depois de `compile_blueprint`; funções com parâmetro pedem `self` como 1º argumento.
- **Trocar quem uma chamada do EventGraph chama sem reescrever o grafo** (útil quando há expressões enormes): crie uma função nova que faz o `if`/despacho, `create_node('CallFunction|NovaFuncao')`, `delete_node` da chamada antiga, `connect_pins` do pino exec de origem (índice 0 do `IfThenElse`/macro) e do `DeltaSeconds` do evento (saída 2). Foi assim que o Tick do `BP_Apparition` passou a chamar `FlickDispatch` e o do Director `WatchGate`. Para **acrescentar** uma chamada no fim de uma função: `create_node` + `connect_pins` do `then` do último nó e do pino do parâmetro na entrada da função.
- Nomes: bool `bX` vira `Variables|Default|GetX/SetX` na escrita; o `|SetbX` do read-back falha. Uma função chamada `SetX` colide com o setter da variável `X`. `(elif ...)` tem que ser a **última forma** dentro do `if`/`elif`, e o `else` do `elif` fica dentro dele. `AddMovementInput` e `SetActorLocation` com `self` implícito pedem os pinos por nome (`:WorldDirection`, `:ScaleValue`, `:NewLocation`, `:NewRotation`).
- `execute_tool_script` não segura exceção de `get_properties` em ator **recém-destruído** (derruba o script). `LogsToolset.GetLogEntries` com `category` vazio devolve tudo; para logs longos leia `Saved/Logs/library_project.log` com Python. `StartPIE` retorna "PIE ended before warmup completed" mesmo com o PIE rodando: confira com `IsPIERunning`.

### Aprendizados da Etapa 2c (sistema no computador, UI interativa)
- **Botões e campos de texto funcionam pelo MCP:**
  - `UMGToolSet.BindToEventProperty(widgetBlueprint, eventName "OnClicked", propertyName "BtnX", propertyClass "/Script/UMG.Button")` cria no EventGraph um nó `K2Node_ComponentBoundEvent` com type_id `AddEvent|OnClicked(BtnX)`.
  - Depois, `create_node("CallFunction|MinhaFuncao")` e `connect_pins` do pino `then` do evento para o `execute`. Para EditableTextBox, use `OnTextChanged` com `propertyClass "/Script/UMG.EditableTextBox"`.
  - O widget precisa ser variável (`ToggleWidgetAsVariable`) antes do bind.
- **Linhas dinâmicas:** use um widget de linha (`WBP_Row`) com uma variável `Owner` tipada como o widget pai e uma função `Setup(...)`. O `OnClicked` dele chama `Owner.OnRowClicked(...)`. A referência circular WBP_Row ↔ WBP_LibrarySystem compila sem problema. Crie o pai (com a função vazia) e compile **antes** de criar o filho.
- **Type_ids de UMG:**
  - `Variables|<NomeDoWBP>|GetX` para os widgets-variável (com underscore, ex.: `Variables|WBP_Row|GetLabel`).
  - `Widget|SetText(Text)` (TextBlock), `Widget|GetText(TextBox)` / `Widget|SetText(TextBox)` (EditableTextBox), `Widget|Panel|ClearChildren`, `Widget|Panel|AddChild :Content`, `Widget|SetVisibility :InVisibility "Collapsed"`, `Widget|SetIsEnabled :bInIsEnabled`, `Widget|RemovefromParent`.
  - `UserInterface|CreateWidget :Class "<WBP>_C" :OwningPlayer pc` devolve a referência já tipada.
  - `UserInterface|Viewport|AddtoViewport :ZOrder n`, `Input|SetInputModeUIOnly :PlayerController :InWidgetToFocus`, `Input|SetInputModeGameOnly` e `Class|PlayerController|SetShowMouseCursor :bShowMouseCursor`.
- **Propriedades de widget via `set_properties`:**
  - TextBlock: `Text` (string simples), `Font: {Size}`, `ColorAndOpacity: {SpecifiedColor: {R,G,B,A}}` e `WrapTextAt`.
  - Border: `BrushColor` e `Padding`. EditableTextBox: `HintText`. Qualquer widget: `Visibility: "Collapsed"`.
  - Slots de VerticalBox/HorizontalBox: `Size: {SizeRule: "Fill", Value}` e `Padding`.
  - CanvasPanelSlot em tela cheia: `LayoutData` com Anchors 0..1 e Offsets 0.
- **`==` entre strings não liga** ("Could not connect pin Out to A"). Use `Utilities|String|EqualExactly(String)`. Para "diferente", use `(not (EqualExactly a b))`. `select` funciona com strings.
- **Parâmetros de `fn` são usados pelo nome:** `(fn F (Doc Titles) ... Doc ...)`. Parâmetros declarados com `add_function_param`/`add_object_function_param` antes.
- **`compile_blueprint` sempre devolve `None`**, mesmo com erro. Confira com `LogsToolset.GetLogEntries(pattern "LogBlueprint: Error")`. Já o `CompileWidgetBlueprint` devolve `true`/`false`.
- **"Unclosed parenthesis"** em DSL longo: conte os parênteses localmente (Python, ignorando o que está entre aspas) antes de mandar. O erro de parse não cria nós.
- **Ler uma DataTable no DSL (feito com `DT_Books`):** `(bind row (Utilities|GetDataTableRow :DataTable "/Game/.../DT.DT" :RowName n) (:then ...) (:RowNotFound ...))`; as continuações ficam **fora** da chamada, dentro do `bind`. O pino de saída já vem tipado (`Utilities|Struct|BreakS<Nome>` desmonta). Linhas: `DataTable|GetDataTableRowNames` + `for`. Compare strings com `Utilities|String|EqualExactly(String)` (o `==` genérico não liga). Reescrever uma função existente com `write_graph_dsl` pode deixar **nós órfãos**: confira com `find_nodes` + `get_node_infos` e apague com `delete_node`. O DSL de `Text` em DataTable aparece como `NSLOCTEXT` no `get_rows`.
- **Trocar um nó de um grafo grande sem reescrever:** foi assim que o `PlayBell` do `TrySpawn` virou `OnSpawned`. Leia os pinos com `get_node_infos`, crie o nó novo, refaça as ligações de `execute`, `self` e `then` e apague o antigo.
- **Roteiro de teste:** `SetControlRotation` seguido de um trace **no mesmo frame** ainda usa a câmera antiga. Ponha `Delay 0.5` entre a mira e o `OnInteractPressed`.
- **`CaptureEditorImage` com `{}`** fotografa a janela do editor **com o PIE e a UI** (widgets aparecem). O base64 vem salvo em `tool-results/`. Decodifique com Python.
- **Espera no Bash:** `sleep` solto é bloqueado. Use `run_in_background: true` (você é avisado quando termina) e, enquanto isso, consulte `GetLogEntries`.

### Aprendizados da Etapa 2d (subtelas, shell + telas filhas)
- **Slot de VerticalBox/HorizontalBox:** o tamanho "auto" é `Size: {SizeRule: "Automatic", Value: 1.0}`. `"Auto"` falha em silêncio ("could not be set: Size").
- **Cor de Button:** `WidgetStyle: {Normal/Hovered/Pressed/Disabled: {TintColor: {SpecifiedColor}}}`. A tinta é **linear** e a tela mostra sRGB, então valores como 0.07 aparecem bem mais claros (≈0.3). Para fundo escuro use ~0.01–0.04.
- **EditableTextBox:** só tem `WidgetStyle` (`BackgroundColor`, `ForegroundColor`, `FocusedForegroundColor`, `TextStyle: {Font: {Size}}`). `BackgroundColor` solto dá erro.
- **Widget filho em outro widget:** `AddWidget` aceita `widgetClass` = `/Game/.../WBP_X.WBP_X_C`, e `ToggleWidgetAsVariable` expõe `Variables|<Pai>|GetX`.
- **Setter `SetOwner` entre classes vira `Actor|SetOwner`** (AActor::SetOwner) e liga errado. Crie uma função `Bind(InOwner)` dentro de cada tela e chame `Class|WBPScreenX|Bind :self ... :InOwner self`. Evite variáveis com nome de função de AActor (Owner, Name, Tag…) se for escrever setter de outra classe.
- **Ordem de criação (tela filha ↔ pai):** crie função/variável stub, **compile os dois**, e só então escreva os corpos. Antes do compile o nó `Class|WBPScreenX|Refresh` vira `ControlActor|Refresh` no read-back e na prática liga errado.
- **O read-back mente nos nomes** (`Baseline|GetSystem`, `ControlActor|Refresh`, `Class|ComboBox(Object)|GetItems`): o que vale é o pino `self` em `get_node_infos` (tipo "WBP Library System Object Reference" etc.).
- **`write_graph_dsl` não substitui, soma.** Limpe antes: apague tudo menos os nós `K2Node_FunctionEntry`/`K2Node_FunctionResult` (pelo refPath). Use um helper `clear(graph)`. `write_graph_dsl` também compila: se **outra** função ainda aponta para widget removido, a escrita grava mas devolve erro. Limpe/neutralize essas funções antes.
- **`remove_function_graph(blueprint, graph_name)`** e `RemoveWidget` (apaga a subárvore) funcionam. Ao trocar uma tela inteira: limpe o EventGraph (`find_nodes title=''` + `delete_node`), apague as funções, remova a árvore e recrie.
- **Override de função de widget:** `add_function_graph` com o nome do evento nativo (`OnPreviewKeyDown`) cria o override com `MyGeometry`, `InKeyEvent` e retorno `EventReply`. Use `Widget|EventReply|Handled` / `Unhandled` no `return`.
- **Comparar tecla:** `==` entre `Key` e `MakeKey` não liga. Funciona comparar `Input|Key|GetKeyDisplayName` (convertido com `ToString(Text)`) com `"Escape"`, `"P"`, `"Gamepad Face Button Right"`. `==` com enum literal (`EUINavigationAction`) também não liga.
- **Teclado/controle exigem widget focável:** com `SetInputModeUIOnly(widget)`, o `bIsFocusable` do shell precisa estar `true` (CDO via `ObjectTools.set_properties`, depois compile e salve). Senão `OnPreviewKeyDown` nunca dispara.
- **Atenção com atalhos de letra:** `OnPreviewKeyDown` tunela antes do campo de texto. Use um guard (`Widget|HasAnyUserFocusedDescendants` nos EditableTextBox) para não roubar a digitação.
- **Tipos de variável em `add_variable`:** `bool` (não `boolean`), `int`, `string`. Array: `container_type: "ARRAY"`. Variável local de função: passe `graph`.
- **`Utilities|Operators|Less(<)` com string não liga.** Foi preciso escrever `StrLess` (loop de `GetCharacterAsNumber` sobre `ToLower`) e `SortOrder` (rank por contagem). Os ids no DSL podem ficar com minúsculas diferentes (`AddBooktoLoan`).
- **Nós de outra classe ficam desatualizados** no catálogo de um BP já aberto (o personagem e o `BP_TestDriver` ainda listavam funções antigas). Prefira que o widget novo busque o que precisa (ex.: o shell lê o texto do papel pelo `RequestWidget` do personagem) em vez de editar o personagem.
- **`GetLogEntries`:** passe `category: ""` (o padrão é "LogsToolset", que não existe).
- **Teste de tela:** driver com `ShowRequest` + `OpenSystem` do personagem (caminho real), delays de 8 s e `CaptureEditorImage` a cada etapa. `PressKey` do SlateInspector **não** aciona o `OnPreviewKeyDown` no PIE.
- Para ler a imagem do `CaptureEditorImage`: o arquivo em `tool-results/` tem o base64 dentro; extraia com `re.search(r'[A-Za-z0-9+/=]{5000,}', s)` e grave o PNG no scratchpad.

- **`SetText` por código não dispara `OnTextChanged`** do EditableTextBox. Depois de alterar o texto pelo teclado virtual, chame a função de refresh da lista manualmente (`KeyboardTyped`).
- **Ocultar por dispositivo:** `Input|Key|IsGamepadKey` no `OnPreviewKeyDown` e `OnPreviewMouseButtonDown` (override via `add_function_graph`) bastam para saber se o jogador está no controle.
- **Pôr um campo ao lado de um botão:** `UMGToolSet.WrapWidgets(widgetBlueprint, widgets=[campo], wrapperClass=/Script/UMG.HorizontalBox)` cria o HBox em volta do campo, e depois `AddWidget` no wrapper. Ajuste o slot do campo para `Fill`.
- **`SizeBox`:** `Layout|SizeBox|SetWidthOverride` (e `WidthOverride`/`HeightOverride` via `set_properties`) para teclas de largura fixa.
- **Widget criado em loop** (`UserInterface|CreateWidget` + `Widget|Panel|AddChild`) funciona para montar as teclas; `BuildKeys` com flag `Built` evita duplicar.
- **`BoxOverlapActorsWithOrientation` no DSL:** o pino `ObjectTypes` não aceita `MakeArray` do DSL. Escreva a chamada sem ele, depois `create_node Utilities|Array|MakeArray`, `set_pin_value` no item `[0]` (`ObjectTypeQuery4`) e `connect_pins` para `ObjectTypes`. `Math|Vector|vector-vector` não existe na escrita: use `(- a b)`.
- **Inserir uma checagem no meio de uma função grande** (ex.: `StackFree` em `GetCounterStack`): crie a função auxiliar com DSL e depois, no grafo grande, `break_pins` da ligação `then → Return`, crie o `CallFunction`, ligue `exec`, as entradas e a saída ao pino `Valid` do `Return`.

- **Foco em UMG:** `Widget|SetUserFocus (widget, PlayerController)` coloca o foco (confirme com `Widget|HasKeyboardFocus`/`HasAnyUserFocus` + `PrintString`). Chame depois do widget estar na viewport (use `Utilities|Time|SetTimerbyFunctionName ... 0.1–0.2 s`). **O Button do UMG não muda de aparência com foco**; faça o destaque por conta própria (`Button|Appearance|SetBackgroundColor` com `Utilities|Struct|MakeLinearColor`).
- **Eventos nativos sem retorno** (`OnAddedToFocusPath`, `OnRemovedFromFocusPath`) **não** podem ser criados com `add_function_graph` (erro "must be placed as an event node"). Use `add_event(blueprint, event_name, position)`, crie funções próprias (`HlOn`/`HlOff`) e ligue `then` → `CallFunction|...`. Funções com retorno (`OnPreviewKeyDown`, `OnPreviewMouseButtonDown`) sim, via `add_function_graph`.
- **Tick num widget** criado do zero: `create_node('AddEvent|UserInterface|EventTick')` e ligue `then` a um `CallFunction`.
- **Foto do PIE:** se uma janela flutuante (ex.: "Message Log") abrir na frente, `CaptureEditorImage` fotografa ela. Use `SlateInspectorToolset.Windows(action: "list")` e `action: "close", index: N` para fechá-la.

- **Prévia 3D em UMG (SceneCapture → Image), sem material:** `Rendering|CreateRenderTarget2D` (sem pino de world context: não passe `self`), `Class|SceneCaptureComponent2D|SetTextureTarget :self cap :TextureTarget rt`, `Rendering|SceneCapture|ShowOnlyActorComponents cap self` e `Appearance|SetBrushResourceObject (Image) rt`. Configure no componente (`set_properties`): `CaptureSource: SCS_FinalColorLDR`, `bCaptureEveryFrame/bCaptureOnMovement: false`, `PrimitiveRenderMode: PRM_UseShowOnlyList` e `ShowFlagSettings: [{ShowFlagName, Enabled:false}]` para Atmosphere/Fog/VolumetricFog/Cloud/Bloom (senão o fundo sai claro). Chame `Rendering|SceneCapture|CaptureScene` depois de trocar a malha.
- **Bounds de malha:** `StaticMesh|GetBounds` devolve uma struct; use `Math|BoxSphereBounds|BreakBoxSphereBounds` (`(bind (_origin _extent _radius) ...)`).
- **Criar Actor BP com componentes:** `BlueprintTools.create(folder_path, asset_name, asset_type=/Script/Engine.Actor)` + `ActorTools.add_component(owner=<BP>, component_type, name)` e `set_properties` em `<BP>_C:<Nome>_GEN_VARIABLE`. `set_parent_component` cria o pivô.
- **Mudar propriedade de widget (ex.: Visibility) exige recompilar o WBP** para valer no PIE.
- **Mapa título→sinopse:** `add_variable(type_name='string', container_type='MAP')` + `set_properties` no CDO com um objeto JSON (conferido: 19 entradas).
- **Fotos do PIE:** o `CaptureEditorImage` demora a refletir o estado; tire a foto alguns segundos depois do evento do roteiro e use `sleep` em background para sincronizar.

- **Surgery em função grande (ConfirmLoan, UpdateWalk):** liste os nós com `find_nodes` + `get_node_infos` e mostre só `type_id`, pinos `Exec` e vizinhos. Para trocar uma chamada: `delete_node` dos antigos, `create_node` do novo, `connect_pins` de `then`/`execute`/entradas. `ForEachLoop` de `GetAllActorsOfClass` dá elemento **Actor**: para chamar função do BP, ponha um `Utilities|Casting|CastToBP_X` entre o loop e a chamada.
- **`DestroyActor` do cliente destrói os livros presos na mão?** Para não perder o ator, solte (`DetachFromActor`), oculte e dê um `State` próprio (6 = emprestado) antes. Foi como o livro emprestado sobrevive para a devolução.
- **DSL entre classes:** `(!= a b)` funciona para objetos (o id `Utilities|NotEqual(Object)` do read-back **não** existe na escrita). Dentro do próprio BP use `(CallFunction|Fn :self x ...)` para chamar função em outro objeto da mesma classe.
- **Pino `Apply` (bool) literal:** `(Utilities|Array|SetArrayElem arr i true)` grava, mas o read-back mostra `"true"`.
- **Teste integrado longo (empréstimo → devolução):** o roteiro do `BP_TestDriver` rodou em tempo real (o jogo não fica lento sem foco). Combine `Delay` generosos (30–40 s) com `PrintString` rotulado (`T0 … T6`) e leia com `GetLogEntries`. O devedor ainda **está na loja** enquanto sai, e `PickReturner` o exclui de propósito: espere ele sumir (~30 s) antes de forçar `TrySpawn`.
- **Timer do sistema:** use `Bash sleep N` em `run_in_background` para sincronizar; cada notificação chega depois (consulte o log com `GetLogEntries` mesmo assim).

### Aprendizados do visual Win95 (2026-10-27)
- **Estilo em lote:** um `execute_tool_script` percorre `UMGToolSet.GetWidgets` de cada WBP e aplica `set_properties` por classe/nome (TextBlock, Border, Button, EditableTextBox). Dentro do script os nomes são completos (`UMGToolSet.UMGToolSet.GetWidgets`); em `call_tool` direto o `tool_name` é curto (`GetWidgets`) e o `toolset_name` é `UMGToolSet.UMGToolSet`.
- **Moldura/janela:** `WrapWidgets` (Border) várias vezes + `RenameWidget`; `AddWidget` aceita `childIndex` para inserir antes de um irmão. Relevo falso = Borders aninhados com padding assimétrico.
- **Botão quadrado:** `RoundedBox` com `cornerRadii` 0 e `outlineSettings.width`. `Disabled` precisa ser definido no estilo, senão fica na cor antiga.
- **`HintText = ''` apaga o texto-dica** e não dá para recuperar (assets são binários). Leia antes de mexer.
- **Não use `ObjectTools.list_properties`** em TextBlock/Border: devolve ~15 KB. Prefira `get_properties` com nomes conhecidos (`BrushColor`, `Padding`, `ColorAndOpacity`, `Font`, `WidgetStyle`).
- **Cor do texto em botão:** `ColorAndOpacity` com `colorUseRule: UseColor_Foreground` faz o texto seguir `normalForeground`/`hoveredForeground` do botão.
- **`Hl`/`HlOn` multiplicam o fundo do botão por 7** (`SetBackgroundColor`): em cinza vira branco, em branco não muda.
- **Testar a tela sem teclado:** driver temporário com `(event EventBeginPlay (Delay 3) (GetAllActorsOfClass BP_LibrarySystem_C) (cast do GetPlayerCharacter → OpenSystem))`; no PIE, `SlateInspectorToolset.Snapshot` lista os botões do UMG com `ref` e `Click` troca de aba. `CaptureEditorImage` sai em base64 num arquivo: decodifique pegando a maior string base64.
- `save_assets` com lista vazia salva **tudo** que está sujo, inclusive o mapa.

### Aprendizados do agachar (AnimGraph, 2026-10-27)
- **Não existe tool de importação de FBX nem de IK Rig/Retargeter**: o usuário importa e retargeta na UI do editor. O MCP só vê o resultado (`AssetTools.get_asset_tags` mostra o skeleton e a duração).
- **AnimGraph não sai no `read_graph_dsl`** (devolve vazio). Para ver a ligação, use `find_nodes` + `get_node_infos` e imprima só `connected_pins`. O script do `execute_tool_script` precisa devolver um **dict**.
- **Nós de animação:** `create_node` com `Animation|Blends|BlendPosesbybool` (pino 0 = verdadeiro, 1 = falso, 4 = `bActiveValue`) e `Animation|Sequences|SequencePlayer`. A sequência: `set_properties` no nó com `{"Node":{"Sequence":"<asset>","bLoopAnimation":true}}`. Para ganhar o pino de `PlayRate`: leia `ShowPinForProperties`, ponha `bShowPin: true` na entrada `PlayRate` e regrave o array inteiro.
- **Parâmetros que confundem:** `add_variable(name, type_name)`, `add_function_graph(graph_name)`, `create_node(graph, type_id, pos)`, `connect_pins(output_pin, input_pin)` e `break_pins` (mesmos nomes). `find_nodes` exige `graph` e `title`.
- **Lógica em ABP:** o `EventGraph` aceita DSL. Para somar lógica sem reescrever o evento, crie uma função com DSL (`UpdateCrouch`), `create_node CallFunction|UpdateCrouch` e ligue ao `then` do último `Set` do `EventBlueprintUpdateAnimation`.
- **Um `Delay` dentro de um `for` roda uma vez só.** Para andar por N segundos num teste, use `EventTick` com `select` no tempo de jogo (`Utilities|Time|GetGameTimeinSeconds`).
- **Corpo e mãos:** o corpo do personagem (`CharacterMesh0`, escondido do dono) é quem toca a animação; a `FirstPersonMesh` copia a pose (CopyPoseFromMesh). Troque o `AnimClass` do corpo no CDO (`...Default__BP_LibraryCharacter_C:CharacterMesh0`).

### Enhanced Input pelo MCP (funciona)
- Input Action: `DataAssetTools.create(asset_type=/Script/EnhancedInput.InputAction)`. O padrão já é ValueType Boolean.
- Mapping Context: `DataAssetTools.create(asset_type=/Script/EnhancedInput.InputMappingContext)`, depois `set_properties(imc, {"DefaultKeyMappings":{"mappings":[{"action":"/Game/.../IA_X.IA_X","key":"E","triggers":[],"modifiers":[]}, ...]}})`. Nomes de tecla: `E`, `C`, `RightMouseButton`, `Gamepad_FaceButton_Left/Right/Bottom`, `Gamepad_LeftTrigger`...
- Adicionar ao jogador: `(Input|AddMappingContext :self (PlayerController|LocalPlayerSubsystems|GetEnhancedInputLocalPlayerSubsystem (Game|GetPlayerController 0)) :MappingContext "/Game/.../IMC_X.IMC_X" :Priority 1)`.
- **Evento:** o DSL não cria. Use `create_node` com `Input|EnhancedActionEvents|IA_X`, que tem saídas `Started`, `Triggered`, `Ongoing`, `Canceled`, `Completed` e `ActionValue`, depois `connect_pins` para um `CallFunction|...`.
- Ao chamar função com argumento no DSL, use **keyword** (`(CallFunction|F :Delta x)`). O argumento posicional cai no `self`.
- Eventos nativos de Character disponíveis no DSL: `EventOnStartCrouch` / `EventOnEndCrouch (HalfHeightAdjust ScaledHalfHeightAdjust)`.

### Testes de input
- O `SlateInspectorToolset.PressKey` **não chega** ao pawn do PIE: o raio de debug nem é disparado. O teste de gameplay com teclado precisa ser feito pelo usuário. Pelo MCP dá para conferir o estado durante o PIE (`find_actors` + `get_properties` enxergam o mundo do PIE).
- `StartPIE` aceita `startTransform`, o que é útil para nascer já de frente para algo.
- **Roteiro de teste completo:**
  - No BeginPlay, escreva via DSL uma sequência de `Delay`, depois `Pawn|SetControlRotation` com `FindLookatRotation` (câmera → alvo), depois `CallFunction|Interact`. Para teleportar, use `SetActorLocation`.
  - Guarde referências que vão mudar (ex.: o livro que será solto) numa variável de debug **antes** da ação.
  - Depois do teste, reescreva o BeginPlay sem o roteiro e apague a variável de debug.
- **Teste automático de interação (funciona):** ligue temporariamente `EventBeginPlay → Delay 1.5 → Interact`, com `startTransform` de frente para o alvo e o pitch em -10. Depois de `StartPIE`, leia o estado com `find_actors` + `get_properties` e tire foto com `CaptureEditorImage`. Para fotografar o livro na mão, deixe um intervalo longo (cerca de 12 s) antes de um segundo `Interact`. **Remova o teste ao terminar.**
- O `GetLogEntries` com o padrão `BlueprintUserMessages` mostra os PrintString do PIE.

- GameMode do mapa: no ator `/Script/Engine.WorldSettings`, use `set_properties` com `{"DefaultGameMode": "/Game/.../BP_Y.BP_Y_C"}`.
- `CaptureViewport` exige `annotations` (pode ir com tudo zerado e `classFilter: null`). A imagem vem em base64 grande demais e é salva num arquivo em `tool-results/`. Decodifique com Python para PNG no scratchpad e abra com Read. `CaptureEditorImage` funciona do mesmo jeito.
- `StartPIE` costuma retornar "PIE ended before warmup completed" mesmo **com o PIE rodando**, porque o editor sem foco roda a 3 fps. Confirme com `IsPIERunning` e use `warmupSeconds: 0`. Durante o PIE, o `find_actors` enxerga o mundo do PIE.
- O contador de atores do Outliner pode mostrar bem menos que o `find_actors` (2.559 contra 8.038), porque ele não conta os filhos de GroupActor. Não é perda de atores.
- ⚠️ `add_to_scene_from_class`: o `xform` usa `location`/`rotation`/`scale` (rotator). Com `translation` o ator nasce em (0, 0, 0) **sem erro**. Confira com `get_actor_transform`.
- `add_to_scene_from_class` usa o `name` como nome do objeto, mas o label nem sempre fica igual. Sempre chame `set_label` depois.
- `AssetTools.duplicate` de um mapa cria o asset **na memória**. O `.umap` só aparece no disco depois de `save_assets`. O `_BuiltData` **não** é duplicado, mas com Lumen isso não pesa muito.
- O NavMeshBoundsVolume tem um brush padrão de 200 cm. Para cobrir uma área, use a escala do ator (tamanho desejado ÷ 200).
- Os labels podem enganar. Conferir as dimensões com `get_actor_bounds` é o jeito mais confiável de entender o que um ator é (`CheckoutBlock_2`, por exemplo, é o balcão).
- O comando `find_actors` sem filtro devolve cerca de 8 mil atores. Agregue tudo dentro de um script e devolva só o resumo.

### Aprendizados da migração para structs (2026-10-29)
- **Chamar função do mesmo BP no DSL:** o argumento posicional cai em `self`. Use argumentos nomeados: `(CallFunction|NormDoc :Doc x)`, `(CallFunction|MarkReturned :Index i)`. Em função de outra classe, o alvo vem primeiro: `(Class|BPLibrarySystem|GenreOf sys :Title t)`.
- **Struct de usuário:** `add_struct_variable(..., container_type="ARRAY")`; nós `Utilities|Struct|MakeS<Nome>` (pinos na ordem dos campos) e `BreakS<Nome>` (`(bind (a b c) (Break ...))`). Confira as ligações reais com `get_node_infos`: o read-back junta os Break e esconde o pino usado.
- **O read-back mente em `type_id` de nós de outra classe** (`Capture|GetState`, `TakeRecorder|Panel|GetMode`, `Baseline|GetSystem`, `Class|WBPKeyButton|Setup` para o Row). Ao reescrever, use os ids reais, achados com `find_node_types` no grafo (`Class|BPBook|GetState`, `Class|WBPLibrarySystem|GetSystem`, `Class|WBPRow|Setup`). `GetIdentity` devolve (Nome, Doc): desmonte os dois explicitamente.
- **Reescrever uma função existente deixa nós órfãos** em alguns casos; um `write_graph_dsl` que falha **grava o grafo pela metade**. Varra a alcançabilidade a partir do `FunctionEntry` (exec adiante, entradas de dados para trás) e apague o resto com `delete_node`.
- **Teste de UI no PIE:** `SlateInspectorToolset.Click` só dá foco em botão UMG (não ativa); prefira o driver chamando as funções do widget (`ShowTab`, `PickUser`, `SelectUser`). `Screenshot` vem em base64 enorme: salve em arquivo, decodifique com Python para PNG no scratchpad e abra com Read.

### Aprendizados da Etapa 2f (computador no balcão e sala de leitura, 2026-10-29)
- ⚠️ **`ActorTools.set_actor_transform` só com `location` ZERA a rotação** (pitch, yaw e roll voltam a 0), apesar do texto "campo não definido = não muda". Cadernos achatados (pitch 0, roll 90) ficaram em pé. Ao mover, leia antes `get_actor_transform` e reenvie a rotação inteira (`location` e `rotation` completos).
- **Mover um `GroupActor` não leva os membros** (bounds dos membros não mudam): mova cada `StaticMeshActor` do grupo, e depois apague o grupo vazio. Apagar um GroupActor não apaga os membros: apague os membros primeiro.
- **`ObjectTools.set_properties`:** o parâmetro é `values` (string JSON) e vetores só aplicam bem em texto do Unreal: `{"BoxExtent":"(X=36.0,Y=40.0,Z=28.0)"}`. Com `{"x":..,"y":..,"z":..}` só o X pegou. `get_properties` usa `properties` (lista de nomes), não `property_names`.
- **Override de material numa instância:** `set_properties` no `StaticMeshComponent0` com `{"OverrideMaterials":[null,"/Game/.../MI_X.MI_X",null,null]}` (a lista tem um item por slot; `get_material_slots` dá a ordem).
- **`MakeArray` dentro do DSL nem sempre liga:** em `BoxOverlapActorsWithOrientation` e `SphereTraceForObjects` de uma função **nova** deu "Could not connect pin Array to ObjectTypes". Escreva o DSL **sem** o argumento do array (o compile reclama do pino), depois `create_node Utilities|Array|MakeArray`, `connect_pins` (saída `Array` → pino `ObjectTypes`) e `set_pin_value` no `[0]` (`"ObjectTypeQuery4"`). Falhas do `write_graph_dsl` deixam nós pela metade: apague a função e recrie.
- **Nome de função apagada fica reservado até compilar:** `remove_function_graph(blueprint, graph_name)` + `add_function_graph` do mesmo nome devolve `Nome_0`. Compile entre os dois. O BP não enxerga o próprio tipo ao escrever o DSL (sem `Class|BPSelf|F`, ou seja, sem recursão); encadeie chamadas a partir de outro BP.
- **Teste rápido de função de BP:** crie um Actor temporário (`BlueprintTools.create`, `add_object_variable` + `set_variable_instance_editable`) com `EventBeginPlay` chamando a função e `PrintString`; coloque no mapa, ligue a variável com `set_properties`, `StartPIE` (o aviso "PIE ended before warmup" é normal), leia `LogsToolset.GetLogEntries(category="LogBlueprintUserMessages")`, `StopPIE` e remova os atores. Não apague o asset do BP logo depois do PIE (derruba o editor): apague pelo Content Browser.
- **Textura nova pelo MCP:** `TextureTools.import_file` com PNG em disco (`C:/...`); **não sobrescreve** asset existente. Importe com outro nome, religue o material e apague o antigo (`get_referencers` devolve `None`, não lista vazia, quando ninguém referencia).
- **PNG sem bibliotecas:** não há Pillow neste Python. `pngkit.py` (zlib + struct, fonte 5x7) foi usado para desenhar a tela do computador. Para descobrir o mapeamento UV de um slot, gere um PNG de teste com gradiente (R = U, G = V), com grade rotulada, aplique no slot e fotografe.
- **Foto do viewport:** `CaptureViewport` sempre estoura o limite e salva em `tool-results/`. Decodifique com um script que pega a maior sequência base64 (veja o item de `CaptureViewport` acima). O modelo escuro de "câmera" que aparece nas fotos é o ícone da `CineCameraActor`, só existe no editor.

### Aprendizados de 2026-11-22 (sessão noturna)
- **PIE rápido sem o usuário:** traga a janela para a frente com `(New-Object -ComObject WScript.Shell).AppActivate((Get-Process UnrealEditor).Id)` antes de esperar; sem foco o PIE roda a ~3 fps.
- **Fotos de fases rápidas:** o `CaptureEditorImage` chega alguns segundos atrasado. No driver, `Development|ExecuteConsoleCommand :Command "slomo 0.12"` deixa tudo 8× mais lento.
- **Sem módulo no DSL** (`%` não existe). Para ângulos, some e deixe `Cos`/`Sin` darem a volta.
- **Erro `REINST_BP_Customer_C_0 ... not valid`** em `compile_blueprint`/`write_graph_dsl` do `BP_Customer` interrompe o script, mas a escrita e a compilação acontecem. Faça cada passo numa chamada e confira com `read_graph_dsl`.
- **Child actor:** `set_properties` em componente de child actor é recusado (`cac.ExperimentalAllowPerInstanceChildActorProperties`). Clientes colocados à mão no mapa ficam na pose de referência; crie-os pelo `TrySpawn` do spawner.
- **Raios e clientes:** a cápsula do cliente (`ECC_Vehicle`) não bloqueia `TraceTypeQuery1`; para folga entre clientes, meça a distância entre eles.

### Armadilha: limpar pacotes pelo MCP (2026-10-30)
- ⚠️ **Nunca apague pastas de assets pelo MCP em lote.** `AssetTools.list_folders` devolve caminhos **sem o prefixo `/Game/`**, então uma checagem do tipo `k.startswith(pasta + '/')` contra os caminhos `/Game/...` nunca bate e a rotina apaga **tudo**, pasta por pasta, na ordem alfabética. Uma chamada demorou mais que o limite do MCP, ficou rodando no editor (que travou) e apagou o Wall Decor, o Jobsite VOL.12, o Police HQ e quase todo o Apartment. Foi recuperado de uma cópia e re-adicionando pela Fab.
- **Como limpar com segurança:** (1) calcular a lista dos assets usados (BFS em `AssetTools.get_dependencies` a partir do nível e de `/Game/Library/**`, só dentro das pastas dos pacotes) e gravar em arquivo; (2) conferir que todos existem em disco; (3) **simulação**: listar o que seria apagado e procurar nela qualquer item em uso; (4) apagar com `rm` **pelo sistema de arquivos**, de preferência com o editor fechado; (5) conferir de novo a lista. Antes de qualquer apagamento em massa, copiar o que está em uso para fora do projeto.
- **Se o editor foi aberto com assets faltando:** o nível carrega com as malhas vazias (`StaticMesh = None`) em memória, mesmo com o arquivo em disco intacto. Depois de restaurar os assets, recarregue com `SceneTools.load_level('/Game/Library/Maps/L_Library')` (ou File → Revert), **sem salvar antes**.

### Medir desempenho (2026-10-31)
- **`/Game/Library/Debug/BP_PerfDriver`** (fica no projeto, fora da cena): no BeginPlay roda `r.ProfileGPU.ShowUI 0`, aplica `ExtraCmd` (string, editável por instância; ex.: `scalability 2`, `r.Lumen.HardwareRayTracing 0`), espera 5 s e roda `profilegpu` 3 vezes (com 2 s entre elas), entre `PERF_BEGIN` e `PERF_END` no log. Coloque na cena, rode o PIE, espere o `PERF_END` e leia os blocos "GPU Profile for Frame" do `Saved/Logs/library_project.log` (um script que pega a coluna "Inclusive" e o nome resolve; a linha é larga demais para o `GetLogEntries`). Tire o ator da cena no fim.
- **Peça ao usuário para deixar o Unreal em primeiro plano** durante a medição: em segundo plano, todas as etapas ficam 2–3× mais lentas de forma irregular.
- `ExecuteConsoleCommand` **não** aceita vários comandos separados por `|`: só o primeiro roda. Um cvar mudado no PIE (ex.: `r.Lumen.HardwareRayTracing 0`) **continua valendo no editor** depois do PIE: desfaça na rodada seguinte.
- `stat unit`/`stat gpu` não aparecem no `CaptureEditorImage`; o `profilegpu` com `ShowUI` ligado abre uma janela "GPU Visualizer" a cada chamada.
- **Desde 2026-12-17 use a volta automática `Tools/perf_tour.py` + `Tools/perf_tour_report.py`** (vários pontos, `csvprofile` com tempo por thread). Veja [PERFORMANCE.md](PERFORMANCE.md). O CSV do `csvprofile` tem a 1ª coluna `EVENTS` (vazia na maioria das linhas) e repete o cabeçalho no fim. Só o `profilegpu` esconde o gargalo da render thread.

### Fechar o editor sem "não foi fechado corretamente" (2026-11-22)
- O MCP não tem comando de sair. Pare o PIE (`StopPIE`), salve (`save_assets` só com o que é nosso; nada de `/Game/Stationer`) e feche a janela principal pelo PowerShell: `(Get-Process UnrealEditor).CloseMainWindow()` e depois `WaitForExit(90000)`. É o mesmo que clicar no X.
- Confira o fim de `Saved/Logs/library_project.log`: a saída limpa termina em `LogExit: Exiting.`. Matar o processo (`Stop-Process`/`taskkill`) é o que faz o editor acusar fechamento incorreto na próxima vez.
- Se `WaitForExit` voltar falso, ficou um diálogo aberto (provavelmente "salvar conteúdo"): tire um print da tela antes de qualquer outra coisa.
- Reabrir: `Start-Process library_project.uproject`.

## O que só dá para fazer pela interface do editor (peça ao usuário)
- Adicionar Feature Packs (First Person, Third Person): Content Drawer → **Add** → *Add Feature or Content Pack*.
- Baixar assets da Fab ou do Quixel Bridge e criar MetaHumans (MetaHuman Creator).
- **Navegação pelo MCP (2026-11-16):**
  - `trace_world` e `find_actors` com `collision_channels` mostram o que é físico, mas não o que o Recast enxerga. Uma malha pode apagar a navegação ao redor sem colidir com nada, como o balcão da Stationer. Para isolar a causa, tire o suspeito do lugar (`set_actor_transform` completo), rode o PIE em `Dynamic` e compare.
  - Para mudar uma variável que não é instance-editable durante o PIE, torne-a editável por um instante (`set_variable_instance_editable`), compile e reverta depois.
  - `remove_function_graph` usa o parâmetro `graph_name`.
  - Booleanas com prefixo b, no DSL: `Variables|Default|GetTestOnStart`, não `GetbTestOnStart`.

## Armadilhas de material e áudio (2026-11-23, porta)
- ⚠️ **Nunca mude `AttributeSetTypes` de um `SetMaterialAttributes` por `set_properties`:** a lista `Inputs` do nó não acompanha, e o editor cai (`Array index out of bounds: 1 into an array of size 1`). Os mestres do Stationer (`MM_MainMaterial`) usam **Material Attributes** (`bUseMaterialAttributes`): a saída `MP_OpacityMask` solta é ignorada. Para mexer na opacidade deles, use outro caminho (ex.: `BreakMaterialAttributes` → `MakeMaterialAttributes`).
- **Nó `Custom` (HLSL):** para criar entradas, mande a lista `Inputs` inteira com os itens já existentes copiados do `get_properties` e **um item novo por vez** (mandar só os nomes dá "insertion points are ambiguous").
- `set_vector_parameter` aceita valores negativos, apesar do schema dizer mínimo 0.
- **Importar WAV:** não há tool. Copie o `.wav` para a pasta certa dentro de `Content/` e o editor mostra "changes to source content files... import?". Clique em **Import** pelo `SlateInspectorToolset` (`Snapshot` com `maxDepth` 1 mostra o botão) e depois apague o `.wav` de `Content/` (os cortes ficam em `RawAudio/`).
  - ⚠️ **Apagar o `.wav` gera outro aviso de "import"**, que é a **remoção** do arquivo-fonte: se for aceito, o editor abre "Delete Assets" e apaga o asset importado. Recuse com **Don't Import** logo depois de apagar o `.wav`. Nunca clique Import com remoções pendentes (o aviso diz "N changes"; aconteceu com o `S_DoorBellOff` em 2026-11-25, o usuário cancelou a tempo).
  - O clique em **Import** às vezes não dispara; um `PressKey Enter` com o botão em foco resolve. Enquanto um modal (ex.: Delete Assets) está aberto, as chamadas do MCP dão timeout.
- **Atenuação sem asset:** o MCP não cria `SoundAttenuation`; use `AudioComponent` com `bOverrideAttenuation` e `AttenuationOverrides`.
- **Reconstruir o NavMesh sem console:** `SlateInspectorToolset`: `Snapshot(ref '', maxDepth 30)` acha `button "Build"`; `Click`; numa **segunda** chamada, `Snapshot` de novo acha `generic "Build Paths"`; `Click`. Confira no log `LogNavigationDataBuild ... total execution time`. O Build abre uma janela "Message Log" (Map Check) que tapa o `CaptureEditorImage`: feche com `Windows(action 'close')`.
- **Fotografar um instante rápido no PIE:** cada chamada do MCP trava o jogo, e o quadro seguinte vem com um passo de tempo enorme (a ação "pula"). O `TimeDilation` do WorldSettings não é editável pelo MCP, e o botão de pausa chega atrasado. Saída: um multiplicador de velocidade no próprio BP (ex.: `BP_ShopDoor.SpeedMul` 0,0001) que congela a ação; foto; volte o valor.
- **Instâncias de AnimBP no PIE:** o AnimInstance fica em `<ator>.CharacterMesh0.<ABP>_C_0` (ex.: `MH_ABP_Customer_C_0`); dá para ler as variáveis com `get_properties`.
- **Read-back do DSL mostra classes erradas quando o nome da função se repete** (`ComboBox|IsOpen`, `MenuAnchor|Close`, `BPLightRig|SetNight`): confira o pino `self` com `get_node_infos` antes de achar que está errado.
- Setters de variável de **outra classe** no DSL: `(Class|MHABPCustomer|SetDoorHand valor alvo)` (posicional, valor primeiro). Booleanas sem o `b`: `Variables|Default|SetDoorIn`.

- **`set_pin_value` + `save_assets` pode não gravar (2026-11-26):** a troca de valor de pino não marcou o `BP_CustomerMH` como alterado, então `save_assets` devolveu true sem escrever o arquivo (o PIE usava a versão em memória). Confira a data do `.uasset` ou force com `py unreal.EditorAssetLibrary.save_asset('<caminho>', False)` no console do editor.
- **Aprendizados da pele com o histórico (2026-11-26):**
  - **Texto em textura em jogo sem importar fonte:** atlas de letras (Pillow) + `Canvas|DrawTexture` aditivo por letra entre `Rendering|BeginDrawCanvastoRenderTarget` (`bind (cv sz ctx)`) e `EndDrawCanvastoRenderTarget :Context ctx`. `DrawTexture` **sem** `RenderTexture` desenha um retângulo branco (usado para máscara). Não há tool de criar `TextureRenderTarget2D`: duplique um do engine e mude `sizeX/Y`, `renderTargetFormat`, `addressX/Y`.
  - O `%` do DSL **não** cria nó ("Utilities|Operators|Modulo does not exist"): use `j - floor(j/n)*n`.
  - `Utilities|String|ToUpper` não converte acentos (á fica á): encadeie `Utilities|String|Replace :SearchCase "CaseSensitive"`.
  - Função nova do BP é **impura**: um `CallFunction|X` criado com `create_node` só roda se o `execute` estiver na sequência (senão a saída vem vazia, sem erro).
  - Material: a saída `""` de um `VectorParameter` é **RGB** (3 canais); para `ComponentMask` de B/A use a saída `RGBA`. `CustomRotator` é função de material, não classe: gire a UV na mão (sin/cos com `Period` 2π).
  - `add_expression` devolve o refPath do nó novo: use **sempre** ele. Montar nomes (`ComponentMask_0`) pega nós que já existiam (aconteceu: religuei um nó do material original por engano e tive de restaurar).
- **Aprendizados das costuras (2026-11-26):**
  - `PreSkinnedPosition` só existe no vertex shader: passe por um `VertexInterpolator` (entrada `VS`, saída `PS`) antes de usar no pixel shader.
  - Nó `Custom` (HLSL): `Code`, `OutputType` `CMOT_Float4` e `Inputs` crescendo **um elemento por chamada** (ler a lista, somar um, gravar); depois `connect_expressions` pelo `InputName`. Para editar o código, leia `Code`, troque o trecho e grave (confira que o trecho antigo existia).
  - `set_vector_parameter` aceita valores negativos, apesar de o esquema dizer mínimo 0.
  - Mudança em parâmetro de MI às vezes não aparece na foto seguinte: mude e fotografe **no mesmo** `execute_tool_script` (devolva a base64 de cada foto no dict e, localmente, decodifique cada string base64 longa do resultado).
  - `ScreenCoordsToWorld` não acerta malha esquelética (sem colisão): devolve o fundo.
  - Mapear o UV de um corpo: material temporário Unlit com uma grade rotulada (`col,linha`) aplicado só no `OverrideMaterials` do componente do ator de teste; devolva o material original no fim.
- **Rodar Python do editor sem digitar no console (2026-11-26):** `Debug/BP_PyRunner` executa a string `Cmd` (instance editable) com `ExecuteConsoleCommand` no BeginPlay. Ponha um ator temporário, `Cmd` = `py "<script>.py" <args>`, rode o Simulate e tire o ator. Usado para exportar malha em FBX (`unreal.AssetExportTask`).
- **Importar malha esquelética feita no Blender:** `SkeletalMeshTools.import_file(skeleton=...)`. ⚠️ **A raiz do FBX tem que ser o osso `root`**, igual ao esqueleto. Na importação do FBX do Unreal, o Blender cria um Empty acima (escala 0,01) e transforma a junta `root` no **objeto** da armature. Exporte sem o Empty (tire o pai mantendo a transformação), com o objeto chamado `root` e `armature_nodetype='ROOT'`, `add_leaf_bones=False`. Com a raiz errada, o Unreal mostra "FAILED TO MERGE BONES... regenerate the Skeleton from this mesh?" e o diálogo automático do MCP responde **Sim**: o `metahuman_base_skel` (compartilhado com clientes e protagonista) foi recriado na memória em 2026-11-26, e depois apareceram 38 "Load Errors: skeleton is missing bones". **Nunca salve o esqueleto nesse estado**: feche o editor com "Don't Save" para ele. Teste antes com `skeleton=None` numa pasta Debug (cria um esqueleto descartável) e confira `get_bone_names`: primeiro `root`, depois `pelvis`. Não reimporte por cima de um asset em uso: importe com outro nome e troque.
- **Pegar posição/rotação de ossos no mundo:** `Debug/BP_BoneProbe` (lista `Bones`, grava `Out` com `GetSocketTransform` em `RTS_World` do `Body` do primeiro `BP_MH_Monster`).

## Python do editor pelo console (2026-11-27)
- **Caminho rápido para mexer na cena em lote:** escreva um `.py` (em `Tools/` se for ficar, ou no scratchpad) e rode no console do editor com `py "<caminho>"` (o controle de tela digita na caixa "Cmd" embaixo; espere 1 s entre digitar e dar Enter, senão o Enter se perde). O script grava o resultado num `.log`/`.txt`, que você lê depois. Isso é bem mais barato que dezenas de chamadas do MCP e dá acesso à API inteira (`EditorActorSubsystem`, `EditorLevelUtils`, `SubobjectDataSubsystem`, `AssetImportTask`, `MaterialEditingLibrary`).
- **Subnível atual:** `LevelEditorSubsystem.set_current_level_by_name('L_Library_Street')` antes de `spawn_actor_*` (o `EditorLevelUtils.make_level_current` só aceita `LevelStreaming`). Volte para `'L_Library'` no fim.
- **Salvar:** `EditorLoadingAndSavingUtils.save_dirty_packages(True, True)`. Confira antes que nada do Stationer ficou sujo (ex.: `L_Lighting`).
- ⚠️ **Duplicar um mapa (`duplicate_asset`) e abri-lo (`load_map`) na mesma chamada derruba o editor** ("World Memory Leaks"). Duplique e salve numa chamada e abra em outra; ou, melhor, adicione a cópia como subnível com `add_level_to_world_with_transform`.
- ⚠️ **`open_application` do controle de tela com o Unreal abre OUTRA instância do editor.** Para trazer o editor para a frente, clique no ícone da barra de tarefas.
- **Template de componente de um BP (SCS):** `SubobjectDataSubsystem.k2_gather_subobject_data_for_blueprint(bp)` → `SubobjectDataBlueprintFunctionLibrary.get_object(get_data(h))` devolve o componente-template; mude as propriedades, `BlueprintEditorLibrary.compile_blueprint`, salve. **A instância da cena pode ter valores próprios gravados** (ex.: depois de ajustar a instância): iguale também os componentes da instância (`Tools/town_fog.py`).
- **Medir com e sem um subnível:** ocultar o subnível no editor **não** tira ele do PIE; é preciso removê-lo do mundo (`EditorLevelUtils.remove_level_from_world`) e recolocá-lo depois (com o transform).
- **Importar FBX do Blender:** `AssetImportTask` com `automated/replace_existing/save`. O Blender exporta com **Y espelhado** no Unreal (Blender +Y = UE −Y); texto modelado correndo para +Y no Blender lê certo da rua. O import cria materiais `M_*` soltos ao lado das malhas: troque pelos nossos pelo nome do slot.
- ⚠️ **Usar um MI do Stationer numa malha nossa deixou o MI do Stationer marcado como alterado** (`MI_PropsWood_02`, 2026-11-27). Nunca use `save_dirty_packages`: salve só `/Game/Library` (os `Tools/town_*.py` já fazem assim) e confira `get_dirty_content_packages()`; para descartar, `reload_packages(pkgs, ReloadPackagesInteractionMode.ASSUME_POSITIVE)`.

- ⚠️ **`EditorLoadingAndSavingUtils.reload_packages` no mapa que está aberto derruba o editor** (2026-11-28, crash no PythonScriptPlugin). Para testar peças sem salvar, ponha os atores com prefixo (`TMP_`), fotografe e apague-os pelo rótulo: a cena fica igual à do disco, mesmo que o mapa continue marcado como alterado. Não tente "limpar" o mapa recarregando.
- **Fotos de malhas de pacote:** as peças do Modular Building Set são planos de uma face só, virados para +X local, com a profundidade em −X; o tamanho de grade é 150 cm (1x1) e um andar tem 350 cm (térreo 394).

## Subníveis duplicados e medição de desempenho (2026-11-29, noite)
- `EditorAssetLibrary.duplicate_asset` num mapa que está carregado como subnível com transform **grava o transform nas posições dos atores da cópia**: ela sai deslocada. Duplique com o subnível fora do mundo ou desloque os atores de volta.
- Atores de subnível mexidos por Python não marcam o pacote como sujo. O `town_save.py` não os vê, então salve com `EditorLoadingAndSavingUtils.save_packages([unreal.load_package(p)], False)`.
- **Primeiro plano sem permissão de controle de tela:** `powershell -ExecutionPolicy Bypass -File Tools/fg.ps1 set` usa `SetForegroundWindow` com Alt simulado e devolve o processo da frente. Mesmo com o Unreal na frente, o `BP_PerfDriver` variou de 24 a 40 ms entre execuções seguidas nesta noite; desconfie de uma medida só.
- O log do `profilegpu` mudou de formato (tabela com `┃`): o `Tools/perf_parse.py` não acha mais as linhas. Use o `- Frame Time : NN ms` de cada quadro.

## Vigia de scripts e fotos sem MCP (2026-11-27, noite)
- **`Tools/ed_watch.py`:** rode uma vez por sessão do editor (`py "<projeto>/Tools/ed_watch.py"` no console). Depois, basta escrever o caminho de um `.py` em `Saved/ed_cmd.txt`: o vigia roda o script no próximo tick e grava a saída e os erros em `Saved/ed_out.txt`. Assim não precisa digitar no console nem fazer chamadas do MCP (economiza muito). Para argumentos, use um `.py` intermediário que ajuste `sys.argv` e chame `exec`. O vigia lê com `utf-8-sig`, porque vários `Tools/*.py` tinham BOM.
- **Fotos:** `Tools/town_shot.py` move a câmera do viewport e chama `HighResShot` uma vez por foto (fila no tick do Slate) e grava em `Saved/TownShots`. Antes de fotografar, feche a gaveta do Content Browser (com ela aberta, o `HighResShot` não sai).
- **Editor em segundo plano fica lento demais** (as fotos levam minutos). Desligue a economia de CPU pelo MCP: `ConfigSettingsToolset.SetSectionProperties("Editor", "General", "EditorPerformanceSettings", {"bThrottleCPUWhenNotForeground": false})`. Pelo Python a propriedade não é exposta.
- ⚠️ **Não rode scripts de cena com o Simulate ou o PIE ligado:** o `get_all_level_actors` volta vazio, os scripts não apagam o que já existe e duplicam tudo. Pare o PIE antes.
- **Sublevel com transform:** `EditorLevelUtils.remove_level_from_world` + `add_level_to_world_with_transform` (é assim que se move um subnível). Duplicar um mapa grande (igreja) leva cerca de 10 min: faça numa chamada só e espere.
- **Apagar componente de um BP (SubobjectDataSubsystem.delete_subobjects) deixa chamadas sem alvo (2026-11-30):** o `BP_OutsideFog` perdeu o `FogFar`, e o `SetNight` ficou com um `SetScalarParameterValueOnMaterials` sem `Target`. O BP não compila, e o `StartPIE` abre um aviso modal ("Blueprint Asset Compilation Error") que trava o editor e o MCP até alguém clicar Cancel. Antes de apagar um componente, procure o nome em **todos** os grafos (`list_graphs` + `read_graph_dsl`; o getter some do DSL depois de apagado, então procure **antes**) e confira `bp.get_editor_property('status')` == `BS_UP_TO_DATE` antes de rodar o PIE.
- **Blueprints de pacote que se mexem sozinhos (2026-11-30):** alguns BPs de luz dos pacotes Meridian têm `RotatingMovementComponent` ligado e giram no jogo, mas não no editor parado. Ao trazer um BP de pacote para a cena, procure componentes de movimento (`get_component_by_class(unreal.RotatingMovementComponent)`) e zere o `rotation_rate` na instância.
- **Editor degradado depois de instalar pacotes grandes ou carregar mapas de demo (2026-11-30):** o quadro foi de ~28 ms para **220 ms** (sombras virtuais e Lumen estourando, aviso "Virtual Shadow Map Page Pool overflow"), com ou sem o conteúdo novo. Fechar e reabrir o editor voltou para 23–29 ms. Antes de medir desempenho depois de instalar pacotes, reinicie o editor.
- **Interior verossímil = copiar o mapa de demonstração do pacote (2026-11-30):** montar um interior "por caixa" com peças soltas ficou falso (crítica do usuário). Os pacotes de ambiente trazem um mapa de demonstração montado pelo artista. Carregue-o como subnível temporário (`add_level_to_world_with_transform` com deslocamento), copie os atores de um recorte com `compose_transforms(rel, TMAP)` (malha + materiais da instância; decalques com `decal_size` via `set_editor_property`; BPs de luz só pelas malhas) e tire o subnível.
- **Watcher depois de reabrir o editor:** `SlateInspectorToolset.Snapshot` com `ref ''` e `maxDepth 80`; a caixa de texto logo depois de `text "Cmd"` é a `tb1`; `Click` + `Type` com `submit`.


## Aprendizados de 2026-11-30 (lojas da Main Street)
- ⚠️ **Com o Simulate/PIE ligado, o `EditorActorSubsystem.get_all_level_actors()` devolve lista vazia**: o script roda sem erro e não faz nada. Pare o PIE antes de rodar scripts que mexem na cena. Para inspecionar o mundo do Simulate, use `UnrealEditorSubsystem.get_game_world()` + `GameplayStatics.get_all_actors_of_class`.
- **Achar o que aparece num pixel da foto:** `line_trace_single` a partir da câmera da vista. Para quem olha para +X, **+Y fica à direita** (u > 0,5). Ignore o `BP_OutsideFog`, cujas paredes de bloqueio têm colisão. Decalques e malhas sem colisão não aparecem no raio: procure-os pelos bounds ao longo do raio.
- **Luz "de rua" dentro de uma loja sem acender a fachada:** spot nascendo dentro da luminária do poste, com `lighting_channels` só no canal 1, e só o interior da loja com canais 0+1 (`town_shops_dez.py`, `street_spot`/`ch1`). Paredes claras ficam fora do canal 1, senão o feixe estoura nelas.
- `set_actor_hidden_in_game` nem sempre vale no Simulate para atores recriados por script (`SH_*`): para os nossos, prefira `destroy_actor` (o script dono recria).
- Ao editar com `sed` uma linha que tem dois comandos separados por `;`, um comentário no meio transforma o segundo em comentário (aconteceu com o `flo = paint(...)` do `town_shops.py`).
- ⚠️ **Materiais do REALISTIC_MATERIALS (pai `MI_Asphalt_09a` e parentes):** com `Metalness Map?` desligado, o `Metalness Value` padrão é **1,0**, e a superfície vira metal espelhado ("asfalto de plástico"). Ponha `Metalness Value` 0 nas nossas cópias.
- **Decalque por Python (5.8, Substrate):** domínio `MD_DEFERRED_DECAL` só aceita `BLEND_ALPHA_COMPOSITE` ou `BLEND_TRANSLUCENT_COLORED_TRANSMITTANCE` (o `BLEND_TRANSLUCENT` falha ao compilar). Com ColoredTransmittance, a opacidade é ignorada e sai um retângulo chapado. Use AlphaComposite, com a cor multiplicada pela opacidade.
- Textura em `TC_GRAYSCALE` com `srgb` falso pede sampler **`SAMPLERTYPE_LINEAR_GRAYSCALE`**; com `SAMPLERTYPE_GRAYSCALE`, o material não compila. Erros de compilação só aparecem no log: procure "Failed to compile Material" em `Saved/Logs/library_project.log`, com o motivo na linha seguinte.
- O nó `MaterialExpressionIf` criado por Python às vezes fica com `AGreaterThanB` desligado (erro "Missing If AGreaterThanB input"). Para um degrau, use `low + (1 - low) * ceil(x - limiar)`.
- Para refazer o grafo de um material que já está em uso, use `MaterialEditingLibrary.delete_all_material_expressions(m)` e reconstrua no mesmo asset. Apagar o asset abre diálogo no editor.

## Aprendizados de 2026-11-30 (fim da demo, `BP_DemoEnding`)
- **Escrever Blueprint sem MCP, por arquivo:** `Tools/dsl_run.py` (rodar pelo vigia) lê um JSON `[nome, entradas, saídas, dsl, modo]` e chama `editor_toolset.toolsets.blueprint.BlueprintTools` direto no Python do editor (`importlib.import_module(...)`). Muito mais barato que mandar o DSL inteiro pelo MCP.
  - ⚠️ **No Python, `write_graph_dsl` falha calado:** devolve `None` e não grava nada. O erro só sai no log como `LogScript: Warning`. O `dsl_run.py` relê o grafo e marca `EMPTY`. Procure o motivo com `grep "LogScript: Warning" Saved/Logs/library_project.log`.
- `Utilities|FlowControl|Sequence` no DSL tem **só `then_0` e `then_1`**: para mais, aninhe sequências.
- `(select cond a b)` = `cond ? a : b`.
- Cor de TextBlock: `(Class|Text|SetColorandOpacity <SlateColor> <TextBlock>)` (valor primeiro). `Appearance|SetColorandOpacity` pega outro widget e não liga.
- Função do **próprio** BP chamada em outra instância: `(CallFunction|GetRequested outro)`. `Class|BPCustomer|GetRequested` não existe dentro do `BP_Customer`.
- Arrays de tipos diferentes (`Actor[]` → `BP_Book[]`) não ligam no `Add`: `(bind b (Utilities|Casting|CastToBP_Book x))` antes.
- `Transformation|DetachFromActor` sem argumentos usa **KeepRelative**: o ator vai para a posição relativa antiga no mundo (perto de 0,0,0). Use `"KeepWorld" "KeepWorld" "KeepWorld"`.
- Para chamar nós de outro BP (`Class|BPX|...`), o BP precisa de uma variável daquele tipo (criei `EndingRef` no `BP_LibrarySystem`, `BP_Customer` e `WBP_Row` só por isso).
- **Testar no PIE pelo Python:** `UnrealEditorSubsystem.get_game_world()` + `GameplayStatics.get_all_actors_of_class`; `actor.call_method('Func', (args,))` chama funções de BP (as saídas voltam em tupla, com os parâmetros por referência no começo); widgets por `unreal.ObjectIterator(classe)` filtrando `get_world()`. Variáveis não editáveis na instância (ex.: `HeldBooks` do jogador) não aceitam `set_editor_property`. `slomo` pelo `execute_console_command(W, 'slomo 0.03')` deixa ver sequências rápidas.
- `unreal.Rotator(a, b, c)` no Python é (roll, pitch, yaw): use nomes.

## Aprendizados de 2026-12-01
- **Ache o nome de um nó antes de escrever:** `BlueprintTools.find_node_types(graph, 'trecho')` lista os nomes válidos (ex.:
  `Class|PrimitiveComponent|GetOwnerNoSee`; o read-back mostra `(|GetbOwnerNoSee ...)`, que não serve para escrever).
- **Não existem para escrita:** `Math|Vector|VSize` (use `Math|Vector|Distance(Vector)`), `Math|Boolean|NotEqual(Boolean)`
  (use `(not (== a b))`), `Rendering|GetOwnerNoSee`.
- **`Collision|BreakHitResult` ao escrever:** a 1ª saída é `bBlockingHit`, a 4ª é `Distance`: `(bind (_hit _ini _t _dist) (Collision|BreakHitResult h))`.
  (No read-back aparece como se a 1ª fosse a posição.)
- **`Pawn|GetControlRotation` / `Pawn|SetControlRotation`** são do Controller: o DSL não liga o `self` do getter puro (erro
  "self is not a Controller"). Ligue depois com `get_node_infos` + `connect_pins(saida.pin_id, entrada.pin_id)` e recompile.
- **Função reescrita que falha fica vazia** (`EMPTY` no `dsl_run`): corrija na hora, o jogo roda com ela vazia.
- **Print do PIE:** `execute_console_command(world, 'Shot')` grava em `Saved/Screenshots/WindowsEditor/ScreenShotNNNNN.png`
  (o `HighResShot` saiu preto).
- **Pegar um livro de verdade no PIE:** posicione o jogador, mire com `SetControlRotation` (a câmera só vira no quadro
  seguinte: chame duas vezes), confira `TraceBook` e chame `OnInteractPressed`. O `HeldBooks` não aceita escrita pelo Python.
- **Achar o objeto de um defeito visual na cidade:** cabos podem ser `SplineMeshComponent` dentro de BPs dos pacotes
  (`BP_SplineTool_Deformation`), não `CableActor` nem `StaticMeshActor`: procure atores não-StaticMesh pela caixa.

## Aprendizados de 2026-12-02 (caçadora)
- ⚠️ `unreal.AutomationLibrary.take_high_res_screenshot` chamado pelo vigia trava o editor para sempre (thread do jogo parada).
  Para fotos, use `Tools/town_shot.py` (`run([...], w, h, delay)`), que enfileira `HighResShot` no tick do Slate.
- Material de MetaHuman trocado na instância ou no asset do rosto volta ao original em jogo: troque o **pai** do MI da montagem.
- Detalhes da API de corpo/roupa do MetaHuman por Python no [HUNTER.md](HUNTER.md).
- **`SetLeaderPoseComponent` feito pelo Python do editor não é salvo no mapa:** no Play a peça volta à pose de montagem. Use um ator que faça a ligação no BeginPlay (`/Game/Library/Characters/HunterProps/BP_LeaderFollower`: pai `SkeletalMeshActor`, `GetAttachParent` → cast `SkinnedMeshComponent` → `SetLeaderPoseComponent`). No DSL, o componente do `SkeletalMeshActor` é `(Variables|SkeletalMeshActor|GetSkeletalMeshComponent)` **sem** `:self`; um BP novo já vem com 3 eventos no EventGraph (apague antes de escrever).
- **Foto do Play real:** com o PIE rodando, o vigia ainda executa scripts. `get_editor_subsystem(UnrealEditorSubsystem).get_game_world()` dá o mundo do jogo; mova o pawn e use `PlayerController.set_control_rotation`, depois `EditorAppToolset.CaptureEditorImage` (base64 grande: decodifique de arquivo).

### Peça presa ao pescoço de um MetaHuman (2026-12-13)
- O pescoço do jogo não coincide com a malha do rosto exportada (a idle inclina, os ossos `FACIAL_*Neck*` e corretivos deformam além de `neck_01/02`). Uma peça que precisa encostar no pescoço deve usar o **esqueleto do rosto** (`Face_Archetype_Skeleton`), copiar os pesos da pele mais próxima e seguir o componente `Face` com `SetLeaderPoseComponent`. Confira por sobreposição de fotos no Simulate (só o rosto × só a peça, mesma câmera).
- Recarregar o mapa sem salvar desfaz o que um script de cena acabou de montar: salve logo depois.

### Aprendizados do bilhete + carteirinha (UMG, 2026-12-17)
- **`\n` no DSL não vira quebra de linha:** `"a\nb"` grava os dois caracteres `\` e `n`. Para delimitar ou juntar por linha (`ParseIntoArray`, `JoinStringArray`), ponha uma quebra de linha **de verdade** dentro das aspas. Confira no read-back: o certo aparece como `\n` no JSON; o errado, como `\\n`.
- **`(CallFunction|MinhaFuncao x)` posicional pode ligar `x` ao `self`** ("Could not connect pin ReturnValue to self"). Passe por nome: `(CallFunction|SinceText :Doc dc)`.
- **Parâmetro de saída com o mesmo nome de uma variável do BP** dá conflito. Use outro nome (`Result`).
- **Módulo:** `(% a b)` está na documentação do DSL, mas o nó `Utilities|Operators|Modulo` não existe. Use `(- x (* n (/ x n)))` com inteiros.
- **`Class|Border|SetBrushColor` é um *setter* de propriedade.** Para mudar a cor de um Border em tempo de execução, use a função `Appearance|SetBrushColor`.
- **Fontes:** importe o `.ttf` com `AssetImportTask` (cria um `FontFace`) e crie o `Font` com `FontFactory` + `font_cache_type` RUNTIME (`Tools/ui_fonts_import.py`). `unreal.FontData` não existe no Python; preencha o `CompositeFont` pelo MCP: `ObjectTools.set_properties` com `{"CompositeFont":{"DefaultTypeface":{"Fonts":[{"Name":"Regular","Font":{"FontFaceAsset":"/Game/.../FF_X.FF_X"}}]}}}`. No `TextBlock`, use `Font: {FontObject, TypefaceFontName, Size, LetterSpacing}`.
- **Widget girado fica serrilhado:** o Slate não suaviza a borda de um Border comum (`DrawAs` Box/Image) quando ele está girado. Use `Background.DrawAs = RoundedBox` com raio pequeno (2–8), `OutlineSettings.Width` 0 e tinta branca: o RoundedBox é desenhado por distância e sai suavizado mesmo girado. Cada canto tem seu raio (`CornerRadii` X/Y/Z/W = sup. esq., sup. dir., inf. dir., inf. esq.).
- **Papel torto com sombra em UMG:** `SizeBox` (largura fixa) com `RenderTransform.Angle` → `Overlay` → Border de sombra (preto, alfa 0,35, padding do slot `7, 9, −7, −9`) + o Border do papel. Carimbo redondo: Border com `Background.DrawAs = RoundedBox`, tinta alfa 0 e `OutlineSettings` (raio, cor, largura).
- **Iniciar o `ed_watch` sem digitar no console:** ponha um `BP_PyRunner` com `Cmd = py "<projeto>/Tools/ed_watch.py"`, rode o Simulate por 2 s, pare e tire o ator. O vigia continua rodando no editor depois disso.
- **Ler JSON grande dentro do `execute_tool_script`:** grave em `Saved/` e leia com `AssetTools.read_file` (o sandbox não abre arquivos).

## Aprendizados do som (2026-12-17, passos)
- **Criar Blueprint de componente pelo Python:** `BlueprintTools.create(pasta, nome, unreal.ActorComponent.static_class())`. Passar a classe Python (`unreal.ActorComponent`) dá "Cannot nativize". O mesmo vale para `add_object_variable(bp, n, unreal.SoundBase.static_class())`.
- **Pôr um componente num BP pelo Python:** `SubobjectDataSubsystem.k2_gather_subobject_data_for_blueprint(bp)`, depois `add_new_subobject(AddNewSubobjectParams(parent_handle=hs[0], new_class=cls, blueprint_context=bp))` e `rename_subobject(h, unreal.Text('Nome'))`. O template sai por `SubobjectDataBlueprintFunctionLibrary.get_object(get_data(h))`. Veja `Tools/sound_steps_attach.py`.
- **Tick de componente no DSL:** `(event EventTick (DeltaSeconds) ...)`. `ReceiveTick` não existe como nome de evento.
- **`switch int` no DSL só tem os casos `:0`, `:1`, `:2` e `:Default`.** Um `:3` falha ("Unknown exec output"). Use o `:Default` para o quarto caso.
- **`CallFunction|X` do próprio BP:** o 1º argumento posicional vira `self`. Passe as entradas por nome (`:P pt`).
- Variável `b2D` vira `Variables|Default|GetB2D`.
- **Chamar uma função impura do próprio BP como valor** (`(* v (CallFunction|CrouchMul))`) deixa um nó sem execução: chame antes com `(bind m (CallFunction|CrouchMul))` e use `m`.
- **Nós puros, de novo:** a distância `loc − LastLoc` calculada antes de `SetLastLoc` é recalculada **depois** dele (e dá zero). Guarde num `Set` (`Dist`) antes de atualizar a posição.
- **Testar no Play sem tecla:** `unreal.register_slate_post_tick_callback` move o pawn quadro a quadro (`set_actor_location`, sem `sweep` para não parar no balcão) e lê as variáveis do componente (`get_editor_property('Accum')`).

## Aprendizados do som (2026-12-17, ambiente)
- **Mesmo type_id para classes diferentes:** `Audio|Components|Audio|SetVolumeMultiplier` (e `AdjustVolume`, `SetLowPassFilterFrequency`) resolve para o **`SynthComponent`**, e o DSL falha com "Could not connect pin Room to self". `Class|AudioComponent|SetVolumeMultiplier` é só o *setter* da propriedade (não muda o som que já toca). Saída: `BlueprintTools.create_node(graph, type_id, unreal.IntPoint(x, y), unreal.AudioComponent.static_class())` (o 4º argumento é `declaring_class`) numa função auxiliar pequena, ligada com `connect_pins(pin_id, pin_id)` (os `pin_id` saem de `get_node_infos([node])[0].output_pins/input_pins`). Depois o DSL chama a função (`CallFunction|AudioVol :C comp :V v`). Veja `Tools/sound/ambience_setters.py`.
- **Função com o nome de uma variável** (`Reverb`, `SetLPF` com a variável `LPF`) vira `Reverb_0` ou um setter de propriedade. Dê nomes que não colidam.
- **`remove_function_graph` + `add_function_graph` com o mesmo nome** cria `Nome_0`: o nome antigo fica preso até o GC. Para refazer, use o modo `replace` do `dsl_run` (apaga só os nós) ou um nome novo.
- **O vigia (`ed_watch`) morre quando o editor reabre.** Para religar sem digitar: `SceneTools.add_to_scene_from_class` (`actor_type: {refPath}`, `name`, `xform`) com o `BP_PyRunner`, `ObjectTools.set_properties(instance, values=json)` no `Cmd`, `StartPIE` com `bSimulate` true e 2 s de espera, `StopPIE`, e apague o ator (pelo próprio vigia).
- `read_graph_dsl` de um BP grande (`BP_LightRig`) leva ~30 s; o vigia só grava a saída no fim, então espere antes de concluir que ele travou.
- **Baixar do Freesound:** precisa de login. Com o usuário logado no Chrome dele (Claude in Chrome), clicar em "Download sound" grava em `~/Downloads` com o nome `<id>__<autor>__<titulo>.<ext>`. O Python 3.14 não tem mais `aifc`: use `Tools/sound/audio_io.py` (lê WAV/AIFF de 16/24 bits com numpy).
