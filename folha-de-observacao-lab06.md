# Folha de observação — Laboratório 06

> **Rotas usadas:** a **rota 2 (túnel)** do roteiro, que não exige conta, para a
> prova do critério (URL abaixo, evidência em `publicacao-tunel-lab06.txt`); e a
> **rota gravada** da pasta `gravado/` para as perguntas 1 a 3. **Eu não
> publiquei o meu projeto no Render** (exige conta e repositório público, não
> autorizados). Logo, as respostas 1 a 3 **não são medições minhas**: são da
> gravação de 04/09/2026 (serviço `d4-api-de-referencia` no Render, plano
> gratuito). A pergunta 4 e a URL são do meu projeto, pelo túnel.

**1. Quanto tempo levou do envio até a primeira resposta?**

**31 s** de construção até `live`, mais **2,31 s** até a primeira resposta
externa — cerca de **33 s** no total (gravação, rota 1 Render). Pelo túnel, a
mesma prova respondeu em 0,69 s.

&nbsp;

**2. Deixe parado e volte: quanto demorou para acordar?**

**23,8 s** (23,753 s) contra 2,3 s na chamada seguinte — dez vezes mais. Só a
janela de cerca de 11 horas encontrou o serviço dormindo; com 17 e 25 minutos
ele ainda respondeu em cerca de 3 s. Ou seja: a hibernação existe e custa
caro, mas o corte de 15 minutos não se confirmou como relógio de confiança.
A primeira chamada do dia é a cara.

&nbsp;

**3. O que aparece no registro de saída quando algo falha?**

Trecho da gravação (`publicacao-render.txt`):

```
primeiro deploy: update_failed — a API de referencia NAO BOOTA sem o
servico de objetos configurado: KeyError: 'OBJETOS_URL' na subida
```

O registro do provedor é o **único instrumento de diagnóstico de quem
publica**: o serviço roda longe, não há terminal nem navegador onde ver o
erro, e a falha que não aparece na tela está inteira nele. Nesse caso o
registro só dizia `update failed`: a dependência ausente matou o processo
*antes* de a rota de saúde existir, e por isso o conserto foi fazer a subida
não morrer e deixar a rota de saúde acusar `objetos: falhou`.

&nbsp;

**4. A rota de saúde acusa o banco, agora que ele está longe?**

(x) acusa  ( ) não — o que apareceu em `detalhe` (gravação):
`{"api":"ok","banco":"ok","objetos":"ok","automacao":"não configurada — fluxo em Python","rastros":"falhou"}`

A rota acusa o que está longe e o que ficou de fora (`rastros: falhou`), em
vez de esconder. **O ajuste não se faz no código:** fica na variável
`BANCO_URL` cadastrada **no provedor** (interface do Render, seção
*Environment*), nunca na imagem nem no repositório.

**No meu projeto**, pelo túnel e com o container subido **sozinho** (sem
banco e sem `BANCO_URL`), o `/health` devolveu
`{"pronto":false,"detalhe":{"api":"ok","banco":"falhou"}}`: a rota acusa o
banco ausente e o serviço continua no ar.

&nbsp;

---

**A URL registrada na entrega:** `https://portal-brilliant-stamps-funk.trycloudflare.com`
— **é um TÚNEL, não uma publicação permanente**: o endereço morreu quando
encerrei o comando (a mesma URL passou a devolver HTTP 530).
Testada **sem credencial nenhuma**: (x) responde  ( ) não responde —
`/health` HTTP 200 (0,92 s) e `/decidir` HTTP 200 (0,12 s). **Ressalva:** a
requisição partiu desta mesma máquina, pelo endereço público, e não de uma aba
anônima em outro dispositivo (detalhes em `publicacao-tunel-lab06.txt`).
(A URL do Render que aparece na gravação, `d4-api-de-referencia.onrender.com`,
é do projeto de referência e **não é minha**.)

&nbsp;

---

**Camada de apoio usada:** o **roteiro 2 (túnel)** para a URL e a prova de
acesso externo, e a rota gravada da pasta `gravado/` para as perguntas 1 a 3
(sem penalidade).

**O que verifiquei no meu projeto, localmente** (`saida-lab06.txt`):

- O `.env` não está a caminho do repositório (nada rastreado; o `.gitignore`
  exclui `.env`).
- O `servidor.py` tem `host="0.0.0.0"` e a porta vinda do ambiente com
  reserva (`int(os.environ.get("PORT") or 8000)`).
- A imagem de publicação constrói.
- O container sobe lendo a porta do ambiente em **duas portas** (8431 e 8457),
  e `/health` responde de fora do container nas duas.

**Duas ressalvas sobre a execução do teste:** (1) o build passou do limite
fixo de 600 s do teste (máquina com ~8 GB de RAM, quase toda em uso), então
construí a imagem fora do teste e repeti o teste com a imagem em cache. (2) O
teste original consulta `localhost`, que no Windows resolve primeiro para IPv6
(`::1`), e o redirecionamento de portas do Podman fecha essa conexão; o
serviço respondia 200 por `127.0.0.1` e por dentro do container. A saída
entregue vem de uma cópia do teste em que **só** `http://localhost:` foi
trocado por `http://127.0.0.1:`. O original não foi alterado.
