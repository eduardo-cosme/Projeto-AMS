# Infraestrutura do Projeto-AMS — Atividade Orientada 1 (D4)

Como o AMS roda em container, mostro a configuração, subida e verificação do ambiente, 

## 1. Como a execução funciona

```
 máquina                                        serviços gerenciados (externos)
┌──────────────────────────┐   BANCO_URL       ┌─────────────────────────────────┐
│ container  api           │ ────────────────▶ │ Neon: Postgres + pgvector       │
│ (uvicorn ams.api:app)    │   OBJETOS_URL     ├─────────────────────────────────┤
│ porta 8000               │ ────────────────▶ │ Supabase Storage (rota S3)      │
│                          │   GEMINI_API_KEY  ├─────────────────────────────────┤
│                          │ ────────────────▶ │ Gemini (modelo, por API)        │
└──────────────────────────┘                   └─────────────────────────────────┘
```

O projeto utiliza apenas um container para executar a API do AMS. O banco de dados e o armazenamento de objetos são serviços gerenciados externamente, acessados por meio de endereços configurados em variáveis de ambiente.

A comunicação com esses serviços utiliza seus endereços públicos, nunca localhost, pois, dentro do container, esse endereço representa o próprio container.

Esse é o **perfil leve**, e é o único adotado e validado neste projeto (seção 8).

## 2. Para que serve o Docker Compose aqui

O arquivo infra/docker-compose.yml centraliza as configurações necessárias para executar a API, como a construção da imagem pelo Dockerfile, o comando de inicialização (uvicorn), as variáveis de ambiente, a porta e a verificação de saúde (healthcheck).

Dessa forma, qualquer pessoa que clonar o projeto precisa apenas configurar o arquivo .env e executar um único comando para iniciar a aplicação.

A opção --wait faz com que o terminal aguarde até que a aplicação passe na verificação de saúde antes de finalizar o processo de inicialização.

## 3. Componentes

| Componente | Onde roda | Papel no AMS | Variáveis |
|---|---|---|---|
| `api` | container local (`infra/docker-compose.yml`) | expõe `/avaliar`, `/saude` e `/health`; na subida prepara o banco e o bucket | `API_PORT` |
| Banco | Neon (região São Paulo, `aws-sa-east-1`), externo | Postgres com a extensão `vector`; guarda a tabela `documentos` (id, caminho, trecho, criado_em, vetor de 384 dimensões) | `BANCO_URL` |
| Objetos | Supabase Storage (bucket `projeto`, privado), externo | guarda os arquivos brutos; a tabela guarda só o caminho. Cinco prefixos: `brutos`, `processados`, `indices`, `modelos`, `avaliacao` | `OBJETOS_URL`, `OBJETOS_ACCESS_KEY`, `OBJETOS_SECRET_KEY`, `OBJETOS_BUCKET` |
| Modelo | API do Gemini, externa | avaliação de risco das ordens de serviço (`src/ams/llm.py`) | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| Automação e rastros | **não existem no AMS** | só declaração; veja a seção 7 | `AUTOMACAO_URL`, `RASTROS_*`, `LANGFUSE_*` |

Código novo para isso: `src/ams/objetos.py` (cliente S3), `src/ams/stack.py`
(sondas, preparação da subida, regra de cada variável vazia) e a rota `/health`
em `src/ams/api.py`. O `/saude` e o `/avaliar` anteriores não mudaram.

## 4. Configurar

Contas necessárias (nenhuma pede cartão): Neon, Supabase e, para o modelo, o
estúdio de IA do Google. Em cada uma:

1. **Neon:** criar o projeto (região São Paulo; opção "Just Postgres"); copiar a linha de conexão que começa com `postgresql://`.
2. **Supabase:** criar organização e projeto; em Storage, criar o bucket
   `projeto` (privado, sem limite de tamanho nem de tipo); ligar o acesso S3 e criar o par de chaves. A chave secreta aparece uma única vez.
3. **Gemini (opcional para subir):** criar a chave em
   <https://aistudio.google.com/apikey>.

Depois, na raiz do projeto:

```
cp infra/.env.example infra/.env
```

(No PowerShell: `Copy-Item infra\.env.example infra\.env`, equivalente; usei o `cp` no Git Bash.)

