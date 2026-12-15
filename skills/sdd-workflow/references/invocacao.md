# Evidência de invocação (MEL-093)

Use a interface nativa da sessão para confirmar a skill dona antes de elaborar o artefato ou iniciar a implementação. Disponibilidade, origem, invocação, execução do contrato e validação do resultado são fatos distintos. Uma leitura de SKILL.md ou uma declaração do executor não comprova chamada. Se a interface não expuser evidência suficiente, registre UNVERIFIED e use somente alternativa manual autorizada quando necessária; não simule chamada nem crie recibo retroativo.

## Diagnóstico opcional, somente leitura

Quando houver dúvida, auditoria solicitada ou retomada com evidência incompleta, o script local `scripts/check-skill-trace.py` inspeciona um trace explicitamente selecionado, sem instalar hooks, ler bancos internos, descobrir arquivos privados ou escrever no projeto. Use apenas export/transcript autorizado e mantenha-o privado, fora do worktree. Não publique nem envie o trace a outro serviço. A saída não inclui paths, argumentos, textos nem resultados privados.

```bash
python3 "$WORKFLOW/scripts/check-skill-trace.py" \
  --agent opencode --trace "$TRACE" \
  --from-record 1 --through-record 40 \
  --require sdd-tasks --require sdd-plan-task
```

Números são exemplos: selecione os registros da demanda atual até antes da escrita/apresentação examinada; não reutilize invocação de tarefa anterior. Para Claude Code use `--agent claude-code` e JSONL com registros assistant/user, tool_use Skill e tool_result pareado pelo ID. Para OpenCode use export JSON com messages, partes tool/skill e estados completed/error; mensagem nativa type=skill com conteúdo é evidência de carregamento, não prova isolada da chamada de ferramenta. Formatos diferentes, entradas manuais, subagentes fora do trace, IDs não resolvidos e retornos incompletos podem não ser observáveis. Confirme a versão e o formato real antes de usar; documentação de referência: https://opencode.ai/docs/build/api e https://code.claude.com/docs/en/how-claude-code-works . Adaptadores ainda exigem validação com sessões reais de cada versão.

Exit 0 = todas as chamadas requeridas observadas no intervalo; 1 = evidência insuficiente ou falha; 2 = trace/formato/intervalo inválido. INVOKED indica chamada e retorno de sucesso observados, não conclusão do contrato. LOAD_OBSERVED indica carregamento, FAILED indica erro e UNVERIFIED ausência de prova suficiente. Eventos anteriores e falhas permanecem visíveis; confira a chamada pertinente à etapa, não apenas o agregado. O hash identifica os bytes fornecidos, não autentica o trace. Origem/versão carregada, resultado do contrato, aprovações, escopo, ordem de escrita e G0–G4 continuam dependentes de evidência própria. Não use exit 0 como autorização nem como prova de execução integral. Não torne o script obrigatório para cada tarefa ou para Light; prefira evidência nativa já observável e registre apenas pendências relevantes.
