# Adaptador nativo de configuração Matt Pocock

Procedimento próprio do SDD Forge, executado pelo `sdd-setup` na sessão. Não é uma nova skill, nem invocação ou cópia do setup upstream. A revisão Matt fixada em DEPENDENCIES (1fffdf0c54d934d4cde43044cdf7477ec5284dfd) expõe o contrato de tracker, domínio e triagem consumido pelas skills de engenharia. Confirme o contrato da versão efetivamente instalada; não presuma compatibilidade de outras revisões. Em origem/revisão incerta, use o diagnóstico focalizado descrito em seção Origem Matt focalizada do sdd-doctor; registre o resultado e limites no registro existente, sem criar documento obrigatório.

## Preparar e aplicar

1. Inspecione somente leitura: arquivo canônico, blocos `## Agent skills`, `docs/agents/`, tracker, glossários/ADRs e disponibilidade real das consumidoras. Se configuração válida já existir, reutilize. Se Matt estiver ausente ou dispensado, não crie configuração. Não exija a presença do setup upstream quando o contrato das consumidoras estiver confirmado.
2. Use as decisões já tomadas no setup. Padrão Greenfield: tracker personalizado no caminho SDD, single-context sem criar glossário, ADR ou diretórios de produto, triagem apenas se `triage` estiver disponível. Brownfield: preserve tracker, layout e arquivos válidos; pergunte apenas sobre conflitos ou escolhas materiais. Se o tracker for remoto, preserve o existente; não configure remotes nem crie labels automaticamente. Se o contrato da revisão não for conhecido, mantenha pendente e ofereça a rota oficial/manual.
3. Prepare os conteúdos abaixo, adaptando caminhos reais e preservando seções e regras do projeto. Mostre o diff completo dos arquivos que pretende criar/alterar; agrupe com a aprovação SDD. Não grave sem aprovação explícita do escopo e diff. Não copie templates upstream nem crie configuração duplicada.
4. Reconfira o estado antes da escrita. Se houver mudança concorrente, symlink que possa sair do projeto, arquivo não regular, bloco duplicado ou conflito não resolvido, não sobrescreva; revise o diff e solicite decisão. Grave somente os arquivos/blocos aprovados. Preserve instruções alheias e configurações existentes. Não altere skills, plugins, hooks, Git ou arquivos fora da raiz. Se uma escrita falhar, relate o que foi realmente gravado e retome pelo estado real; não declare sucesso parcial como completo.
5. Releia os arquivos gravados, confira unicidade de `## Agent skills`, links, caminhos e ausência de placeholders. Se já houver configuração equivalente, não escreva novamente. Registre no resumo **Matt configurado pelo adaptador nativo SDD; setup upstream não invocado** (ou reutilizado/pendente, conforme evidência). Prossiga para EGM, Git e verificação final sem pedir outro slash command. Se a sessão não carregou as novas instruções, indique reinício uma única vez no handoff final.

## Conteúdos próprios para projeto novo

Use como conteúdo inicial, não como arquivos vazios ou cópias extras. Adapte somente decisões confirmadas. O bloco de instruções fica no arquivo canônico; quando CLAUDE.md contém apenas `@AGENTS.md`, escreva em AGENTS.md e preserve o ponteiro. Em Brownfield, acrescente apenas lacunas aprovadas aos documentos existentes.

### Bloco no arquivo canônico

```markdown
## Agent skills

### Issue tracker

O trabalho é rastreado pelos documentos canônicos do SDD. Consulte docs/agents/issue-tracker.md.

### Domain docs

Consulte docs/agents/domain.md para localizar glossários e decisões de arquitetura.
```

Se triagem estiver disponível e selecionada, acrescente ao mesmo bloco:

```markdown
### Triage labels

Consulte docs/agents/triage-labels.md para o vocabulário de triagem.
```

### docs/agents/issue-tracker.md

```markdown
# Issue tracker

Tracker personalizado: docs/features/ (Modular SDD). Localize a feature pelo ID no roadmap existente ou pelo caminho informado. Use spec.md e PRD, quando existir, como fontes de requisitos. Em Light, use os critérios e plano curto do registro existente, sem criar pasta só para o tracker.

No Standard, consulte tasks.md e a tarefa individual quando existir. No Strict, tasks.md é o índice; tasks/<tarefa>/task.md é a fonte de status e critérios, e plan.md contém o plano da tarefa selecionada. Não duplique trabalho em .scratch/.

Alterações de requisitos, tarefas e status seguem as skills responsáveis, aprovações e gates SDD. Triagem não autoriza implementação. Para code-review, forneça a fonte real da spec/critérios, baseline Git resolvível e escopo; para tdd, confirme os seams com o usuário conforme a skill.
```

### docs/agents/domain.md

```markdown
# Domain docs

Layout single-context. Consulte GLOSSARY.md, quando existir, e os ADRs relevantes em docs/adr/. CONTEXT.md, quando existente, descreve contexto e não substitui nem duplica o glossário. Respeite termos e decisões registrados; sinalize conflitos antes de alterar.

Crie glossário somente quando houver termos reais e ADR somente quando uma decisão justificar o registro. Se não existirem, prossiga sem criar documentos vazios.
```

Para multi-context já identificado e confirmado, substitua a descrição por GLOSSARY-MAP.md (ou mapa canônico existente), caminhos reais dos glossários e ADRs por contexto. Não invente bounded contexts.

### docs/agents/triage-labels.md (somente quando aplicável)

```markdown
# Triage labels

| Papel | Label no tracker |
| --- | --- |
| needs-triage | needs-triage |
| needs-info | needs-info |
| ready-for-agent | ready-for-agent |
| ready-for-human | ready-for-human |
| wontfix | wontfix |

Use o mapeamento confirmado. ready-for-agent não autoriza implementação sem os gates SDD aplicáveis.
```

Preserve mapeamentos existentes; não crie labels remotos por este procedimento.

## Limites e verificação de consumo

Configuração de arquivos não comprova invocação de tdd, code-review, domain-modeling ou isolamento de revisores. Confirme na sessão a origem/versão e o contrato de cada consumidora quando necessária. Na revisão fixada, code-review exige tracker fornecido, baseline resolvível, diff não vazio, fonte de spec e dois subagentes com contexto fresco; tdd exige confirmação de seams. Não invente spec, baseline, autorização, teste ou revisão. Se faltar requisito, retome somente a preparação necessária ou solicite alternativa autorizada. A configuração nativa não aprova G0–G4, não autoriza Git e não dispensa verificações.

Referências de contrato: mattpocock/skills na revisão 1fffdf0c54d934d4cde43044cdf7477ec5284dfd, skills de engenharia tdd, code-review e domain-modeling. A compatibilidade operacional ainda depende de validação no agente real.
