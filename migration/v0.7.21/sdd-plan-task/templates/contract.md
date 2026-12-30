# Moldes de contrato (usar somente o necessário no plan.md)

### <METHOD /route> — <novo/alterado/removido>
- Autenticação/autorização:
- Parâmetros (tipo, obrigatório, limites):
- Corpo e cabeçalhos de entrada:
- Resposta de sucesso (status, corpo, headers):
- Erros (status, códigos estáveis):
- Compatibilidade e consumidores:
- BFF, se aplicável (rota upstream e transformações):

### <evento ou tópico> — <novo/alterado/removido>
- Direção, produtor, consumidor e destino:
- Autorização:
- Payload (campos, tipos, obrigatórios):
- Confirmação/entrega:
- Erros e idempotência (referência à regra):
- Compatibilidade:

### <tabela / banco> — <novo/alterado/removido>
| Coluna | Tipo | Nulável | Padrão | Observação |
| --- | --- | --- | --- | --- |
- Chave primária:
- Unicidade:
- Chaves estrangeiras e regras de exclusão:
- Índices:
- Outras restrições e como conferir:
- Compatibilidade e migração:

Para alteração, mostre antes/depois apenas do delta. Para remoção, motivo, impacto e retirada segura. Use o mesmo princípio para outras interfaces. Remova placeholders e itens não aplicáveis; nunca invente valores. Vincule itens aos critérios na seção Verificação do contrato do plano.