O `.env` tem de ficar em **`infra/`**, ao lado do `docker-compose.yml`: o Compose lê o `.env` da pasta do arquivo apontado por `-f`. Na raiz ele é ignorado e a API sobe com tudo vazio. Preencha:

| Variável | Obrigatória | Observação |
|---|---|---|
| `BANCO_URL` | sim | linha inteira do Neon. A senha só com letras e números: `@ : / #` quebram a URL |
| `OBJETOS_URL` | sim | endereço S3 do painel; termina em `/s3` |
| `OBJETOS_ACCESS_KEY`, `OBJETOS_SECRET_KEY` | sim | par de chaves do mesmo painel |
| `OBJETOS_BUCKET` | não | padrão `projeto` |
| `GEMINI_API_KEY` | não | sem ela a API sobe e `/health` fica verde; `/avaliar` só responde no modo offline (`AMS_MODO_OFFLINE=1`) |
| `API_PORT` | não | padrão `8000` |

O `.env` nunca vai para o repositório (está no `.gitignore`). O que sobe é o
`infra/.env.example`, sem valores secretos. Se uma senha for enviada por engano, é preciso trocá-la: apagar o arquivo não a tira do histórico.

## 5. Subir

```
docker compose -f infra/docker-compose.yml up --wait --build
```

Neste computador o comando `docker` não existe; o Podman 5.8.11 traz o
`docker-compose.exe`, e o que executei foi `docker-compose.exe -f infra/docker-compose.yml up --wait --build`, com os mesmos
argumentos.

Na subida, a API cria a extensão `vector`, a tabela `documentos` e os cinco
prefixos do bucket. Isso é idempotente: subir de novo não duplica nada.

Para derrubar:

```
docker compose -f infra/docker-compose.yml down
```

(o stack de referência do pacote foi derrubado de outro projeto, com esse mesmo comando, para liberar a porta 8000. O `down` do AMS não foi necessário nos testes.)

## 6. Verificar

```
docker compose -f infra/docker-compose.yml exec api python scripts/verifica_stack.py
curl http://localhost:8000/health
```

O verificador roda **de dentro do container**, onde o Python e as dependências estão instalados (a imagem leva só o `scripts/verifica_stack.py`). Saída medida no clone limpo (linhas resumidas):

```
[  1] ok       banco responde ✅ — SELECT 1 ok
[  2] ok       extensão de vetores instalada ✅ — extensão vector presente
[  3] ok       tabela de documentos existe ✅ — public.documentos — colunas do slide 36
[  4] ok       bucket responde, cinco prefixos ✅ — projeto/ com brutos/processados/indices/modelos/avaliacao
[  5] aviso    modelo responde ➖ — rota da API configurada — não conferida por chamada, para não exigir chave
[  6] aviso    automação responde ➖ — AUTOMACAO_URL vazia — fluxo feito em Python
[  7] ok       destino de rastros responde ✅ — rota hospedada (LANGFUSE_* configuradas — não chamadas aqui)
[  8] ok       API responde na rota de saúde ✅
[  9] ok       rota de saúde acusa dependência caída ✅ — rota e sondas diretas concordam
✅ stack de pé, todas as verificações passam        (código de saída 0)
```

`/health` devolveu HTTP 200 com `{"pronto":true,"detalhe":{"api":"ok","banco":"ok","objetos":"ok","automacao":"não configurada — fluxo em Python","rastros":"rota hospedada, não conferida aqui"}}`.

Código de saída do verificador: `0` tudo certo, `1` há falha, `2` não foi possível verificar.

### O que cada verificação garante — e o que não garante

| Verificação | Garante | Não garante |
|---|---|---|
| Healthcheck do container (`GET /health` responde) | o servidor subiu e aceita conexão **depois** da tentativa de preparação | que as dependências estejam bem: a rota responde 200 mesmo com `pronto:false` (veja a seção 9). Quem acusa é o verificador |
| 1. banco | a rede e as credenciais chegam ao Neon (`SELECT 1`) | capacidade, nem que os dados estejam corretos |
| 2. extensão | `vector` consta em `pg_extension` | que exista índice vetorial: ele é criado na carga (`infra/busca/buscar.sql`) |
| 3. tabela | `public.documentos` existe com as colunas `id, caminho, trecho, criado_em, vetor`, nessa ordem | os tipos, nem que a tabela tenha linhas |
| 4. bucket | o bucket responde e há o arquivo de marcação nos cinco prefixos | quota livre, nem permissão de escrita da aplicação |
| 5. modelo | só que a rota por API está declarada | que a chave exista ou seja válida: **não faz chamada** |
| 6. automação | só que vazia significa "fluxo em Python" | nada: não há automação |
| 7. rastros | só a declaração da rota | que o AMS envie rastro: ele não envia |
| 8. API em `/health` | a rota responde e devolve o corpo esperado | — |
| 9. honestidade | a rota e as sondas diretas concordam | — |

