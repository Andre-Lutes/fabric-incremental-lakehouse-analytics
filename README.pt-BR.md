# Microsoft Fabric — Pipeline incremental de vendas com Lakehouse

[English](README.md) | **Português (Brasil)**

**Projeto de portfólio de Engenharia de Dados e Business Intelligence de ponta a ponta**  
Microsoft Fabric · OneLake · PySpark · Delta Lake · Data Factory · SQL · Direct Lake · DAX · Power BI · REST API

Desenvolvido e executado no Microsoft Fabric em dezembro de 2026 como projeto independente de aprendizado prático, com implementação e validação assistidas por IA. O objetivo é demonstrar um fluxo incremental de dados de vendas, dos arquivos brutos até um relatório analítico de negócio, incluindo controles de qualidade, orquestração e verificações reproduzíveis.

## Arquitetura

![Arquitetura incremental do Lakehouse](images/architecture.png)

- **Bronze:** identifica dinamicamente os CSVs diários imutáveis, acrescenta somente arquivos novos e compara os dados anteriormente carregados com a origem, incluindo a multiplicidade de duplicatas. Rejeita arquivos históricos ausentes ou modificados antes da escrita.
- **Silver:** converte tipos de dados com segurança, aplica regras de qualidade de negócio, coloca registros inválidos em quarentena e mantém a versão válida mais recente de cada pedido com critérios determinísticos de desempate. Calcula vendas brutas, descontos arredondados e vendas líquidas.
- **Gold:** reconstrói as agregações de receita diária, receita por status de pagamento, resumo de qualidade e controle de ingestão por arquivo a partir dos dados validados.
- **Orquestração:** o Data Factory executa o notebook PySpark e o Fabric Monitor registra o status das execuções. Um agendamento diário foi testado com sucesso.
- **Analytics:** um modelo semântico Direct Lake combina o detalhe de vendas da Silver e duas tabelas de controle da Gold, com 19 medidas DAX. Um notebook usa a API REST do Fabric e JSON PBIR para implantar um relatório Power BI separado, com três páginas.

Somente a Bronze recebe acréscimos incrementais; Silver e Gold são reconstruídas a cada execução bem-sucedida. O desenho pressupõe arquivos de entrada imutáveis e um único processo escritor. Não se trata de CDC nem de streaming em tempo real.

## Resultados validados

| Indicador | Resultado |
|---|---:|
| Arquivos CSV de origem | 5 |
| Registros brutos | 317 |
| Registros válidos antes da deduplicação | 310 |
| Registros rejeitados | 7 |
| Registros removidos por deduplicação | 53 |
| Pedidos únicos finais | 257 |
| Taxa de validade dos dados | 97,79% |
| Taxa de rejeição | 2,21% |
| Pagos / Pendentes / Cancelados | 116 / 72 / 69 |
| Taxa de pagamento | 45,14% |
| Vendas brutas (todos os status) | 1.184.835,24 |
| Desconto total (todos os status) | 91.515,84 |
| Vendas líquidas (todos os status) | 1.093.319,40 |
| Receita paga (vendas líquidas dos pedidos pagos) | 508.684,11 |
| Ticket médio dos pedidos pagos | 4.385,21 |

Os valores estão expressos nas unidades do conjunto de dados; os CSVs de origem não contêm um campo explícito de moeda. A taxa de validade mede a conformidade com as regras antes da deduplicação, não a exatidão global em relação a uma fonte do mundo real.

As contagens e os totais financeiros foram reproduzidos de forma independente com o teste Python incluído, que utiliza a biblioteca padrão. O notebook do Fabric também reconcilia os dados armazenados nas camadas Bronze, Silver e Gold e os resultados agrupados. As capturas abaixo mostram o relatório original em funcionamento, recortado para não expor detalhes da conta e do ambiente.

## Relatório Power BI

### Sales Overview — Visão geral de vendas

Desempenho comercial e financeiro, vendas líquidas diárias considerando todos os status de pagamento e distribuição de pedidos por status.

