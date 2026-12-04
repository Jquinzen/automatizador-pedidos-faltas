# Automatizador de Pedidos e Faltas

Sistema desenvolvido em Python para organizar pedidos recebidos em texto, identificar clientes e produtos, agrupar quantidades e enviar os resultados para uma planilha do Google Sheets.

O projeto também possui uma fila de processamento automático, que verifica periodicamente os pedidos pendentes.

## Problema

Pedidos e faltas recebidos por mensagens precisam ser organizados manualmente. Esse processo pode consumir tempo e dificultar a conferência das quantidades solicitadas.

O sistema busca facilitar essa rotina, transformando textos em dados estruturados e organizados.

## Funcionalidades

- Recebimento de pedidos por meio de um painel web.
- Identificação de clientes, códigos de produtos e quantidades.
- Identificação de preços quando informados no final da descrição.
- Agrupamento de produtos pelo código.
- Exibição dos pedidos separados por cliente.
- Identificação de linhas que não puderam ser interpretadas.
- Integração com Google Sheets.
- Histórico de processamentos em arquivo JSON.
- Fila de pedidos com controle de status.
- Processamento automático por verificação periódica da fila.
- Tratamento de erros e validação dos dados.
- Testes automatizados com pytest.

**Observação:** os pedidos recebidos por WhatsApp são copiados e colados manualmente no painel. O projeto não possui integração direta com o WhatsApp.

## Tecnologias utilizadas

- Python
- Flask
- HTML e CSS
- Google Sheets API
- gspread
- Google Auth
- python-dotenv
- JSON
- pytest

## Arquitetura e funcionamento

O projeto possui dois modos de processamento:

1. **Manual:** o usuário envia os pedidos pelo painel web e o sistema processa e envia os resultados ao Google Sheets.
2. **Automático:** o usuário adiciona os pedidos à fila pelo painel. Um processo separado verifica a fila a cada 30 segundos e processa os pedidos pendentes.

### Fluxo do sistema

```mermaid
flowchart TD
    A[Pedidos recebidos em texto] --> B[Painel Flask]
    B --> C{Modo de processamento}
    C -->|Manual| D[Processador de pedidos]
    C -->|Automático| E[Fila JSON]
    E --> F[Agendador verifica a fila]
    F --> D
    D --> G[Validação e agrupamento]
    G --> H[Google Sheets]
    G --> I[Histórico JSON]
    F --> J[Atualização do status]
```

## Estrutura do projeto

```text
automatizador de pedidos-faltas/
│
├── painel.py
├── processador.py
├── integracao_planilha.py
├── historico.py
├── fila.py
├── agendador.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── templates/
│   └── index.html
│
├── static/
│   └── estilo.css
│
└── tests/
    ├── test_processador.py
    ├── test_historico.py
    ├── test_fila.py
    └── test_integracao_planilha.py
```

## Pré-requisitos

- Python 3.10 ou superior.
- Conta Google.
- Projeto configurado no Google Cloud.
- Google Sheets API habilitada.
- Conta de serviço com acesso à planilha utilizada.

## Instalação

Clone o repositório:

```bash
git clone https://github.com/Jquinzen/automatizador-pedidos-faltas.git
```

Entre na pasta:

