# trabalho_final_poweb2
 
# API da Academia

API RESTful para gestão de uma academia de ginástica (membros, treinos e
check-ins), desenvolvida para o Trabalho Final de Programação para a Web II
(UFPI, CSHNB, Bacharelado em Sistemas de Informação).

**Stack:** Python, FastAPI e Uvicorn. Banco de dados e demais componentes
serão documentados conforme forem implementados.

## Como executar (Docker Compose)

Pré-requisitos: Docker e Docker Compose.

```bash
# 1. Entrar na pasta da API
cd academia-api

# 2. Criar o arquivo de configuração a partir do modelo
cp .env.example .env
```

Abra o `.env` e troque os valores `troque_...` por senhas e por uma chave
secreta de sua escolha (nunca versione esse arquivo). Para gerar a chave:
`python3 -c "import secrets; print(secrets.token_urlsafe(48))"`.

```bash
# 3. Subir tudo: banco, cache, migrações, 2 instâncias da API e o balanceador
docker compose up -d --build

# 4. Conferir (a "migracoes" deve aparecer como Exited (0), e o resto como Up)
docker compose ps -a
```

A API fica disponível, pelo balanceador Nginx, em:

- Documentação interativa: http://127.0.0.1:8080/docs
- Verificação de saúde: http://127.0.0.1:8080/saude

### Criar o primeiro treinador e o primeiro admin

O cadastro público cria apenas **membros**. Treinadores e admins são criados
por quem controla o servidor, com um script interativo (não existe rota pública
para isso, de propósito):

```bash
docker compose exec api_1 python criar_usuario_interno.py
```

### Rotas

| Método | Rota | Quem pode |
|---|---|---|
| POST | `/auth/cadastro` | público (cria um membro) |
| POST | `/auth/login` | público |
| GET | `/auth/eu` | qualquer usuário logado |
| GET | `/treinos` e `/treinos/{id}` | qualquer usuário logado |
| POST | `/treinos` | trainer |
| POST | `/checkins` | member |
| GET | `/checkins/meus` | member |
| GET | `/checkins` | trainer e admin |
| GET | `/membros` | trainer e admin |
| GET | `/membros/eu` | member |

### Balanceamento de carga

O Nginx reparte os pedidos em rodízio entre `api_1` e `api_2`. Para ver qual
instância respondeu: `curl -i http://127.0.0.1:8080/saude` (cabeçalho
`X-Instancia`).

Para desligar tudo: `docker compose down` (use `-v` para apagar também os dados).
## Estrutura do projeto

```
academia-api/
├── app/
│   ├── main.py          # ponto de entrada da API
│   ├── routers/         # rotas (endpoints)
│   ├── models/          # tabelas do banco
│   ├── schemas/         # formato dos dados de entrada e saída
│   ├── services/        # regras de negócio
│   ├── middlewares/     # pipeline de middlewares
│   └── core/            # configurações, segurança e cache
├── migrations/          # versionamento do esquema do banco
└── docker-compose.yml   # execução com múltiplas instâncias
```

O diagrama do banco de dados está em `academia_api.mwb` (MySQL Workbench).

## Status

Parcial 2: banco de dados com migrações, hash seguro de senhas e cadastro de membro.
Veja o histórico completo em [CHANGELOG.MD](CHANGELOG.MD).

## Front-end

SPA estática (HTML, CSS e JavaScript puro) em `academia-api/frontend/`, servida
pelo mesmo Nginx da API: depois de `docker compose up -d --build`, abra
**http://127.0.0.1:8080/**. A API é acessada em `/api` (mesma origem, então não
precisa de CORS). Para trocar o endereço, edite `frontend/config.js`.

| Papel | Telas |
|---|---|
| member | Início (registrar presença), Treinos, Meus check-ins, Perfil |
| trainer | Treinos (com criação), Membros, Check-ins, Perfil |
| admin | Membros, Check-ins, Treinos (somente leitura), Perfil |
