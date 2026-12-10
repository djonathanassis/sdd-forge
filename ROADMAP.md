# Roadmap — SDD Forge

| Versão | Objetivo | Estado |
| --- | --- | --- |
| v0.7.14 | Consolidação | TEST-02 reportado |
| v0.7.15 | Docker obrigatório e estrutura proporcional | Exercitado na v0.7.16 |
| v0.7.16 | Confiabilidade | TEST-03/04 reportados, limitações registradas |
| v0.7.17 | Autonomia, autorização e reprodutibilidade | Regras incorporadas; validação real pendente |
| v0.7.18 (proposta) | Arquitetura e domínio | Depende de TEST-06/07 |
| v0.8.0 (proposta) | Estabilização multiplataforma | Depende das validações |
| v0.9.0 (proposta) | Candidata estável | Regressões e exemplos reproduzíveis |
| v1.0.0 (proposta) | Estável | Skills e perfis comprovados; sem bloqueios críticos conhecidos |

| ID | Cenário | Estado |
| --- | --- | --- |
| TEST-01 | Python CLI Greenfield Strict | Reportado v0.7.11 |
| TEST-02 | Hello World Full Stack Greenfield Strict | Reportado v0.7.14 |
| TEST-03 | Docker modular Brownfield Standard | Reportado v0.7.16; commit df54f24 |
| TEST-04 | API Laravel Greenfield Light | Reportado v0.7.16; commit 1f06191 (autorização ambígua, MEL-021) |
| TEST-05 | Evolução API Brownfield Light com prompt curto | Próximo, v0.7.17 |
| TEST-06 | Encurtador Greenfield Standard, HLD, roadmap, paralelismo | Pendente |
| TEST-07 | PIX simulado Greenfield Strict, domínio, ADR, LLD, G2 | Pendente |
| TEST-08 | Evolução PIX Brownfield Strict | Pendente |
| TEST-09 | OpenCode, retomada, alternativas G2 | Pendente |

Preserve projetos originais. TEST-05 deve verificar autonomia sem repetir políticas, autorização inequívoca do commit, instruções duráveis e regressões. Configure Matt quando necessário; não declare handoff ou G2 comprovados sem execução. Valide portabilidade, autorização por feature, retomada e PR autorizado. Sem novas skills ou gates por rotina. Não confunda testes offline com validação de agentes.
