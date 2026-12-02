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



## Mapa dos requisitos do enunciado

| Requisito do enunciado | Onde está no projeto |
|---|---|
| Pipeline de middlewares (ordem e responsabilidade documentadas) | seção "Pipeline de middlewares" abaixo; `app/main.py`, `app/middlewares/`, `app/core/dependencias.py`, `app/schemas/` |
| Tratamento de erros e design de respostas | seção "Tratamento de erros"; `app/core/erros.py` |
| Persistência com banco e migrações | seção "Persistência e migrações"; `app/models/`, `migrations/` |
| Segurança (5 ou mais requisitos do OWASP ASVS 5.0.0) | seção "Segurança"; `app/core/seguranca.py`, `app/core/dependencias.py` |
| Cache com justificativa e invalidação | seção "Cache"; `app/core/cache.py`, `app/services/treino_service.py` |
| Load balancing | seção "Balanceamento de carga"; `nginx.conf`, `docker-compose.yml` |
| Deploy | seção "Deploy"; `Dockerfile`, `Dockerfile.balanceador`, `docker-compose.yml` |

Observação: pelo balanceador (porta 8080), a API fica sob o prefixo `/api` (por exemplo, `POST /api/auth/login`), e a documentação interativa fica em `/docs`.

## Pipeline de middlewares

Ordem em que cada requisição é processada, e a responsabilidade de cada camada:

```
Requisição
   |
   v
[1] Logging (middleware)        gera o ID da requisição e mede o tempo
   |
   v
[2] Roteamento                  descobre qual rota atende (404 se não existe)
   |
   v
[3] Autenticação (token)        401
[4] Autorização (papel)         403
[5] Validação e sanitização     422
   |
   v
[6] Service (regras)            404, 409
   |
   v
[7] Resposta (response_model)   só os campos permitidos

Em qualquer ponto, uma falha cai em:
[8] Tratadores de erro          formato padrão, sem detalhes internos
```

| Etapa | Responsabilidade | Onde | Erro |
|---|---|---|---|
| Logging | Registra método, caminho, status, duração e IP; devolve o cabeçalho `X-Request-ID`. Não registra corpo, `Authorization` nem query string. | `app/middlewares/registro_de_requisicoes.py` | --- |
| Autenticação | Exige o token, confere assinatura e prazo e confirma que o usuário ainda existe. | `usuario_logado` em `app/core/dependencias.py` | 401 |
| Autorização | Confere se o papel do usuário (lido do banco) pode usar a rota. | `exigir_papel` em `app/core/dependencias.py` | 403 |
| Validação e sanitização | Tipos, tamanhos, valores permitidos, e-mail válido, data de nascimento no passado; remove espaços das pontas e normaliza o e-mail para minúsculas. | `app/schemas/` (Pydantic) | 422 |
| Regras de negócio | E-mail único, um check-in por dia, treinador e membro identificados pelo token, transações. | `app/services/` | 404, 409 |
| Resposta | Limita os campos que saem; o hash da senha nunca sai. | `response_model` nas rotas | --- |
| Tratamento de erros | Converte qualquer falha no formato padrão. | `app/core/erros.py` | 4xx e 500 |

## Tratamento de erros e design de respostas

Todos os erros seguem o mesmo formato:

```json
{"erro": {"codigo": 422, "mensagem": "Dados inválidos.",
          "campos": [{"campo": "senha", "mensagem": "String should have at least 8 characters"}]}}
```

| Código | Quando |
|---|---|
| 401 | sem token, token inválido, vencido ou de usuário que não existe mais |
| 403 | token válido, mas o papel não pode usar a rota |
| 404 | recurso não encontrado |
| 409 | conflito com o que já existe (e-mail repetido, check-in do dia já registrado) |
| 422 | dados inválidos (o erro informa o campo e o motivo, **sem** o valor enviado) |
| 500 | erro inesperado: o cliente recebe só "Erro interno do servidor." |

