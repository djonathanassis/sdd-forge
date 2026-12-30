# Descoberta e entendimento do produto (A01)

## Quando executar

- Produto novo: identifique primeiro o produto, seus usuários e capacidades, mesmo que o MVP tenha uma única funcionalidade. Faça a descoberta global antes de arquitetura, roadmap ou primeira spec. Se houver brief equivalente já aprovado, confira vigência, suficiência e escopo e não crie outro brief. Um rascunho ou descrição no chat não substitui essa confirmação: consolide somente o que faltar. No G0, não confunda abrangência com risco.
- Brownfield: preserve a análise estrutural e as fontes existentes. Para comportamento novo/incerto, faça descoberta local no PRD/spec, ou no registro existente para demanda leve. Se a intervenção representar um produto novo de fato, avalie a descoberta global. Para correção localizada com objetivo e contrato claros, dispense a entrevista e justifique em G0; não recrie documentação global.
- A descoberta é parte da metodologia; não crie novo gate. Resolva questões bloqueantes do produto e obtenha aprovação explícita da fonte global antes do handoff. Registre o método escolhido, versão/origem observada, limitações e decisão no próprio brief (ou registro local); não crie relatório paralelo nem invente aprovação.

## Seleção da ferramenta

Respeite integrações selecionadas no setup, permissões, origem carregada, contratos reais e a interface. Uma entrevista é suficiente: reaproveite respostas, decisões e artefatos existentes; não repita a entrevista ao trocar a ferramenta. Em falha ou interrupção, preserve as evidências parciais, identifique pendências e continue apenas com a alternativa compatível autorizada. Nunca confunda disponibilidade com execução; não simule invocação. Não instale, habilite plugins ou altere configurações automaticamente.

### 1. EGM

Prefira egm-brainstorm quando selecionado, disponível e compatível. No Claude Code EGM 0.2.0 confirme parâmetros na versão instalada; se exigir invocação manual, apresente ao usuário:

`/egm:egm-brainstorm <problema>. EGM artifact directory: docs. Registre em docs/concepts_brief.md no idioma confirmado; classifique decisões abertas como produto (PRD) ou técnica (spec).`

Use o caminho real do brief, não selecione Publish as RFC quando o brief for canônico e confira o artefato gravado. Se a descoberta for local, use o PRD/spec como fonte, sem novo brief. Se não houver suporte aos subagentes independentes exigidos, não declare execução do EGM: informe a limitação e encaminhe ao fallback. Se o EGM exigir comando manual, permita ao usuário acioná-lo ou escolher o fallback; não burle a restrição.

### 2. Product Brief da Full Cycle

Com EGM indisponível, incompatível, não selecionado ou interrompido, use a skill externa `product-brief` **se selecionada, invocável e de origem compatível confirmada**. Referência fixada para A01:

- Repositório: [devfullcycle/imersao-ia1](https://github.com/devfullcycle/imersao-ia1/tree/1475bd57f52884400bacea90a7ac8b3d5b75171a/.claude/skills/product-brief).
- Commit: `1475bd57f52884400bacea90a7ac8b3d5b75171a`.
- Git blob de SKILL.md: `dee3f8574047b02d2410d94d9432afb1a2069c2d`.
- Git blob de assets/product-brief.md: `66b7cdd585778b534c6c97cfb6f95df543057090`.
- Origem: Full Cycle e Luiz Carlos, licença MIT; preserve a licença e os créditos se distribuir ou instalar uma cópia.

Esta é uma integração opcional, instalada pelo operador conforme README, sem modificar o instalador/doctor nesta etapa. Confirme a cópia efetivamente invocada e seus dois arquivos frente ao pin (por exemplo, git hash-object nos arquivos reais). Havendo colisão, divergência ou origem não comprovada, não use como se fosse a versão fixada; encaminhe ao procedimento nativo. Ler o arquivo não equivale a invocar a skill.

Forneça à invocação nativa todas as respostas e decisões já confirmadas, o idioma e o caminho canônico escolhido (`docs/concepts_brief.md` por padrão). Não gere product-brief.md paralelo. Se a skill não conseguir usar/retomar a fonte existente sem sobrescrever conteúdo aprovado ou criar duplicata, use o procedimento nativo. O molde da Full Cycle pergunta por seção; respeite suas rodadas e aproveite as respostas existentes. O "Roadmap" do brief descreve fases e objetivos do produto, não substitui o roadmap de desenvolvimento gerenciado por sdd-roadmap. Não permita que a entrevista decida arquitetura não aprovada nem sobrescreva um brief existente. Para uma descoberta local, use a ferramenta somente se o contrato permitir preservar a fonte local; caso contrário use o procedimento nativo.

### 3. Procedimento nativo

Sem uma integração externa selecionada e compatível (inclusive em core-only), use o próprio sdd-workflow com `templates/concepts_brief.md`, sem instalar automaticamente dependências. Em descoberta local, use somente as seções pertinentes na fonte existente. Em produto novo, reúna contexto e perguntas materiais, reaproveite respostas e registre visão, público, objetivos, capacidades/MVP, exclusões, restrições, hipóteses, riscos e questões em aberto. Diferencie restrições impostas de propostas. Não invente métricas, prazos, preços, concorrentes ou tecnologias; marque lacunas reais como A definir e identifique o impacto. Omita itens verdadeiramente inaplicáveis e remova instruções/placeholders do molde ao gravar. Apresente rascunho e obtenha decisão explícita do usuário.

## Matt Pocock — aprofundamento complementar

Use Matt apenas quando houver questão de domínio/design material não resolvida e a integração estiver selecionada e compatível. A versão fixada pela Forge usa os wrappers grill-me e grill-with-docs, ambos manual-only (disable-model-invocation: true). O primeiro delega a grilling; o segundo a grilling e domain-modeling.

- Ideia ambígua, sem necessidade de editar documentos de domínio: preferir a primitiva grilling quando invocável; se o usuário escolher /grill-me, respeite o acionamento manual.
- Vocabulário, invariantes ou decisões do domínio que precisam de fonte durável: prefira grilling e domain-modeling quando invocáveis e configuradas; /grill-with-docs é alternativa manual. Confirme fontes donas e autorização para escrita de GLOSSARY.md, CONTEXT.md e ADRs quando realmente aplicável; sem essa autorização, use apenas entrevista sem escrita; encaminhe desenho arquitetural ao dono em vez de aprová-lo na descoberta.
- Aproveite as mesmas respostas da entrevista principal: não invoque ambos por rotina. Respeite setup, permissões, origem Matt e contrato instalado; não altere o upstream nem repita instalação. Se Matt não estiver disponível, esclareça dúvidas com as perguntas nativas, sem declarar execução externa.

## Saída e handoff

A fonte global é docs/concepts_brief.md ou equivalente existente autorizado. Não duplique arquivo, decisões ou glossário. Registre estado Rascunho enquanto questões bloqueantes persistirem; confirme o conteúdo/revisão atual com o usuário, sem aprovar por silêncio. Não force números ou detalhes técnicos para preencher seções. A aprovação do brief não aprova G1 nem G2 e não autoriza implementação, Git ou instalação. Após aprovação, retome o workflow para os módulos seguintes aplicáveis. Material novo ou divergente exige reavaliar somente as decisões afetadas.