**A verificação acusa o que está fora do ar.** Rodando o verificador com uma
`BANCO_URL` que aponta para um banco que não existe (`docker compose -f infra/docker-compose.yml exec -e BANCO_URL=postgresql://x:y@127.0.0.1:1/z api python scripts/verifica_stack.py`):
os itens 1, 2 e 3 viram ❌ com `connection to server at "127.0.0.1", port 1 failed: Connection refused`, e o item 1 diz `o que fazer: confira a BANCO_URL do infra/.env (senha só com letras e números) e se o projeto do Neon está ativo no painel`.
Saída: `❌ há falhas acima`, código `1`. O item 9 também acusa, porque nesse teste só o verificador recebeu a URL falsa e a API continuava com a real.

## 7. Busca por similaridade (item 5)

Fica em `infra/busca/`. São 50 trechos do domínio (manutenção): 24 justificativas gravadas de `data/fixtures` e 26 descrições de leituras do `ai4i2020` (8 paradas com falha e 18 sem), estas **geradas por regra** a partir dos números de cada registro (`montar-trechos.py`), e não escritas à mão.

```
python infra/busca/montar-trechos.py
python infra/busca/gerar-vetores.py --rota api --trechos infra/busca/meus-trechos.csv --saida infra/busca/meus-vetores.csv
python infra/busca/rodar-sql.py infra/busca/carregar-meus.sql
python infra/busca/rodar-sql.py infra/busca/buscar.sql
```

(Nesta máquina o `python` padrão é o 3.14 e o do curso é o 3.12; foi usado `py -3.12`.)
Os dois últimos precisam de `BANCO_URL` no ambiente do terminal e de
`pip install "psycopg[binary]"`. O `gerar-vetores.py` precisa de `GEMINI_API_KEY` (`gemini-embedding-001`, 384 dimensões, 50 chamadas); os vetores já estão versionados em `meus-vetores.csv`, então só ele exige a chave. Eu executei os
quatro comandos com estes caminhos, exceto o `gerar-vetores.py`, que rodei com os arquivos de uma pasta de trabalho equivalente (26 s, norma 1,0000) e não repeti no clone para não gastar cota. A saída completa está em `infra/busca/saida-ao1-busca.txt`.

Cinco vizinhos mais próximos, por distância de cosseno (`<=>`), medidos no clone limpo (a consulta A exclui o próprio registro):

| # | A: OS-2026-0001 (desgaste da ferramenta, 148 min) | dist. | B: parada por desgaste, UDI 1088 | dist. |
|---|---|---|---|---|
| 1 | os-2026-0020 | 0,000 | ai4i-8358 | 0,059 |
| 2 | os-2026-0024 | 0,085 | ai4i-4208 | 0,067 |
| 3 | os-2026-0022 | 0,096 | ai4i-195 | 0,083 |
| 4 | os-2026-0016 | 0,141 | ai4i-593 | 0,088 |
| 5 | os-2026-0010 | 0,169 | ai4i-2861 | 0,090 |

Leitura dos resultados: na A os cinco tratam de desgaste de ferramenta. A distância 0,000 do primeiro é porque a justificativa gravada da OS-0020 é **idêntica** à da 0001 (os 50 trechos têm 49 textos distintos). Na B, o `ai4i-195` é uma falha de **potência**, não de desgaste, e veio em 3º: o modelo parece agrupar mais pela forma da frase ("Parada registrada…") do que pelo tipo de falha. (não foi testada, apenas uma ipotese).

## 8. Limitações conhecidas

