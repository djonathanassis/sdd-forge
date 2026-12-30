# Política de estrutura e ambiente de desenvolvimento

Docker e Docker Compose são obrigatórios para o ambiente das aplicações em Light, Standard e Strict. Git, editor, agente e ferramentas de instalação/diagnóstico do Modular SDD podem permanecer no host; PHP, Composer, Node.js, npm, Python ou outros runtimes e gerenciadores **da aplicação** não são pré-requisitos do host. Não confunda esses dois ambientes.

## Organização proporcional

| Cenário | Layout | Compose na raiz |
| --- | --- | --- |
| Greenfield, uma aplicação (API, CLI, web integrada) | `apps/<nome>/` (contrato em `apps.md`) | Serviços declarados diretamente; build context `apps/<nome>` |
| Greenfield, várias aplicações | Um Git; `apps/<nome>/` por aplicação, conforme arquitetura | include dos arquivos locais em `apps/<nome>/` |
| Brownfield | Estrutura nativa na raiz, preservada | Compose existente; mudança só com aprovação |

Não crie frontend fictício, nem monorepo artificial para uma aplicação. Uma API com banco/cache de apoio continua uma aplicação; declare esses serviços no seu Compose. Não adicione serviços, gerenciadores de monorepo ou tecnologias sem necessidade aprovada. Brownfield: mantenha nomes, diretórios e configurações equivalentes existentes; registre desvios materiais e proponha migração aprovada, sem reorganizar automaticamente. O padrão novo é `docker-compose.yml`, mas `compose.yaml`, `compose.yml` e `docker-compose.yaml` existentes são equivalentes quanto ao nome.

### Exemplo Full Stack (não é scaffold obrigatório)

```text
project/
├── apps/
│   ├── backend/
│   │   ├── AGENTS.md
│   │   ├── Dockerfile
│   │   ├── .dockerignore
│   │   └── docker-compose.yml
│   └── frontend/
│       ├── AGENTS.md
│       ├── Dockerfile
│       ├── .dockerignore
│       └── docker-compose.yml
├── docker-compose.yml
├── docs/
├── AGENTS.md
└── README.md
```

```yaml
include:
  - apps/backend/docker-compose.yml
  - apps/frontend/docker-compose.yml
```

Para monorepo de serviços sem front-end, inclua apenas os módulos reais. Cada aplicação construída localmente possui Dockerfile e .dockerignore próprios; serviços de infraestrutura que usam imagens oficiais não precisam de Dockerfile artificial. Use Compose moderno (`docker compose`) com suporte a `include`. Os caminhos relativos dos arquivos incluídos são resolvidos em relação ao próprio diretório de cada módulo. Nomes de serviços, volumes e redes não podem conflitar. A raiz orquestra, módulos declaram seus serviços; recursos compartilhados ficam no dono apropriado. Confira a documentação oficial: https://docs.docker.com/reference/compose-file/include/.

## Preparação, execução e verificação

- Setup registra política e organização no arquivo canônico, não cria infraestrutura. Se stack/layout ainda não forem conhecidos, registre a regra durável de seleção por arquitetura; decisões concretas pertencem ao G0/G1; não repita perguntas já respondidas. Doctor inventaria Docker CLI, Compose e arquivos. Confirme na sessão o contexto local autorizado e o daemon, sem conectar a daemon remoto não aprovado. Ausência é pendência de execução, não erro de instalação das skills. Não inicie Docker Desktop/daemon nem instale ferramentas automaticamente.
- Spec e plano referenciam a política; descrevem serviços, versões, lockfiles, volumes, permissões, portas, prontidão e hot reload quando pertinentes. Use nomes de serviço na rede interna (por exemplo, proxy Vite para http://backend:8000), não localhost de outro container. Exponha portas somente quando necessário; prefira bind local para desenvolvimento. Não dependa de IP fixo nem trate depends_on simples como prova de prontidão.
- Bootstrap/scaffolding, instalação de dependências, testes, lint, build e execução da aplicação em containers, inclusive sondagens de runtime. Antes de existir Compose, planeje um container temporário com imagem e montagens aprovadas. Use dependências e permissões reproduzíveis; assegure que volumes não ocultem dependências sem inicialização. Não exija dependências da aplicação instaladas no host. Sem Docker disponível, bloqueie somente a execução dependente e não use fallback nativo.
- Revise configurações e includes confiáveis antes de executar; valide `docker compose config --quiet` sem revelar variáveis/segredos. Use `docker compose run --rm --no-deps <serviço> <comando>` quando o comando não depender de outros serviços (não use --no-deps se precisar de banco, cache ou outro serviço); ou `docker compose exec <serviço> <comando>` conforme estado real. Use `docker compose up`/`down` conforme o plano, sem excluir volumes nem recursos alheios. Não monte Docker socket, use modo privilegiado ou contexto remoto por conveniência. Não faça prune ou down -v sem autorização específica. Não exponha segredos em imagens, logs ou Git.
- README é o dono dos comandos reais, executáveis da raiz. G4 exige evidência dos testes aplicáveis dentro dos containers. Mudança de infraestrutura exige configuração válida, bootstrap reproduzível, integração e regressões reais, e verificação de hot reload se requerido. Planejar ou ter Dockerfile não equivale a executar. Não crie artefato SDD extra só para registrar Docker.

## Reprodutibilidade e isolamento de validação

- Após mudança em bootstrap, sentinela, lockfile ou inicialização, repita o caminho completo documentado com dependências/volumes vazios em cópia ou projeto Compose de teste de nome único, montagens e recursos exclusivos verificados. Não confunda teste focalizado de sentinela com bootstrap completo; sem reexecução exigida, registre critério pendente. Não use `down -v` no projeto de trabalho como atalho. Imagens base em cache e build sem cache são coisas distintas; registre o que foi realmente testado.
- Planeje limpeza com escopo explícito: somente recursos comprovadamente novos, descartáveis, exclusivos da tarefa e sem dados do usuário, com autorização de criação e descarte no plano. Não remova volumes nomeados/external, bind mounts, volumes preexistentes ou de propriedade incerta sem autorização específica. Prefira remover recursos descartáveis individualmente por identidade verificada; não amplie autorização para prune/down -v. Se dúvida, preserve e informe. Use nomes de projeto/portas isolados, sem conflito com serviços existentes. Aplique o isolamento desde o primeiro comando da tarefa, inclusive o Red: projeto Compose próprio (`docker compose -p <nome>`), que separa só redes e volumes sem nome fixo, e tags de imagem próprias. Ele não separa volume `external` ou com `name:`, `container_name` nem portas publicadas, e o Compose continua lendo o `.env`: confira `docker compose config --quiet` e esses campos no arquivo e, se existirem, use um override de teste com nomes e portas próprios e `--env-file` descartável; cópia limpa usa outro projeto e outras tags, para não sobrescrever nem reutilizar as do worktree. Script de inicialização de banco não roda em volume já inicializado: um Red no projeto padrão deixaria dados que só um descarte autorizado corrige.
- Valide permissões de arquivos e UID/GID quando pertinente, rede e hot reload no ambiente real. Registre plataforma, arquitetura, engine/Compose e limitações; não declare portabilidade Linux/Docker Desktop/OrbStack sem evidência. Polling é alternativa justificada por eventos perdidos, não configuração universal.