Decisões: o 422 padrão do FastAPI devolve o campo `input` com o valor enviado, o que ecoaria uma senha digitada, então o tratador foi reescrito. Nos erros inesperados, o *traceback* completo fica apenas no log do servidor, e o cliente não recebe *stack trace*, caminhos de arquivo nem nomes internos.

## Persistência e migrações

- **Banco:** MySQL 8.4 (relacional, porque as entidades têm relações claras).
- **Acesso:** SQLAlchemy (ORM). Todas as consultas são parametrizadas.
- **Migrações:** Alembic. A migração inicial (`1c0326606952_criar_tabelas_iniciais`) cria as tabelas a partir dos *models*, com função de aplicação (`upgrade`) e de reversão (`downgrade`). O serviço `migracoes` do Compose roda `alembic upgrade head` antes das APIs.
- **Tabelas:** `usuarios`, `membros`, `treinadores`, `especialidades`, `treinos`, `checkins` e as tabelas de ligação `membros_has_treinos` e `treinadores_has_especialidades`. O diagrama está em `academia_api.mwb` (MySQL Workbench).
- **Relações:** usuário e membro (1:1), usuário e treinador (1:1), treinador e treinos (1:N), membro e check-ins (1:N), treinador e especialidade (N:M), membro e treino (N:M). O administrador não tem tabela própria: é um usuário com papel `admin`.
- **Transação:** o cadastro cria o usuário e o membro em uma única transação (ou grava os dois, ou nenhum).
- **Limitação:** as tabelas de especialidades e de treinos de membros existem, mas não têm rotas.

## Segurança (OWASP ASVS 5.0.0)

