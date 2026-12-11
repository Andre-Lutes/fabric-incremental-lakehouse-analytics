# Guia de reprodução

[English](reproduction.md) | **Português (Brasil)**

## 1. Preparar o Fabric

Crie um workspace dedicado, associado a uma capacidade habilitada para Fabric, e um Lakehouse com esquemas habilitados chamado `lh_incremental_sales`. No Lakehouse, crie os esquemas `bronze`, `silver` e `gold` e carregue os cinco CSVs em `Files/raw` sem alterar nomes nem conteúdo. Não reutilize um Lakehouse de produção: as tabelas Silver e Gold são sobrescritas pelo notebook.

Importe `notebooks/nb_incremental_sales_pipeline_v2.ipynb`, vincule o Lakehouse como Lakehouse padrão e configure `expected_lakehouse_id` e `expected_workspace_id` na primeira célula de código com os UUIDs reais do item e do workspace. Preserve a verificação do destino. Execute todas as células utilizando o runtime PySpark do Fabric. Confira as asserções finais e a saída.

Para um teste em etapas, comece com os Dias 01–03, execute o notebook, adicione o Dia 04 e execute novamente; depois adicione o Dia 05 e repita. Não modifique os arquivos anteriores. Execute novamente sem arquivos novos para confirmar que a Bronze não cresce. Os totais finais da amostra estão no [README](../README.pt-BR.md). O teste da amostra também pode ser executado localmente; ele não simula escritas Spark ou Delta.

## 2. Orquestrar

Crie um pipeline do Data Factory e adicione uma atividade Notebook vinculada ao notebook PySpark importado. Use `pipelines/pl_incremental_sales/pipeline-content.json` como referência de configuração; substitua `YOUR_PIPELINE_NOTEBOOK_ID` e `YOUR_WORKSPACE_ID` se estiver usando a API de definições. O timeout da atividade era de 30 minutos, sem novas tentativas. Valide e execute manualmente o pipeline antes de habilitar um agendamento. `pipeline_schedule.example.json` registra o agendamento original diário às 08h00 de Brasília (9–11 de dezembro de 2026), intencionalmente desativado; altere as datas e habilite somente se desejar. Confira os resultados no Fabric Monitor. Encerre sessões interativas ociosas ao terminar.

## 3. Modelo semântico

Crie um modelo semântico Direct Lake chamado `sm_incremental_sales` com `silver.incremental_sales`, `gold.data_quality_summary` e `gold.ingestion_control`. Os três arquivos de tabela TMDL incluem todas as 19 medidas e seus formatos. O `expressions.tmdl` da definição exportada contém a fonte de dados OneLake; substitua `YOUR_WORKSPACE_ID` e `YOUR_LAKEHOUSE_ID` pelos IDs do ambiente de destino antes de utilizar a definição. Como alternativa, recrie as medidas no editor do modelo a partir dos arquivos TMDL. Não são necessários relacionamentos entre as três tabelas para as páginas implementadas.

## 4. Relatório

Há duas opções; escolha uma:

- **Definição de referência:** `powerbi/rpt_incremental_sales_final/` contém a definição PBIR exportada e seus recursos. Configure `YOUR_WORKSPACE_NAME` e `YOUR_SEMANTIC_MODEL_ID` em `definition.pbir` para o novo workspace e modelo semântico. Use a API de definição de relatórios do Fabric compatível para empacotar e implantar as partes. Esta pasta não é um PBIX nem um projeto PBIP completo do Power BI Desktop.
- **Notebook de implantação:** crie um relatório inicial `rpt_incremental_sales` baseado no modelo semântico, importe `powerbi/fabric_analytics_theme.json` e salve. Importe `notebooks/nb_deploy_incremental_sales_report.ipynb`, configure `WORKSPACE`, `SOURCE_REPORT` e `MODEL` com seus próprios UUIDs e execute todas as células. O notebook lê o tema do relatório original e constrói um `rpt_incremental_sales_final` separado. Não sobrescreve um relatório final existente. Confira as três páginas e seus valores.

O notebook usa o token do usuário autenticado no Fabric em memória; não cole credenciais no notebook. A criação de itens e a recuperação de definições exigem permissões adequadas. As referências oficiais estão vinculadas no notebook de implantação.

## 5. Backup opcional

`notebooks/nb_export_fabric_definitions.ipynb` exporta o pipeline, o relatório final e o modelo semântico para um ZIP em `Files/exports`. Configure `WORKSPACE_ID` e `LAKEHOUSE_ID` com seus próprios IDs. Mantenha as exportações privadas até que sejam inspecionadas. Não envie tokens, detalhes privados de conexão, logs de runtime ou backups brutos ao GitHub.

## 6. Validar

Execute as consultas somente leitura em `sql/validation.sql` pelo ponto de extremidade de análise SQL do Lakehouse, depois que as tabelas estiverem sincronizadas. Compare os valores do Power BI com os resultados esperados. Caso habilite o agendamento, confira uma execução agendada no Fabric Monitor. Este repositório é uma referência portátil com etapas manuais de vinculação, não uma implantação automatizada validada entre workspaces.