```bash
cd automatizador-pedidos-faltas
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Configuração do Google Sheets

1. Acesse o Google Cloud Console.
2. Crie ou selecione um projeto.
3. Habilite a Google Sheets API.
4. Crie uma conta de serviço e gere uma chave JSON.
5. Salve o arquivo de credenciais na pasta principal do projeto com o nome `credenciais.json`.
6. Compartilhe a planilha com o e-mail da conta de serviço, concedendo permissão de editor.

Crie um arquivo `.env` na raiz do projeto com as seguintes configurações:

```env
ID_PLANILHA=seu_id_da_planilha
ARQUIVO_CREDENCIAIS=credenciais.json
```

O ID da planilha pode ser encontrado na URL do Google Sheets.

**Segurança:** nunca publique o arquivo `.env` ou `credenciais.json` no GitHub.

## Como executar

### Painel manual

Na primeira janela do terminal, execute:

```bash
python painel.py
```

Abra no navegador:

```text
http://127.0.0.1:5000
```

Cole os pedidos no campo de texto e clique em **Processar pedidos**.

### Processamento automático

Mantenha o painel em execução e abra uma segunda janela do terminal, na mesma pasta do projeto.

Ative o ambiente virtual, caso esteja utilizando um:

```bash
venv\Scripts\activate
```

Inicie o agendador:

```bash
python agendador.py
```

No painel, cole os pedidos e clique em **Adicionar à fila automática**.

O agendador verificará a fila a cada 30 segundos e tentará processar os pedidos pendentes.

Para que o processamento automático continue funcionando, o computador e o terminal do agendador precisam permanecer ligados.

Pedidos com erro ficam registrados com o status correspondente e não são reenviados automaticamente. Pedidos interrompidos durante o estado de processamento podem voltar à fila quando o agendador for reiniciado.

## Exemplo de entrada

```text
120096 Ligiane
2 cx 70137 Panceta temperada

83350 Econômico
3 cx 126 Banha
5 cx 59 Espinhaço 3,90
```

O sistema identifica os clientes, organiza os produtos e soma as quantidades.

## Demonstração do sistema

As imagens abaixo apresentam as principais etapas de utilização e funcionamento do automatizador.

### 1. Painel inicial

Interface web utilizada para inserir os pedidos e escolher entre o processamento manual e o envio para a fila automática.

![Painel inicial](img/painel.png)

### 2. Pedido adicionado à fila automática

Após adicionar os pedidos à fila, o painel apresenta uma mensagem de confirmação com o identificador único do processamento.

![Pedido na fila](img/painelc.png)

### 3. Processamento automático

O agendador executa a verificação periódica da fila. O identificador exibido no terminal permite conferir que ele está processando o mesmo pedido adicionado pelo painel.

![Agendador em execução](img/vscodeagendador.png)

### 4. Resultado do processamento

O painel apresenta os clientes identificados, os produtos organizados e as quantidades totais.

![Resultado do processamento](img/resultado.png)

### 5. Integração com Google Sheets

Os produtos processados são enviados e organizados automaticamente na planilha do Google Sheets.

![Dados no Google Sheets](img/excel.png)

### 6. Histórico de processamentos

O sistema mantém registros dos processamentos realizados, permitindo consultar as informações anteriores.

![Histórico de processamentos](img/hist.png)

### 7. Testes automatizados

Os testes automatizados verificam o funcionamento do processamento, histórico, fila e integração com o Google Sheets.

![Resultado dos testes](img/test.png)

## Testes automatizados

Os testes são executados com pytest.

Para executar todos os testes:

```bash
python -m pytest tests -v
```

Os testes cobrem:

- Identificação e agrupamento de produtos.
- Validação de entradas.
- Salvamento e leitura do histórico JSON.
- Inclusão e atualização de pedidos na fila.
- Validação de dados para o Google Sheets.
- Simulação do envio de dados à planilha.

Os testes de integração utilizam uma planilha simulada e não substituem uma verificação de conexão com uma planilha real.

## Tratamento de erros

O sistema possui validações para entradas vazias, dados inválidos, arquivos JSON corrompidos, ausência de configurações e falhas na integração com o Google Sheets.

Os registros da fila e do histórico são armazenados em arquivos JSON locais.

## Melhorias futuras

- Integração com outras fontes de recebimento de pedidos.
- Consulta e reprocessamento de pedidos com erro pelo painel.
- Melhorias visuais e relatórios com indicadores de pedidos e faltas.



## Autor

**Juan Pablo**

Projeto acadêmico desenvolvido para a disciplina **Automação e Programabilidade em Redes** , do curso de Análise e Desenvolvimento de Sistemas – UniSenac.