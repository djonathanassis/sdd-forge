---
name: sdd-roadmap
description: Cria, revisa e atualiza um roadmap de produto a partir do Concepts Brief, por meio de uma entrevista por seção. Organiza fases, prioridades, dependências, objetivos e critérios de avanço. Use quando o usuário pedir um roadmap de produto, fases de entrega ou uma ordem de evolução do produto.
---

<!-- Modular SDD release: 0.7.21 -->

# Roadmap de produto por entrevista

Módulo Modular SDD v0.7.21. A criação, revisão com escrita ou atualização segue a entrada obrigatória por sdd-workflow; um pedido direto deve passar pelo mesmo fluxo, exceto consulta somente leitura. Roadmap (ou equivalente aprovado) é obrigatório para produto novo, inclusive MVP único, e para evolução relevante em Brownfield que necessite planejamento de entregas. Justifique a dispensa em G0 para mudança localizada sem necessidade desse planejamento; não duplique backlog suficiente. Respeite os perfis Light, Standard e Strict; esta etapa não cria novo gate. Não implemente código nem avance automaticamente para a próxima etapa.

Esta skill transforma o Concepts Brief em um roadmap de entregas. O molde está em `templates/roadmap.md`. Cada seção contém comentários HTML com a orientação do que escrever.

O Concepts Brief diz **o que construir e para quem**. O Roadmap diz **em qual ordem entregar e por quê**. Arquitetura, telas, contratos técnicos, PRDs, specs e tarefas de implementação ficam em outros documentos.

## Antes de começar

1. Leia `templates/roadmap.md` inteiro.
2. Localize e leia o Concepts Brief, preferindo `docs/concepts_brief.md`, e verifique se as fontes são suficientes, vigentes e aprovadas. Em produto novo, exija brief suficiente e aprovado e HLD e LLD aprovados, ou seus equivalentes suficientes e aprovados, conforme o contrato de arquitetura do sdd-workflow. Se faltarem ou houver pendência bloqueante, retorne ao módulo de descoberta ou arquitetura pelo workflow: não inicie a criação do roadmap nem avance à primeira spec. Não invente escopo.
3. Leia `AGENTS.md`, instruções locais, `CONTEXT.md`, `GLOSSARY.md` e os demais documentos de domínio, quando existirem e forem relevantes. Consulte HLD, LLD e código para verificar restrições ou dependências pertinentes. Em Brownfield, reutilize a fonte equivalente vigente, preservando IDs, caminhos e backlog; diferencie funcionalidades observadas das propostas. Se a evolução for relevante e faltar planejamento, confirme o escopo em fonte existente ou registro local e as decisões de arquitetura afetadas antes de propor o roadmap. Não recrie um brief global nem HLD/LLD por rotina. Se faltarem decisões que afetam a ordem das entregas, mantenha o trecho afetado pendente. Consulta/revisão somente leitura de rascunho é permitida, sem aprovação ou handoff fictício.
4. Aproveite as respostas já disponíveis: visão, público, objetivos, métricas, MVP, fora de escopo, riscos, dependências e restrições. Não repita perguntas respondidas.
5. Sugira gravar em `docs/roadmap.md`. Confirme o caminho e o autor se ainda não forem conhecidos. Se já houver um roadmap ou backlog equivalente, reutilize-o como fonte de verdade; não sobrescreva nem crie um concorrente. Confirme se o usuário quer revisar ou atualizar quando o modo não estiver claro. Crie a pasta se necessário.

## Modos de trabalho

- **Criar:** percorra as seções do molde em ordem, por entrevista.
- **Revisar:** a pedido do usuário, leia o roadmap inteiro, compare com o brief e aponte lacunas, inconsistências, dependências e mudanças propostas. Confirme antes de gravar mudanças.
- **Atualizar:** quando o usuário pedir uma mudança pontual, leia o roadmap e as fontes afetadas, verifique impacto nas outras fases, confirme alterações de escopo ou prioridade não solicitadas e preserve o restante. Mudanças de escopo do MVP devem ser decididas no Concepts Brief, não implicitamente no roadmap.

## A entrevista

Percorra as seções do molde em ordem, **uma rodada por seção**. Em cada rodada:

