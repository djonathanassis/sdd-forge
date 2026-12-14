# Revisar o HLD

Use quando o usuário solicitar avaliação abrangente. Leia o HLD completo, template e fontes relevantes; considere o contexto atual do código em Brownfield. Se não há HLD, ofereça criação apenas se necessário. A revisão de HLD não substitui egm-review nem a revisão humana registrada de G2.

1. Diagnostique as seções relevantes: adequada, incompleta, ausente, contraditória ou fora do escopo. Verifique requisitos sem critério, decisões sem justificativa, restrições sem origem, divergência entre código e desenho, duplicação, ADRs inconsistentes, riscos omitidos, setas sem significado e referências quebradas. Não exija seções irrelevantes.
2. Apresente mapa breve de achados, evidência e gravidade; separe correções editoriais de mudanças de arquitetura. Confirme escopo de revisão antes de editar. Se solicitado apenas diagnóstico, não grave arquivos.
3. Entreviste apenas sobre lacunas relevantes seguindo `criar.md`. Preserve decisões existentes até autorização de mudança. Encaminhe detalhes ao LLD sem apagar a única fonte da informação. Não renumere ou reorganize apenas para encaixar no template.
4. Após aprovação do conjunto de mudanças materiais, aplique diff limitado no caminho atual, atualize ADRs conforme SKILL.md, preserve o histórico e verifique referências cruzadas. Sugira correções em outros documentos; não os altere sem escopo autorizado.
5. Informe achados resolvidos e pendentes, mudanças, status e eventuais bloqueios. Não simule revisão independente nem libere gates.