Referência: [OWASP ASVS](https://github.com/OWASP/ASVS), versão 5.0.0.

| Requisito | O que exige | Como foi atendido | Onde |
|---|---|---|---|
| 1.2.4 (L1) | Consultas protegidas contra injeção (parametrização ou ORM) | Todo acesso ao banco passa pelo ORM; não há SQL por concatenação | `app/services/` |
| 2.2.1 (L1) | Entradas validadas conforme o que o negócio espera | Schemas com `Literal`, limites de tamanho, e-mail válido, nascimento no passado e paginação limitada | `app/schemas/` |
| 8.2.1 e 8.2.2 (L1) | Acesso a funções e a dados restrito a quem tem permissão (contra IDOR e BOLA) | `exigir_papel` em cada rota; membro e treinador vêm do token, nunca de um id enviado pelo cliente | `app/core/dependencias.py` |
| 9.1.1, 9.1.2 e 9.2.1 (L1) | Token validado por assinatura, algoritmos de lista permitida e prazo conferido | HS256 com chave fora do código, lista fixa de algoritmos na leitura, `exp` e `sub` obrigatórios, validade de 30 min | `app/core/seguranca.py` |
| 11.4.2 (L2) | Senhas com *hash* de senha aprovado e computacionalmente caro | Argon2id com sal e parâmetros de custo | `app/core/seguranca.py` |
| 16.5.1 (L1) | Erros inesperados com mensagem genérica, sem *stack trace* | Tratador do erro 500 devolve texto fixo; o detalhe vai só para o log | `app/core/erros.py` |

Também atendidos: 2.3.3 (L2), pois o cadastro cria usuário e membro em uma transação, e 15.3.1 (L1), pois as respostas devolvem só os campos necessários.

Outras decisões: a mensagem de falha do login é a mesma para e-mail inexistente e senha errada, e, quando o e-mail não existe, a senha é conferida contra um *hash* falso para o tempo de resposta não revelar quais e-mails têm conta; o cadastro público só cria membros (treinador e administrador são criados por `criar_usuario_interno.py`); o papel usado na autorização é o do banco a cada requisição; os registros não guardam corpo nem o cabeçalho `Authorization`; as senhas e a chave ficam em `.env`, fora do Git e das imagens; a API roda como usuário comum no contêiner.

## Cache

- **Onde:** na listagem de treinos (`GET /treinos`), com Redis.
- **Estratégia:** *cache-aside*. Se há cópia no Redis, a API devolve sem tocar no banco; se não há, consulta o banco, guarda a cópia e devolve. Cada combinação de filtro e página tem a sua chave (`treinos:lista:{nivel}:{limite}:{deslocamento}`).
- **Justificativa:** a lista de treinos é lida com muito mais frequência do que alterada e é igual para todos os usuários autenticados. Membros e check-ins ficaram fora do cache de propósito, pois dependem de quem pergunta, e um cache compartilhado poderia entregar o dado de uma pessoa a outra.
- **Invalidação:** duas estratégias juntas. **TTL** de 60 segundos em cada cópia (rede de segurança) e **invalidação explícita**: ao criar um treino, todas as chaves `treinos:lista:*` são apagadas.
- **Por que Redis e não memória da API:** com duas instâncias, um cache em memória ficaria inconsistente. O Redis é compartilhado, então a invalidação vale para as duas.
- **Falha:** se o Redis ficar indisponível, a API não cai: registra um aviso e consulta o banco.

## Balanceamento de carga

- O **Nginx** é o único ponto de entrada (porta 8080) e distribui as requisições em rodízio (*round-robin*) entre `api_1` e `api_2`, duas cópias da mesma imagem.
- Se uma instância falha, `proxy_next_upstream` repete o pedido na outra.
- Funciona porque a autenticação é por **token** (não há sessão em memória) e o cache é **compartilhado**: qualquer instância atende qualquer pedido.
- O cabeçalho `X-Instancia` mostra qual instância respondeu:

```bash
for i in 1 2 3 4; do curl -s -i http://127.0.0.1:8080/saude | grep -i x-instancia; done
```

- Teste de falha: `docker compose stop api_1` e repita o comando (continua 200 por uma instância só); depois `docker compose start api_1` e `docker compose restart balanceador`.
- Limitação: o Nginx resolve os nomes das instâncias ao iniciar, então, se um contêiner é recriado, o balanceador precisa ser reiniciado.

## Deploy

O deploy é feito com **Docker Compose**, uma das abordagens aceitas pelo enunciado, com ambiente reproduzível e instruções claras de execução (seção "Como executar").

- **Ordem de subida garantida pelo Compose:** banco saudável (*healthcheck*), migrações, as duas APIs (que só sobem após as migrações terminarem com sucesso) e, por fim, o balanceador.
- **Imagem sem segredos:** o `.env` não entra na imagem (`.dockerignore`) e as variáveis chegam ao contêiner pelo Compose.
- **Menor privilégio:** a API roda como usuário comum; o Redis exige senha e só é publicado no localhost.
- **CI/CD:** não foi implementado; adotamos a alternativa Docker Compose com instruções de execução.
- Não há aplicação publicada em nuvem.

## Decisões técnicas e justificativas

| Decisão | Justificativa |
|---|---|
| FastAPI | Validação automática com Pydantic, injeção de dependências usada na autenticação e autorização, documentação interativa gerada |
| MySQL, SQLAlchemy e Alembic | Dados com relações claras; o ORM protege contra injeção de SQL; o Alembic versiona o esquema |
| Token JWT, não sessão | Com duas instâncias, uma sessão em memória teria de ser compartilhada; o token carrega a identidade e qualquer instância o valida |
| Argon2id | *Hash* de senha moderno, com sal e custo configurável |
| Cadastro público só cria membro | Evita que qualquer pessoa se atribua o papel de administrador |
| Identidade vinda do token | O treinador do treino e o membro do check-in nunca vêm do corpo do pedido |
| Redis, não memória | Compartilhado entre as instâncias; a invalidação vale para todas |
| Nginx em rodízio | Simples e suficiente para duas instâncias idênticas e sem estado |
| Erros padronizados | Um formato único, sem vazar detalhes internos nem ecoar valores enviados |
| Docker Compose | Ambiente reproduzível com um comando; alternativa aceita pelo enunciado |
.