- Nomeie a seção e explique sua finalidade em uma frase.
- Faça de 1 a 4 perguntas numeradas sobre lacunas reais. Quando houver base no brief, proponha uma resposta para o usuário confirmar. Identifique sugestões como tais.
- Espere a resposta antes de avançar. Se o usuário já tiver dado todas as respostas da seção, apresente a síntese para confirmação sem repetir perguntas.
- Se uma resposta alterar algo combinado antes, corrija a seção afetada e avise em uma linha.

### Contexto e restrições

Confirme o objetivo do roadmap e quais métricas do Concepts Brief orientam a entrega. Pergunte prazo de lançamento, equipe disponível e orçamento somente quando ainda não estiverem definidos.

Um prazo relativo, como "4 meses", precisa de ponto de partida. Se ele não for conhecido, registre a pendência. Se o prazo do produto estiver a definir, escreva o roadmap sem datas e explique isso. Não transforme estimativas em compromissos.

### Fases e priorização

Organize as fases da mais próxima à mais distante. O MVP deve ser a primeira entrega de produto utilizável, salvo quando o brief estabelecer outra estratégia (por exemplo, um piloto anterior ao MVP).

Para cada fase:

- Atribua um identificador estável de fase (F01, F02, ...), nome e objetivo. Não confunda fases com funcionalidades (F001, F002, ...); em projetos existentes preserve a convenção de IDs, sem renumerar entregas.
- Liste as capacidades do produto que entram, usando o vocabulário do brief e descrevendo valor para o usuário. Registre as funcionalidades na tabela de entregas da fase, com ID estável, valor, prioridade, dependências entre funcionalidades, status e link para a documentação existente. Não crie pastas de features vazias.
- Justifique a ordem pelo valor entregue, pelas dependências, pela redução de risco e pela validação das hipóteses do produto.
- Declare o que fica fora, quando relevante, e diferencie entregas acordadas de candidatas à evolução.
- Identifique dependências entre funcionalidades e fases pelos IDs da fonte dona; diferencie dependências de decisões ou serviços externos, com condição de resolução explícita. Antes de aprovar, confira o grafo: dependência inexistente, autodependência, ciclo ou dependência de uma fase posterior sem sequência viável exigem resolução; impeça a aprovação enquanto persistirem. Não invente links ou dependências. Use A definir para dúvida real e registre qual entrega fica bloqueada.
- Confirme a fase e suas prioridades com o usuário antes de tratar propostas como decisões.

Distribua todos os itens do escopo do MVP na fase ou nas fases que compõem sua entrega. Não promova itens fora do MVP sem uma mudança explícita no brief. Não invente funcionalidades ausentes: proponha-as separadamente para validação.

### Acompanhamento das funcionalidades

O roadmap (ou backlog equivalente) é a fonte de verdade do status global da funcionalidade; para mudança isolada com dispensa justificada, use o registro local da tarefa/ticket, sem criar status global concorrente. Use os estados do `sdd-workflow`: `Planejada`, `PRD pronto` (quando aplicável), `Spec pronta`, `Em andamento`, `Concluída`. Preserve convenções equivalentes do projeto. Cada funcionalidade tem uma única linha proprietária; outras fases podem referenciá-la pelo ID, sem duplicar status. Não invente prioridades nem dependências; indique `A definir` se necessário. Use `docs/features/<id>-<slug>/` como link apenas quando existir, ou links aos artefatos reais; enquanto não existirem, indique `—`.

No modo atualizar, sincronize status com evidências verificáveis ou aprovação já registrada, sem reabrir a entrevista para mudanças mecânicas. Mudanças de escopo, prioridades ou decisões materiais não aprovadas exigem confirmação. O estado do documento (rascunho/aprovado) não é o estado de uma funcionalidade. PRD pronto requer requisitos de produto confirmados; Spec pronta exige G1 vigente, não libera revisão, plano ou implementação; Em andamento exige trabalho autorizado iniciado. Só marque `Concluída` após validação integrada, todos os critérios da funcionalidade atendidos, tarefas necessárias concluídas e política de entrega satisfeita; tarefas concluídas, por si só, não bastam. O status da tarefa pertence à sua fonte (no Strict, `task.md`). Antes do close, confira com sdd-implement os registros canônicos elegíveis ao snapshot de entrega; mantenha a tabela de seis colunas e um único ID proprietário em docs/roadmap.md ou docs/backlog.md quando esses forem os registros usados. Somente o delta permitido pode ser registrado via record-delivery. Para outra fonte existente, preserve-a e obtenha procedimento de entrega compatível autorizado antes do close; não declare entrega registrada sem confirmação real.

