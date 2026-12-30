# Recomendações para a stack do projeto

Leia no setup, depois de identificar as aplicações, ou quando a pessoa pedir sugestões de ferramentas. A etapa é dispensável e não é gate: recusa ou adiamento não bloqueia o preparo. Não a repita a cada tarefa.

## 1. Inventariar

Rode `python3 inventory.py PROJETO` (script da skill sdd-doctor; offline, sem escrita). Ele lista, por aplicação, dependências, ferramentas e comandos declarados e, no projeto, skills, agentes, hooks, plugins e MCPs do Claude Code e do OpenCode. Só mostra nomes: não abra arquivos de MCP ou settings para ver o resto, pois podem conter chaves. Isso reduz a exposição, sem garanti-la: uma credencial usada como nome (por exemplo, de um MCP) aparece na saída. Se notar uma, não a repita nem compartilhe a saída; avise a pessoa para trocar a credencial e o nome.

- Manifest não interpretado: leia-o manualmente. Pasta fora de `## Aplicações`: confirme se é aplicação antes de tratá-la como tal.
- Confira na sessão o que está realmente disponível, inclusive recursos pessoais, sem alterá-los. Estar configurado não prova uso, versão ou funcionamento.
- Leia as seções de qualidade, skills da stack e recusas já registradas no AGENTS.md da raiz e de cada aplicação.

## 2. Filtrar

Toda recomendação parte de um sinal concreto no projeto (arquivo, dependência, comando, regra registrada) ou de um pedido da pessoa. Popularidade da ferramenta não é sinal. Descarte o que:

- já existe, foi recusado ou é coberto por outro recurso, inclusive pessoal;
- duplica `tdd`, `code-review`, Ponytail, Untangle, EGM, o Guard ou um MCP já configurado; revisores e geradores de testes entram aqui;
- conflita com o SDD: hook que formata, corrige ou testa a cada edição roda no host e altera arquivos fora do journal; servidor com acesso a banco, Docker ou nuvem precisa de pedido explícito;
- exige runtime da aplicação no host, só atende agente que o projeto não usa ou não serve para a versão instalada.

Em core-only, não proponha integrações do modo completo. MCPDoc só a pedido (integracoes.md).

## 3. Classificar

- **Essencial:** sem isso, uma regra que o projeto já escolheu não pode ser cumprida. Exemplos: Ponytail ausente no modo completo, Guard ausente no Strict, CI que exige lint sem comando definido. Cite a regra.
- **Opcional:** ajuda, mas nenhuma regra depende disso. No máximo três por aplicação, por ordem de benefício; mais só a pedido.
- **Nada a recomendar** é um resultado válido: diga isso e siga.

Prefira, nesta ordem: usar o que já está configurado; registrar um comando que já existe; ferramenta oficial do framework; recurso de terceiros.

Antes de indicar skill, plugin ou MCP externo, confira na origem: autor, licença, versão ou commit, data da última atualização, permissões e compatibilidade com o agente. Leia o SKILL.md; o nome engana. Use `find-skills` se estiver disponível. O que não puder confirmar fica NÃO VERIFICADO; não invente nome nem comando. Se nada servir, diga isso.

## 4. Apresentar e aprovar

Uma lista só, separada por aplicação, essenciais primeiro. Para cada item: o que é, sinal encontrado, benefício, custo ou risco, origem, comando ou diff exato e como desfazer.

Peça aprovação item por item; a pessoa pode aprovar vários pelo nome na mesma resposta. Instalar e alterar arquivo são autorizações separadas, e silêncio não é aprovação. Instale no escopo do projeto, nunca no pessoal sem pedido, e com versão fixada quando a ferramenta permitir. Ferramenta de qualidade da aplicação entra por tarefa do sdd-workflow, em container, não pelo setup. Preserve o que existe: mostre o diff e grave conforme a seção 2.1 do SKILL.md. Repita o inventário depois e informe se o agente precisa ser reiniciado.

## 5. Registrar

No AGENTS.md da aplicação (ou da raiz, se valer para todas), no mesmo diff: o que foi aprovado e quando usar; em uma linha, o que foi recusado ou adiado e a condição. Item recusado não volta a ser perguntado até a pessoa pedir ou a condição mudar. Reutilize a seção existente (por exemplo, `Qualidade`), sem criar outra.

Abordagem inspirada no [Claude Automation Recommender](https://github.com/anthropics/claude-plugins-official/tree/13c93bde72a6e3b1d001eab1bec73f9177f4fe1c/plugins/claude-code-setup) (Anthropic, Apache-2.0), sem cópia de texto. Se ele estiver instalado e a pessoa quiser usá-lo, aplique às sugestões os passos 2 a 5.
