# Política de estrutura e ambiente de desenvolvimento

Docker e Docker Compose são obrigatórios para o ambiente das aplicações em Light, Standard e Strict. Git, editor, agente e ferramentas de instalação/diagnóstico do Modular SDD podem permanecer no host; PHP, Composer, Node.js, npm, Python ou outros runtimes e gerenciadores **da aplicação** não são pré-requisitos do host. Não confunda esses dois ambientes.

## Organização proporcional

| Arquitetura | Layout Greenfield | Compose na raiz |
| --- | --- | --- |
| Uma aplicação (API, CLI, web integrada) | Estrutura nativa na raiz | Serviços declarados diretamente |
| Full Stack com aplicações independentes | Um Git; backend/ e frontend/ | include dos arquivos locais |
| Múltiplos serviços no mesmo repositório | Um Git; diretórios por serviço, conforme arquitetura | include dos arquivos locais |

Não crie frontend fictício, nem monorepo artificial para uma aplicação. Uma API com banco/cache de apoio continua uma aplicação; declare esses serviços no seu Compose. Não adicione serviços, gerenciadores de monorepo ou tecnologias sem necessidade aprovada. Brownfield: mantenha nomes, diretórios e configurações equivalentes existentes; registre desvios materiais e proponha migração aprovada, sem reorganizar automaticamente. O padrão novo é `docker-compose.yml`, mas `compose.yaml`, `compose.yml` e `docker-compose.yaml` existentes são equivalentes quanto ao nome.

### Exemplo Full Stack (não é scaffold obrigatório)

```text
project/
├── backend/
│   ├── Dockerfile
│   ├── .dockerignore
│   └── docker-compose.yml
├── frontend/
│   ├── Dockerfile
│   ├── .dockerignore
│   └── docker-compose.yml
├── docker-compose.yml
├── docs/
├── AGENTS.md
└── README.md
```

```yaml
include:
  - backend/docker-compose.yml
  - frontend/docker-compose.yml
```

Para monorepo de serviços sem front-end, inclua apenas os módulos reais. Cada aplicação construída localmente possui Dockerfile e .dockerignore próprios; serviços de infraestrutura que usam imagens oficiais não precisam de Dockerfile artificial. Use Compose moderno (`docker compose`) com suporte a `include`. Os caminhos relativos dos arquivos incluídos são resolvidos em relação ao próprio diretório de cada módulo. Nomes de serviços, volumes e redes não podem conflitar. A raiz orquestra, módulos declaram seus serviços; recursos compartilhados ficam no dono apropriado. Confira a documentação oficial: https://docs.docker.com/reference/compose-file/include/.

## Preparação, execução e verificação

- Setup registra política e organização no arquivo canônico, não cria infraestrutura. Se stack/layout ainda não forem conhecidos, registre que a organização será definida no G0/G1; não repita perguntas já respondidas. Doctor inventaria Docker CLI, Compose e arquivos. Confirme na sessão o contexto local autorizado e o daemon, sem conectar a daemon remoto não aprovado. Ausência é pendência de execução, não erro de instalação das skills. Não inicie Docker Desktop/daemon nem instale ferramentas automaticamente.
- Spec e plano referenciam a política; descrevem serviços, versões, lockfiles, volumes, permissões, portas, prontidão e hot reload quando pertinentes. Use nomes de serviço na rede interna (por exemplo, proxy Vite para http://backend:8000), não localhost de outro container. Exponha portas somente quando necessário; prefira bind local para desenvolvimento. Não dependa de IP fixo nem trate depends_on simples como prova de prontidão.
- Bootstrap/scaffolding, instalação de dependências, testes, lint, build e execução da aplicação em containers, inclusive sondagens de runtime. Antes de existir Compose, planeje um container temporário com imagem e montagens aprovadas. Use dependências e permissões reproduzíveis; assegure que volumes não ocultem dependências sem inicialização. Não exija dependências da aplicação instaladas no host. Sem Docker disponível, bloqueie somente a execução dependente e não use fallback nativo.
- Revise configurações e includes confiáveis antes de executar; valide `docker compose config --quiet` sem revelar variáveis/segredos. Use `docker compose run --rm <serviço> <comando>` ou `docker compose exec <serviço> <comando>` conforme estado real. Use `docker compose up`/`down` conforme o plano, sem excluir volumes nem recursos alheios. Não monte Docker socket, use modo privilegiado ou contexto remoto por conveniência. Não faça prune ou down -v sem autorização específica. Não exponha segredos em imagens, logs ou Git.
- README é o dono dos comandos reais, executáveis da raiz. G4 exige evidência dos testes aplicáveis dentro dos containers. Mudança de infraestrutura exige configuração válida, bootstrap reproduzível, integração e regressões reais, e verificação de hot reload se requerido. Planejar ou ter Dockerfile não equivale a executar. Não crie artefato SDD extra só para registrar Docker.
