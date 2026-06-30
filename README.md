# Sistema de Gestao para um Pequeno Coworking

API REST desenvolvida para o trabalho final da disciplina de Cloud Computing. O recurso central escolhido foi `reservas`, pois ele representa uma parte essencial da operacao de um coworking: controle de salas, clientes, horarios, status e valores.

## Tecnologias

- Python 3.12 ou superior
- Biblioteca padrao do Python para HTTP e testes
- Docker para execucao em container
- GitHub Actions para CI

## Estrutura do projeto

```text
.
├── api/
│   ├── app.py
│   ├── data/
│   │   └── reservas.json
│   └── tests/
│       └── test_api.py
├── .github/
│   └── workflows/
│       └── ci.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Rotas da API

| Metodo | Rota | Descricao |
| --- | --- | --- |
| GET | `/status` | Retorna nome, versao e status da API. |
| GET | `/reservas` | Retorna a lista de reservas simuladas do coworking. |
| GET | `/reservas/{id}` | Retorna uma reserva pelo identificador. |

As respostas seguem a estrutura:

```json
{
  "success": true,
  "message": "Mensagem da operacao",
  "data": {}
}
```

## Como executar sem container

Na raiz do projeto:

```bash
python3 -m api.app
```

A API ficara disponivel em:

```text
http://localhost:8000
```

Exemplos:

```bash
curl http://localhost:8000/status
curl http://localhost:8000/reservas
curl http://localhost:8000/reservas/1
```

## Como executar os testes

```bash
python3 -m unittest discover -s api/tests -p "test_*.py"
```

Os testes implementados verificam:

- retorno HTTP 200 em `GET /reservas`;
- estrutura JSON padronizada;
- campos obrigatorios de uma reserva;
- retorno HTTP 404 para reserva inexistente;
- saude da aplicacao em `GET /status`;
- existencia de pelo menos 10 registros simulados.

O teste autoral escolhido foi `test_status_retorna_saude_da_aplicacao`, porque uma rota de saude e importante em ambientes de nuvem e pipelines CI/CD. Ela permite verificar rapidamente se a API esta online e com versao esperada.

## Como executar com Docker

Criar a imagem:

```bash
docker build -t coworking-api .
```

Executar o container:

```bash
docker run --rm -p 8000:8000 coworking-api
```

Depois, acessar:

```text
http://localhost:8000/status
```

## Pipeline CI

O workflow esta em `.github/workflows/ci.yml` e executa automaticamente a cada `push` ou `pull_request`.

Etapas configuradas:

- checkout do codigo;
- configuracao do Python;
- instalacao de dependencias documentadas em `requirements.txt`;
- verificacao de sintaxe com `compileall`;
- execucao dos testes unitarios.

## Observacao sobre apoio de IA

Este projeto foi criado com apoio do Codex/ChatGPT a partir do pedido: "tenho esse trabalho para fazer, preciso apenas da parte pratica para meu tema de Sistema de Gestao para um Pequeno Coworking". No relatorio final, registre esse apoio e explique tecnicamente os arquivos gerados, principalmente `api/app.py`, `api/tests/test_api.py` e `.github/workflows/ci.yml`.

