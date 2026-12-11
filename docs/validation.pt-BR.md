# Notas de validação e publicação

[English](validation.md) | **Português (Brasil)**

## Evidências e verificações independentes

O workspace original do Fabric executou o pipeline com sucesso, gerou o modelo semântico e implantou o relatório. As três páginas foram inspecionadas visualmente no ambiente original. A exportação de backup informou 3 partes do pipeline, 35 do relatório e 8 do modelo semântico (46 no total). A verificação de integridade do ZIP foi aprovada localmente. O backup original incluía um arquivo `.schedules`, apesar de o README gerado do backup indicar o contrário; o agendamento foi mantido como exemplo desativado, não como definição ativa.

Para a cópia destinada ao público, o teste com a biblioteca padrão reproduz as contagens conhecidas da amostra, a atualização mais recente do pedido válido e os totais financeiros decimais exatos. Valida a amostra fixa de cinco arquivos, não o comportamento do runtime Spark; quando resta um empate entre registros não idênticos após a ordenação primária, o teste explicitamente delega a decisão à regra de hash do Spark. Foram verificadas a sintaxe Python e a estrutura dos notebooks, assim como a leitura dos JSONs exportados, as contagens de páginas e visuais e as referências às medidas. As versões sanitizadas não foram executadas no Fabric.

## Ajustes da cópia destinada ao público

- Foram selecionados o notebook V2 exportado e o notebook de implantação exportado, não os downloads duplicados mais antigos. Foram removidas saídas de células, metadados de runtime e contagens de execução; os identificadores do ambiente foram substituídos por marcadores explícitos. Os arquivos originais não foram editados.
- Foram preservadas as regras de negócio e o layout do relatório. Substituíram-se os IDs de workspace, Lakehouse, notebook, relatório de origem e modelo semântico e o nome do workspace na conexão do relatório; mantiveram-se os lineage tags do modelo e os identificadores de páginas e visuais PBIR, que são referências estruturais internas, não credenciais de conta.
- Foram omitidos três arquivos `.platform` com IDs lógicos zerados. Esta não é uma exportação diretamente sincronizável pela integração Git do Fabric. Gere os metadados de plataforma no ambiente de destino, se necessário.
- O agendamento exportado foi movido para `docs/pipeline_schedule.example.json` e desativado. O histórico de execução é mostrado por uma captura recortada, não por um log bruto de execução.
- Os arquivos dos Dias 04 e 05 voltaram aos nomes originais (sem o sufixo de download duplicado do Windows). Os bytes dos CSVs foram preservados. Verifique o direito de publicar quaisquer dados de origem antes de tornar o repositório público; a demonstração contém identificadores de pedidos, clientes e produtos e transações que parecem simuladas, mas não foi fornecida comprovação independente de procedência.
- As capturas fornecidas dos relatórios e do monitor de pipeline foram recortadas para excluir URLs do navegador e informações de conta e workspace. A tabela da página Pipeline Monitoring possui uma barra de rolagem, como no relatório original.
- Os recursos de tema exportados do relatório foram mantidos para preservar a definição; incluem o tema padrão da plataforma. Nenhuma licença do repositório foi escolhida em nome do autor.

Os dados originais e os recursos de nuvem não foram modificados durante a preparação do pacote. Trata-se de um pacote estático de portfólio; credenciais de produção, capacidade, configuração do tenant e autorização no Fabric não estão incluídas. Antes de publicar, inspecione os arquivos e capturas e confirme que possui autorização para distribuir os dados e recursos exportados.