- **O perfil completo (banco, objetos e modelo em container) não foi adotado
  nem validado.** A máquina de desenvolvimento (Windows 10, ~8 GB de RAM quase
  sempre ocupada; VM do Podman com ~4 GB) não tem memória para validá-lo. A
  escolha do perfil leve é uma decisão técnica por restrição de recursos, e não
  se afirma aqui que o perfil completo funciona. O arquivo
  `infra/docker-compose.completo.yml` é do laboratório 02, de outro escopo (banco
  mais uma aplicação de demonstração), e não é o que esta entrega usa.
- Uma tentativa anterior de subir o stack completo do pacote de referência, que
  é outro projeto, foi encerrada pelo sistema por memória crítica depois de cerca
  de 1 hora baixando imagens, sem que nenhum container subisse.
- **Dependência de serviços gratuitos de terceiros:** o Supabase pausa o projeto
  inteiro (banco e armazenamento) após 7 dias sem uso, e sair da pausa exige um
  clique no painel; chamadas não despertam.
- **Rastros e automação são só declaração.** O AMS não envia rastros ao Langfuse
  e não tem fluxo n8n. O verificador passa o item 7 porque `RASTROS_DESTINO` vale
  `hospedado` por padrão, mas isso não significa que haja observabilidade.
- **O modelo não é exercitado pelo verificador**, e o `/avaliar` online (com chave)
  **não foi testado nesta validação**.
- **A busca por similaridade** usa 50 trechos, com 49 textos distintos. No laboratório 3,
  com 50 linhas, o planejador do Postgres não usou o índice HNSW por conta própria; não
  repeti essa medição aqui, então não afirmo se o índice está sendo usado nestas consultas.
- O build é lento nesta máquina e sensível à rede (seção 9). A suíte de testes
  (`PYTHONPATH=src pytest`) tem 97 testes e passou, sem rede.

## 9. Observações da execução, por componente

Medidas em 16/12/2026, em um clone do repositório com os arquivos da entrega,
fora da pasta de trabalho. Máquina: Windows 10, Podman 5.8.11.

**Imagem da API.** Construção em três tentativas:

| Tentativa | Duração | Resultado |
|---|---|---|
| 1 | 5 min 32 s | falhou: `pip._vendor.urllib3.exceptions.ReadTimeoutError: HTTPSConnectionPool(host='files.pythonhosted.org', port=443): Read timed out.` |
| 2 | 1 min 13 s | falhou: `ERROR: Could not find a version that satisfies the requirement pydantic-core==2.46.4 (from versions: none)` |
| 3 | 16 min 55 s | ok, depois de acrescentar `PIP_DEFAULT_TIMEOUT=120` e `PIP_RETRIES=10` ao estágio de construção do `Dockerfile` |

Verifiquei que o container alcançava o PyPI e que a versão existe (o ambiente
local a instalou), então as duas falhas foram instabilidade de rede. Que o ajuste do
`Dockerfile` tenha sido o que resolveu eu **não consigo afirmar**: pode ter sido só
a rede melhorar. `requirements.txt` ganhou `boto3==1.36.6`; `httpx` e `psycopg` já
estavam lá.

**API.** Com a imagem pronta, `up --wait` levou 19 s até o container ficar
`healthy`. Na primeira subida do clone o log mostrou:
`preparação de banco não rodou — ProgrammingError: extra key/value separator "=" in URI query parameter: "sslmode"`,
e mesmo assim o container ficou `healthy` e `/health` respondeu 200. a const
`BANCO_URL` ficou corrompida. Corrigido o valor, a preparação passou sem aviso. Isso
mostra o limite do healthcheck do container, que não substitui o `verifica_stack.py`.

**Banco (Neon).** `SELECT 1` ok; extensão `vector` e tabela `documentos` criadas pela
API na primeira subida (nenhum erro de permissão). A carga dos 50 vetores deu
`INSERT 0 50` e `documentos_carregados | 50`.

**Objetos (Supabase).** Bucket `projeto` com os cinco prefixos, criados pela API na subida.

**Modelo (Gemini).** Os 50 vetores de 384 dimensões vieram da API em 26 s, sem erro de
cota, com norma 1,0000.

**Testes.** `PYTHONPATH=src pytest`: 97 testes passaram, incluindo os novos de
`tests/test_stack.py`, que cobrem a rota `/health` com dependência caída, a
preparação que falha sem derrubar o processo e a criação idempotente dos cinco prefixos.
