# Análise estrutural Brownfield

Capacidade obrigatória antes de fechar G0 e iniciar G1 em mudança Brownfield, proporcional à área afetada e ao risco. Em Greenfield sem código afetado, dispense com motivo. Diagnóstico somente leitura, sem refatorar, remover testes, alterar arquivos, instalar dependências, fazer commits ou ampliar escopo.

## Integração preferencial

Prefira a skill externa untangle-codebase (https://github.com/caldoai/skills/tree/main/skills/untangle-codebase). Verifique origem, versão, disponibilidade na sessão, restrições de invocação e comportamento documentado da versão instalada. A versão consultada na proposta declara `disable-model-invocation: true` e conduz refatoração ampla; não a execute integralmente durante diagnóstico. Use somente um modo/interface oficialmente suportado que garanta diagnóstico restrito e sem escrita. Se não houver esse modo, não contorne a restrição manual-only nem suponha que instruções adicionais neutralizem a refatoração: use o procedimento nativo mínimo abaixo. O install.sh instala a skill por padrão no escopo selecionado (exceto --core-only/--no-untangle). Se ausente, informe essa opção sem instalar durante o workflow e sem bloquear o diagnóstico. Refatoração com a skill externa só após escopo, critérios de preservação, plano e aprovações pertinentes; se a versão não respeitar esses limites, use o fluxo nativo de implementação. Não declare integração executada quando apenas consultou suas instruções. Quando não houver modo somente leitura comprovado, use diretamente o procedimento mínimo nativo, registrando o motivo (ausente, interface não verificada ou não suportada), origem/ref quando verificáveis e o escopo analisado. Não solicite invocação de refatoração ampla só para demonstrar integração.

## Procedimento mínimo nativo

1. Identifique ponto de entrada, módulos, contratos, código/testes e elementos reutilizáveis da área afetada.
2. Procure Hidden Links (duplicações, estado compartilhado implícito, ordem de chamada e dependências ocultas), Needless Links (acoplamento indevido, vazamento de internals e direção de dependências) e Surplus (wrappers sem valor, generalização prematura e código aparentemente morto). Diferencie evidência de hipótese; uma exceção ou retry pode ser requisito legítimo.
3. Avalie impactos de mudança e regressões. Consulte grafo/imports e histórico Git quando agregarem informação; não faça varredura global por rotina. Use ferramentas de leitura confiáveis, runtimes somente em containers conforme política.
4. Proponha a menor mudança necessária, preservando comportamento e contratos, ou indique que nenhuma refatoração é necessária. Separe melhoria independente do escopo atual. Não remova testes nem altere arquitetura durante diagnóstico.
5. Registre no G0 da spec ou artefato equivalente: escopo, mecanismo usado (externo comprovado/nativo), achados relevantes por caminho/símbolo, impactos, reutilização e pendências. Sem novo artefato obrigatório. Incorpore ao G1/G3 somente o que foi autorizado.

Light: inspeção localizada; Standard: módulos e dependências afetadas; Strict: contratos, invariantes, segurança, dados, integração e riscos, aprofundando somente onde houver evidência. Se falta de acesso impedir análise suficiente, mantenha G0 pendente, não finja diagnóstico. Reutilize evidência válida na retomada; reavalie somente mudanças materiais.