### Seleção da próxima funcionalidade

Após aprovação do roadmap vigente, confira a situação atual das entregas e as condições de avanço. Apresente a funcionalidade elegível segundo a ordem e prioridade aprovadas, com dependências satisfeitas (predecessoras concluídas ou condição de dependência explicitamente confirmada com evidência), sem bloqueio material. Retome a funcionalidade já em andamento quando for elegível. Não selecione entrega concluída; dependência A definir que afete a entrega mantém a seleção pendente. Se a funcionalidade pedida estiver bloqueada, explique a causa e não escolha automaticamente outra nem mude prioridades; peça decisão quando necessária. O roadmap encaminha somente a funcionalidade elegível ao workflow para PRD/spec e gates pertinentes; não gere specs, tarefas ou planos futuros. A seleção não autoriza implementação, paralelismo, Git nem dispensa aprovações.

As integrações selecionadas podem ajudar a esclarecer domínio ou prioridades (Matt/grilling e EGM compatível), dependências observadas em Brownfield (Untangle somente diagnóstico), fontes técnicas (Context7, documentação oficial ou código instalado) e simplificação (Ponytail). Use apenas quando necessário, com origem e execução real confirmadas; core-only usa esta entrevista nativa. Não instale nem habilite integrações por rotina, nem repita entrevistas.

### Critérios de avanço (gates)

Para cada fase, descreva como saber que o seu objetivo foi atingido. Quando a próxima fase depender de uma condição, registre o gate de avanço e a fase afetada. Use as métricas e metas já definidas no Concepts Brief sempre que se aplicarem. Se não houver gate obrigatório, diga isso. Não invente metas numéricas nem force um gate de negócio em toda fase. Gates de avanço do produto não substituem os Quality Gates G1–G4 do Modular SDD e não autorizam implementação.

### Riscos e dependências

Reutilize os riscos e dependências do brief que impactam a ordem de entrega. Registre impacto no roadmap e condição para resolver o bloqueio. Não prescreva mecanismos técnicos: encaminhe essas decisões ao HLD ou LLD.

### Questões em aberto

Reúna toda decisão que ficou pendente. Faça uma rodada curta de confirmação. Distinga pendências que bloqueiam a primeira entrega das que podem ser resolvidas posteriormente.

## O que o usuário não sabe

Quando o usuário disser "a definir", "não sei" ou não houver informação suficiente, registre `A definir` e adicione uma pendência em "Questões em aberto". Não invente datas, orçamento, capacidade da equipe, metas, dependências ou prioridades. Se uma informação indefinida impedir o planejamento, identifique o bloqueio sem simular certeza.

## Validar e gravar

1. Verifique se todas as entregas do MVP estão contempladas, se as fases têm objetivos claros e se a ordem respeita as dependências. Compare as metas e restrições com o Concepts Brief. Verifique se não há detalhes de implementação ou funcionalidades adicionadas sem validação. Verifique IDs únicos, dependências de funcionalidades e fases sem ciclos, status sustentados por evidências e links reais. Preserve as aprovações e a rastreabilidade dos documentos existentes.
2. Monte o documento a partir do molde. Preencha cabeçalho, autor, data e fonte. Remova comentários HTML, placeholders, linhas vazias e seções opcionais que não se aplicam. Escreva em português do Brasil, com prosa direta.
3. Um roadmap novo sempre recebe `Status: rascunho`. Em revisão ou atualização, preserve o status salvo decisão explícita do usuário; se mudança material invalidar a aprovação anterior, registre a pendência e obtenha aprovação explícita da revisão atual. Não declare o roadmap aprovado sem fontes vigentes, grafo coerente, ausência de pendências bloqueantes do planejamento e decisão do usuário.
4. Grave no caminho combinado. Mostre um resumo com caminho, fases, principais decisões, dependências e questões em aberto.
5. Pergunte se o usuário deseja ajustar algo ou aprovar a revisão identificada. Se pedir ajustes, proponha o delta e resuma as mudanças autorizadas. Somente após aprovação explícita da revisão atual registre o roadmap aprovado e devolva ao sdd-workflow a seleção elegível; não conclua a funcionalidade nem libere código.

Um diagrama Mermaid é opcional. Se utilizado, represente apenas fases e dependências confirmadas; ele não substitui o conteúdo textual.
