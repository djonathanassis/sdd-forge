# Análise estrutural Brownfield

Capacidade obrigatória antes de fechar G0 e iniciar G1 em mudança Brownfield, proporcional à área afetada e ao risco. Em Greenfield sem código afetado, dispense com motivo. Diagnóstico somente leitura, sem refatorar, remover testes, alterar arquivos, instalar dependências, fazer commits ou ampliar escopo.

## Integração Untangle

Na instalação completa, a skill externa untangle-codebase (https://github.com/caldoai/skills/tree/main/skills/untangle-codebase) é obrigatória em refatoração estrutural Brownfield autorizada, não em toda mudança funcional e não em G0. Verifique origem, versão, disponibilidade na sessão e restrições de invocação. A referência fixada declara `disable-model-invocation: true` e conduz refatoração ampla. Quando não houver modo somente leitura comprovado, use o procedimento nativo para G0, registrando motivo, origem/ref quando verificáveis e escopo; não alegue execução externa por leitura nem contorne a restrição manual-only. Não solicite invocação de refatoração ampla só para demonstrar integração.

Se a análise justificar refatoração estrutural, registre tarefa/escopo e critérios de preservação no plano, sem ampliar o trabalho funcional. Após G3 e pré-condições do sdd-implement, solicite invocação manual pelo operador, com escopo aprovado; confirme que a interface permite respeitar os controles SDD antes de iniciar. Não autorize remoção de testes/comentários, mudanças globais ou loops de revisão adicionais apenas porque a skill sugere: exigem escopo aprovado e provas. Se indisponível ou incompatível, mantenha a refatoração pendente e solicite decisão explícita sobre preparação ou alteração da política; não use o procedimento nativo como falsa execução obrigatória. Em core-only explicitamente escolhido, o procedimento nativo também atende a refatoração sob os gates, sem exigir a skill. Instalação padrão é por SHA fixado; opções de exclusão não removem cópias nem substituem autorização.

## Procedimento mínimo nativo

1. Identifique ponto de entrada, módulos, contratos, código/testes e elementos reutilizáveis da área afetada.
2. Procure Hidden Links (duplicações, estado compartilhado implícito, ordem de chamada e dependências ocultas), Needless Links (acoplamento indevido, vazamento de internals e direção de dependências) e Surplus (wrappers sem valor, generalização prematura e código aparentemente morto). Diferencie evidência de hipótese; uma exceção ou retry pode ser requisito legítimo.
3. Avalie impactos de mudança e regressões. Consulte grafo/imports e histórico Git quando agregarem informação; não faça varredura global por rotina. Use ferramentas de leitura confiáveis, runtimes somente em containers conforme política.
4. Proponha a menor mudança necessária, preservando comportamento e contratos, ou indique que nenhuma refatoração é necessária. Separe melhoria independente do escopo atual. Não remova testes nem altere arquitetura durante diagnóstico.
5. Registre no G0 da spec ou artefato equivalente: escopo, mecanismo usado (externo comprovado/nativo), achados relevantes por caminho/símbolo, impactos, reutilização e pendências. Sem novo artefato obrigatório. Incorpore ao G1/G3 somente o que foi autorizado.

Light: inspeção localizada; Standard: módulos e dependências afetadas; Strict: contratos, invariantes, segurança, dados, integração e riscos, aprofundando somente onde houver evidência. Se falta de acesso impedir análise suficiente, mantenha G0 pendente, não finja diagnóstico. Reutilize evidência válida na retomada; reavalie somente mudanças materiais.
