# Aplicação de Grafo do Conhecimento com LLM: Um Experimento com Currículos Lattes de Pesquisadores

Artefato do Trabalho de Conclusão de Curso de **Filipe Neves Silva**, orientado pelo
**Prof. Dr. Eduardo Manuel de Freitas Jorge**, no curso de Bacharelado em Sistemas de
Informação do Departamento de Ciências Exatas e da Terra, Campus I, da **Universidade do
Estado da Bahia (UNEB)**, Salvador, 2026.

**Visualizador online:** <https://fnevs.github.io/lattes-graphrag/>

O pipeline transforma currículos Lattes em XML em texto, monta um grafo do conhecimento com
o [GraphRAG](https://github.com/microsoft/graphrag) 3.1.0 (Microsoft Research) e modelos do
Azure OpenAI Service, valida o grafo e as respostas contra o próprio XML e publica o
resultado num visualizador web.

## Resumo

A Plataforma Lattes, mantida pelo Conselho Nacional de Desenvolvimento Científico e
Tecnológico, é o principal repositório de currículos acadêmicos do Brasil. Os dados são
disponibilizados em formato XML semiestruturado, organizado em blocos como dados gerais,
produção bibliográfica e produção técnica, porém pouco adequado a buscas relacionais e a
análises transversais sobre redes de colaboração, mapeamento de áreas de pesquisa e perfis
complementares de pesquisadores. Este trabalho teve como objetivo conceber um artefato
computacional baseado em grafo do conhecimento e modelo de linguagem de grande escala para
consulta semântica de informações extraídas de Currículos Lattes em XML. A pesquisa seguiu a
metodologia *Design Science Research* e utilizou o framework GraphRAG, com modelos do Azure
OpenAI Service. O pipeline foi refinado em versões sucessivas, com a alteração de um fator por
vez, e expandido para oito currículos de um mesmo grupo de pesquisa, gerando um grafo com
8.664 entidades e 18.746 relações, explorado por meio de uma página web de visualização. Como
o texto indexado foi gerado do XML de forma determinística, o próprio XML serviu de gabarito:
o grafo inteiro e as respostas a 19 perguntas foram validados automaticamente contra ele, com
um modelo de linguagem avaliador como verificação complementar. A reescrita do
pré-processamento para um registro do currículo por linha foi a alteração de maior impacto, e
no grafo dos oito currículos 96,9% das relações verificáveis estão suportadas pela fonte. Nas
perguntas sobre um pesquisador, 49 dos 56 itens citados pelo modelo sem contexto não existiam
nos currículos, contra 2 dos 166 itens citados com o GraphRAG. A principal limitação é a
fragmentação de nomes, que motiva uma etapa de resolução de entidades como trabalho futuro.

*(Resumo da monografia, adaptado.)*

## Arquitetura

```mermaid
flowchart LR
    azure["<b>Azure OpenAI Service</b><br/>gpt-4.1-mini (extração e respostas)<br/>text-embedding-3-small"]
    fonte["<b>1. Fonte de dados</b><br/>Currículos Lattes em XML"]
    pre["<b>2. Pré-processamento</b><br/>um registro do Lattes por linha,<br/>normalização NFC"]
    motor["<b>3. Motor GraphRAG</b><br/>Indexação: chunks, entidades, relações,<br/>comunidades, relatórios, embeddings<br/>Consulta: local, global, basic"]
    vis["<b>4. Visualização</b><br/>Parquet → JSON → página web"]
    art["Artefatos: Parquet e índice vetorial LanceDB"]
    usuario["Usuário: perguntas<br/>em linguagem natural"]
    val["<b>Validação</b>: grafo e respostas<br/>contra os XMLs; avaliador gpt-4.1"]

    fonte --> pre --> motor --> vis
    azure <--> motor
    motor --> art
    art --> vis
    usuario <--> art
    art --> val
    fonte -. gabarito .-> val
```

A mesma figura da monografia está em [`docs/diagramas/arquitetura.png`](docs/diagramas/arquitetura.png)
(fonte Mermaid: [`arquitetura.mmd`](docs/diagramas/arquitetura.mmd)).

## Estrutura do repositório

```
lattes-graphrag/
├── scripts/
│   ├── extract_lattes_text.py     # pré-processamento: XML do Lattes → texto, um registro por linha (NFC)
│   ├── ajustar_prompts.py         # gera os prompts de indexação adaptados ao Lattes (9 tipos de entidade)
│   ├── consultar.py               # consulta uma versão congelada em runs/<versão> (graphrag query)
│   ├── consultas_grafo.sql        # consultas SQL prontas sobre os Parquet (DuckDB)
│   ├── explorar_grafo.py          # roda as consultas SQL acima, ou abre a interface web do DuckDB
│   ├── metricas_grafo.py          # métricas estruturais do grafo (graus, Leiden, comunidades)
│   ├── figura_ego.py              # figuras de vizinhança (ego-rede) de um pesquisador
│   ├── exportar_site.py           # Parquet de cada versão → JSON do visualizador (site/dados/)
│   ├── exportar_consultas_site.py # respostas da validação → aba Consultas do visualizador
│   ├── privacidade.py             # filtro aplicado a todo texto publicado (nascimento, e-mails)
│   └── validacao/
│       ├── gabarito.py            # registros, itens e catálogo de pessoas a partir do XML
│       ├── normalizacao.py        # chaves de comparação e regra de compatibilidade de nomes
│       ├── alinhamento.py         # alinha cada entidade do grafo aos registros do XML
│       ├── metricas.py            # camada 1: proveniência, precisão, cobertura, tipos, fragmentação
│       ├── validar_grafo.py       # camada 1: executa a validação de todas as versões
│       ├── perguntas.py           # camada 2: moldes das 19 perguntas, com resposta tirada do XML
│       ├── gerar_perguntas.py     # camada 2: grava o conjunto de perguntas
│       ├── executar_consultas.py  # camada 2: respostas por basic, local, global e sem contexto
│       ├── bm25.py                # camada 2: baseline lexical BM25 sobre os mesmos trechos
│       ├── avaliar_consultas.py   # camada 2: conferência determinística contra o XML
│       ├── juiz_consultas.py      # camada 2: avaliador gpt-4.1 (Likert e par a par)
│       ├── concordancia.py        # camada 2: concordância entre avaliação humana e avaliador
│       ├── medir_custo.py         # tokens consumidos numa janela de horário (métricas da Azure)
│       └── testes/                # testes de unidade (casos construídos) e de regressão (dados reais)
├── prompts/                       # prompts do GraphRAG; prompts/lattes/ tem os adaptados ao Lattes
├── settings.yaml                  # configuração do GraphRAG 3.1.0 usada no experimento
├── site/                          # visualizador (HTML, CSS, JS e sigma.js) e dados exportados
├── docs/
│   ├── REGISTRO-EXECUCAO-TCC2.md  # diário técnico do TCC2: versões, resultados e armadilhas
│   ├── PLANO-VALIDACAO-TCC2.md    # fundamentação da validação automática e fontes consultadas
│   ├── SITE-VISUALIZADOR.md       # arquitetura e decisões do visualizador
│   ├── diagramas/                 # arquitetura, fluxo da validação e ego-redes
│   └── historico/                 # notas e scripts de fases anteriores
├── input_xml/                     # (local) XMLs do Lattes — não versionado
├── input/                         # (local) textos gerados pelo pré-processamento — não versionado
└── runs/                          # (local) cada versão congelada do experimento — não versionado
```

## Como reproduzir

### Requisitos

- Python 3.12 e um recurso do Azure OpenAI Service com os deployments `gpt-4.1-mini`
  (extração e respostas), `text-embedding-3-small` e, para o avaliador, `gpt-4.1`;
- os XMLs dos currículos, exportados da Plataforma Lattes.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env     # e preencha GRAPHRAG_API_KEY
```

O endereço do recurso e os nomes dos deployments ficam no `settings.yaml`; ajuste-os ao seu
recurso. Os comandos abaixo estão em PowerShell, o ambiente em que o experimento foi feito.

### Ordem de execução

Os passos marcados com **(Azure)** chamam o modelo e geram custo; os demais só leem arquivos.

1. **Pré-processamento.** Coloque os XMLs em `input_xml/` e gere um texto por currículo:
   ```powershell
   .venv\Scripts\python.exe scripts\extract_lattes_text.py --input-dir input_xml --output-dir input --nomear-por-titular
   ```
2. **Prompts (opcional).** Os prompts usados estão em `prompts/lattes/`. Para gerá-los de novo
   **(Azure)**: `.venv\Scripts\python.exe scripts\ajustar_prompts.py`. Revise os exemplos
   gerados antes de indexar.
3. **Indexação (Azure).**
   ```powershell
   .venv\Scripts\python.exe -m graphrag index --root .
   ```
4. **Congelar a versão.** Mova `output/` e `logs/` para `runs/<versão>/`, copie `input/` e o
   `settings.yaml` e grave um `MANIFEST.json` com modelo, versão do GraphRAG, currículos e
   custo. Os scripts de validação e de exportação leem as versões de `runs/`.
5. **Consultas (Azure).**
   ```powershell
   .venv\Scripts\python.exe scripts\consultar.py runs\v2-npai\output --method local --no-streaming "Quais softwares ... registrou?"
   ```
6. **Validação, camada 1** (sem custo; cerca de 25 s para as seis versões):
   ```powershell
   .venv\Scripts\python.exe scripts\validacao\validar_grafo.py
   .venv\Scripts\python.exe -m unittest discover -s scripts\validacao\testes -v
   ```
7. **Validação, camada 2.**
   ```powershell
   .venv\Scripts\python.exe scripts\validacao\gerar_perguntas.py runs\v2-npai          # sem custo
   .venv\Scripts\python.exe scripts\validacao\executar_consultas.py runs\v2-npai       # (Azure)
   .venv\Scripts\python.exe scripts\validacao\avaliar_consultas.py runs\v2-npai        # sem custo
   .venv\Scripts\python.exe scripts\validacao\juiz_consultas.py runs\v2-npai --juiz gpt-4.1   # (Azure)
   .venv\Scripts\python.exe scripts\validacao\concordancia.py runs\v2-npai             # sem custo
   ```
   A baseline BM25 (`bm25.py`) usa o mesmo modelo para escrever as respostas **(Azure)**. A
   concordância lê uma planilha com a avaliação humana, preenchida à parte.
8. **Exportar e servir o visualizador** (sem custo):
   ```powershell
   .venv\Scripts\python.exe scripts\exportar_site.py
   .venv\Scripts\python.exe scripts\exportar_consultas_site.py runs\v2-npai
   .venv\Scripts\python.exe -m http.server 8777 --directory site
   ```
   e abra <http://localhost:8777>.

## Como a validação funciona

```mermaid
flowchart TB
    xml["<b>XMLs do Lattes</b><br/>(gabarito)"]
    grafo["<b>Grafo do GraphRAG</b><br/>(cada versão)"]
    subgraph c1["Camada 1: o grafo contra o XML"]
        direction LR
        g1["Montar o gabarito: registros<br/>do XML e catálogo de pessoas"] --> g2["Alinhar cada entidade<br/>aos registros do XML"] --> g3["Medir: proveniência, tipos,<br/>fragmentação, precisão e cobertura"]
    end
    subgraph c2["Camada 2: as respostas às consultas"]
        direction LR
        p1["Gerar 19 perguntas<br/>com resposta tirada do XML"] --> p2["Responder com basic, local,<br/>global, BM25 e sem contexto"] --> p3["Avaliar contra o gabarito<br/>e pelo avaliador gpt-4.1"]
    end
    xml --> g1
    grafo --> g2
    g1 --> p1
```

O texto que o GraphRAG leu foi gerado do XML de forma determinística, então o XML serve de
gabarito para o grafo inteiro, sem amostragem.

- **Camada 1 (o grafo).** Cada entidade é alinhada aos registros do XML (produções, projetos,
  orientações, bancas, eventos, vínculos). Pessoas são alinhadas pelo identificador do CNPq,
  pelas formas de citação declaradas e por uma regra de compatibilidade de nomes
  (`normalizacao.py`). Uma relação é **suportada** quando as duas extremidades pertencem ao
  mesmo registro, **não suportada** quando pertencem a registros diferentes e **não
  verificável** quando alguma não encontra correspondência. A camada mede ainda se cada
  entidade aparece no trecho de origem (proveniência), o tipo correto, os registros que
  viraram entidade e a fragmentação de nomes, em quatro limiares de semelhança.
- **Camada 2 (as respostas).** As 19 perguntas seguem as quatro classes do BenchmarkQED
  (Microsoft Research): 8 de dado local, 3 de atividade local, 4 de dado global e 4 de
  atividade global. As respostas objetivas são conferidas item a item contra o XML (correto,
  parcial, alucinado); o avaliador `gpt-4.1`, diferente do gerador, dá notas de 1 a 5 em
  relevância, acurácia, completude e legibilidade e compara os métodos par a par. Uma amostra
  de 20 respostas foi avaliada às cegas pelo autor, para medir a concordância com o avaliador.

Detalhes: monografia, Seções 4.2 e 5.10, e [`docs/PLANO-VALIDACAO-TCC2.md`](docs/PLANO-VALIDACAO-TCC2.md).

## Principais resultados

Fonte: monografia, Capítulo 6. Os números medem o desempenho do pipeline (modelo de extração,
alinhamento automático e métodos de busca), não a produção dos pesquisadores.

**Evolução entre as versões** (camada 1, limiar 90; Tabela 2):

| versão (pasta em `runs/`) | o que mudou | entidades | relações | proveniência | precisão | cobertura | F1 |
|---|---|---|---|---|---|---|---|
| V0 (`v0-tcc1`) | artefato preliminar do TCC1 | 1.368 | 1.403 | 93,2% | 0,545 | 0,085 | 0,147 |
| V1-base (`v1-base-nfkc`) | modelo `gpt-4.1-mini` | 1.501 | 1.890 | 96,9% | 0,790 | 0,187 | 0,303 |
| V1-NFC (`v1-nfc`) | normalização NFC | 1.501 | 1.906 | 97,5% | 0,737 | 0,151 | 0,250 |
| V1-domínio (`v1-tuned`) | prompts do domínio Lattes | 1.583 | 1.389 | 99,4% | 0,837 | 0,366 | 0,510 |
| V1-registro (`v1-formatoE`) | um registro por linha | 1.422 | 2.719 | 96,8% | 0,955 | 0,763 | 0,849 |
| V2 (`v2-npai`) | oito currículos | 8.664 | 18.746 | 98,5% | 0,969 | 0,602 | 0,743 |

- **O grafo preserva as relações da fonte:** no V2, 96,9% das relações verificáveis são
  suportadas pelo XML, e a precisão varia menos de 1,5 ponto percentual entre os limiares
  (Tabela 3). A cobertura é alta nas ligações de pessoas com publicações, softwares e
  orientações e baixa nas ligações com palavras-chave e áreas.
- **A recuperação reduz as alucinações:** sem contexto, 49 dos 56 itens citados pelo modelo
  não existem nos currículos; com os métodos do GraphRAG, 2 de 166 (Tabela 7). Nas perguntas
  sobre um pesquisador, o F1 foi 0,731 no basic, 0,680 no BM25 e 0,443 no local.
- **A busca global responde melhor sobre o grupo:** ela cita 67,5% das informações esperadas
  segundo o XML, contra 38,3% (local) e 34,2% (basic), e vence todas as comparações de
  abrangência e diversidade feitas pelo avaliador (Tabelas 8 e 10).
- **Concordância com a avaliação humana:** moderada na acurácia e na completude (kappa
  ponderado de 0,49 e 0,42) e leve na relevância (0,19), em 20 respostas (Tabela 11).

### Limitações

- O alinhamento automático pode errar; a precisão é estável entre os limiares, a cobertura
  não.
- "Correto" significa "está no XML": inferências verdadeiras que o XML não estrutura contam
  como não verificáveis ou não suportadas, então a precisão medida é conservadora.
- O avaliador é um modelo de linguagem da mesma família do gerador; as métricas
  determinísticas são a âncora da avaliação.
- A **fragmentação de nomes** (abreviações e inversões tratadas como pessoas diferentes)
  reduz a cobertura e distorce as contagens de colaboração; o pipeline ainda não tem uma
  etapa de resolução de entidades.
- O grafo não identifica quem são os titulares, então perguntas sobre "o grupo" dependem de
  informação que ele não tem.
- O experimento é pequeno: oito currículos de um grupo e 19 perguntas.

## Dados

- **Origem.** Oito currículos públicos da Plataforma Lattes (CNPq), de pesquisadores ligados ao
  Núcleo de Pesquisa Aplicada e Inovação (NPAI). O artefato preliminar e as versões V1 usaram
  um desses currículos, numa atualização anterior (junho de 2025).
- **O que é publicado.** O código, os prompts (os de `prompts/lattes/` usam apenas exemplos
  inventados) e, em `site/dados/`, o grafo, os relatórios de comunidade e as respostas
  avaliadas, exportados em JSON para o visualizador. Todo texto exportado passa por
  `scripts/privacidade.py`, que remove frases sobre nascimento e nacionalidade e troca
  endereços de e-mail por um marcador.
- **O que não é publicado, e por quê.** Os XMLs (`input_xml/`, `lattesNAPI/`), os textos
  gerados (`input/`), as versões completas (`runs/`), dumps de banco e o `.env`. O XML do
  Lattes traz campos que não aparecem no currículo público (como data e local de nascimento),
  e o `.env` guarda a chave da Azure.
- **Natureza dos dados publicados.** O grafo e as respostas foram gerados automaticamente por
  um modelo de linguagem e **podem conter erros do processo**: os erros são do pipeline, não
  dos pesquisadores. O currículo oficial de cada pesquisador é o da Plataforma Lattes.
  Pedidos de correção ou remoção:
  [abra uma issue](https://github.com/FNevs/lattes-graphrag/issues/new?title=Pedido%20de%20corre%C3%A7%C3%A3o%20ou%20remo%C3%A7%C3%A3o).

## Como citar

Os metadados estão em [`CITATION.cff`](CITATION.cff) (o GitHub mostra o botão "Cite this
repository"). Em ABNT:

> SILVA, Filipe Neves. **lattes-graphrag**: artefato do trabalho "Aplicação de Grafo do
> Conhecimento com LLM: Um Experimento com Currículos Lattes de Pesquisadores". Salvador:
> Universidade do Estado da Bahia, 2026. Disponível em:
> https://github.com/FNevs/lattes-graphrag. Visualizador disponível em:
> https://fnevs.github.io/lattes-graphrag/.

## Licença

- Código: [MIT](LICENSE).
- Documentação, diagramas e dados exportados (`docs/`, `site/dados/`): [CC BY 4.0](LICENSE-CC-BY-4.0.md).

Os currículos originais pertencem aos seus titulares e estão na Plataforma Lattes; as
licenças acima cobrem apenas o que foi produzido neste trabalho.