![Visão geral de vendas](images/sales-overview.png)

### Data Quality — Qualidade dos dados

Contagens de registros brutos, válidos, rejeitados, removidos por deduplicação e finais, com taxas de validade e rejeição.

![Qualidade dos dados](images/data-quality.png)

### Pipeline Monitoring — Monitoramento do pipeline

Contagens e horários de ingestão por arquivo. O histórico efetivo de execução está disponível separadamente no Fabric Monitor.

![Monitoramento do pipeline](images/pipeline-monitoring.png)

### Evidência de execução

![Execuções bem-sucedidas no Fabric Monitor](images/pipeline-run-history.png)

O ambiente original registrou uma execução agendada bem-sucedida em 10 de dezembro de 2026 às 08h00, horário de Brasília. Trata-se de uma demonstração, não de uma afirmação sobre disponibilidade em produção ou SLA.

## Estrutura do repositório

```text
data/raw/                  Cinco CSVs originais de demonstração
notebooks/                 Pipeline PySpark, implantação do relatório e exportação
pipelines/                 Template JSON do pipeline Data Factory
powerbi/                   Relatório PBIR, modelo semântico TMDL e tema
sql/                       Consultas de validação somente leitura
tests/                     Validação independente da amostra (biblioteca padrão Python)
docs/                      Fonte da arquitetura, guia de reprodução e notas de validação
images/                    Arquitetura e evidências recortadas de execução e relatórios
```

## Reprodução

Para validar os dados localmente (Python 3.10+; sem credenciais de nuvem ou dependências de terceiros):

```bash
python tests/validate_sample.py
```

Para reproduzir o fluxo completo no Fabric, consulte o [guia de reprodução](docs/reproduction.pt-BR.md). É necessário um workspace com capacidade habilitada para Fabric, um Lakehouse com esquemas habilitados e permissões para criar itens e usar a API REST. Os notebooks e as definições exportadas contêm marcadores intencionais `YOUR_...`; são templates, não um pacote de implantação em um clique. O backup privado original deve permanecer fora do repositório público.

## Decisões de engenharia e limitações

- O identificador malformado `000001` (zero) do Dia 04 é explicitamente colocado em quarentena; o identificador válido `O00001` (letra O) é preservado e atualizado pelo Dia 05. É uma correção específica da origem, documentada, e não uma estratégia genérica de validação de identificadores.
- A deduplicação seleciona o registro válido mais recente usando `updated_at`, ordenação pelo dia do arquivo, nome do arquivo, hash do registro e horário de ingestão. Uma atualização não necessariamente aumenta a quantidade de pedidos únicos.
- Os valores financeiros são calculados com tipos decimais do Spark e arredondamento do desconto por pedido. O modelo exportado usa double em várias colunas de valores; um futuro trabalho de produção pode avaliar tipos decimais fixos no modelo.
- O relatório não possui dimensão de datas nem esquema estrela nesta versão. As tabelas de controle são separadas da tabela fato detalhada; suas medidas representam totais gerais de ingestão e qualidade, não o contexto dos filtros de vendas.
- Não são feitas afirmações de garantia de segurança, carga, concorrência, CI/CD ou recuperação de desastres em produção. Os artefatos sanitizados não foram reimplantados em um segundo ambiente Fabric.

Consulte as [notas de validação e publicação](docs/validation.pt-BR.md).

## Integração nativa com Git

O workspace original do Fabric também foi conectado a um repositório privado no GitHub (`main`, `fabric/`). A sincronização inicial em 10 de dezembro de 2026 realizou o commit de nove itens: uma definição de Lakehouse, quatro notebooks, um pipeline Data Factory, dois relatórios e um modelo semântico. A listagem de diretórios do GitHub confirmou o commit. Os dados do Lakehouse e o ponto de extremidade de análise SQL não são itens versionados separadamente nesse commit. Este pacote destinado ao portfólio é independente do repositório privado de sincronização; o histórico Git nativo não está incluído.
