## Modular SDD

<!-- Preencha somente com decisões confirmadas. Use caminhos reais quando existentes; os abaixo são padrões para projeto novo. Remova este comentário e todos os placeholders antes de gravar. -->

- Agente: <agente e arquivo canônico confirmados>.
- Perfil padrão: <política confirmada: seleção por risco ou perfil fixo; elevar quando exigido, nunca rebaixar Strict>.
- Idioma: <idioma confirmado>.
- Entrega: <condição de conclusão confirmada; validação local ou merge confirmado>. Commit, push e PR somente mediante autorização; merge por decisão humana.
- Commits locais por feature: <desabilitado (padrão) | habilitado: o humano pode autorizar, no tasks.md da feature, commits locais após o G4 de cada tarefa>. Push, PR e merge sempre exigem autorização própria.

### Documentação canônica

- Contexto: `CONTEXT.md` (quando necessário).
- Glossário: `GLOSSARY.md` (quando necessário; respeitar contexto local).
- Concepts Brief: `docs/concepts_brief.md`.
- HLD: `docs/hld.md`.
- LLD: `docs/lld.md`.
- Roadmap: `docs/roadmap.md` (fonte canônica do status das features).
- ADRs: `docs/adr/`.
- Features: `docs/features/`.

Crie artefatos somente quando necessários; reutilize equivalentes existentes. No Strict, `tasks.md` é índice, `task.md` é fonte canônica do status e dos critérios individuais e `plan.md` é elaborado somente para a tarefa selecionada. No Standard, `tasks.md` contém as tarefas não individualizadas. Não duplique fontes.

### Integrações

<!-- Referencie somente configurações existentes; caso contrário, indique pendência/não utilizada. Não copie políticas do tracker ou triagem. Não presuma disponibilidade em sessões futuras. Não registre estado transitório (sem commit, revisão não executada, verificação pendente): registre regras, caminhos e comandos. -->

- Matt Pocock: <referências às instruções existentes ou pendência confirmada>. Não duplicar trabalho SDD em `.scratch/` nem tratar `ready-for-agent` como autorização.
- EGM: <habilitado (plugin/versão) ou não utilizado>. Invocação manual pelo usuário com o comando fornecido pelo `sdd-workflow`. Sem revisão independente compatível, o Strict requer revisão humana registrada para G2.
- Verificação: <comandos confirmados e referência à fonte; omita a linha enquanto não houver comando>.

<!-- Somente com EGM habilitado: linha oficial lida pelo EGM para gravar o brief em docs/. -->
EGM artifact directory: docs

### Execução

Use `sdd-workflow` como orquestrador; <use perfil fixo confirmado ou selecione por risco conforme política acima> e respeite G1–G4 aplicáveis. No Strict, não implemente sem aprovação explícita da revisão atual do plano (G3). Use `sdd-implement` para executar tarefa autorizada; só conclua após G4 e a condição de entrega. Não use Spec Kit. Preserve instruções, trabalho e decisões existentes.
