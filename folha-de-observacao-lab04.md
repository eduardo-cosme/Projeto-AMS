# Folha de observação — Laboratório 04

**As quatro perguntas do slide 10, cada uma com a resposta da rota colada.**

> **Rota usada:** as quatro respostas abaixo vêm das gravações da pasta
> `gravado/` do laboratório (rota gravada, sem penalidade). A API do meu
> projeto (AMS) foi construída e os containers subiram, mas o `teste-lab04.py`
> foi interrompido por falta de memória nesta máquina antes de terminar —
> por isso não há medição própria.

**1. A documentação automática mostra os seus dois modelos?**

(x) sim  ( ) não — os nomes dos dois modelos que o `/docs` mostra:
**Caso** e **Decisao**

(O esquema também lista `HTTPValidationError` e `ValidationError`, que o
FastAPI acrescenta sozinho para os erros de validação.)

&nbsp;

**2. Derrube o banco: a rota de saúde acusa em quantos segundos?**

**0 s** — valor da gravação. A rota captura a exceção, traduz em
`banco: falhou` e `pronto: False`, e só o banco muda de estado. Ao subir o
banco de volta, o estado volta a `pronto` verdadeiro.

&nbsp;

**3. Envie uma entrada gigante. O que acontece?**

```
enviando entrada de 4,940,000 caracteres (~5 MB) para POST /decidir
HTTP 200 em 0.1 s — a rota ACEITOU o livro inteiro:
{"decisao":"agendar na janela da semana","fonte":"baseline (regra por prioridade)"}
```

**Não é aceitável num serviço publicado:** 5 MB passaram pela validação sem
aviso, e isso é um caminho aberto para derrubar o serviço. O modelo `Caso`
precisa de um teto para o texto (por exemplo, `Field(max_length=10000)`),
que devolve HTTP 422 para a mesma entrada.

&nbsp;

**4. Envie um campo com o tipo errado. A mensagem ajuda?**

```
HTTP 422
{"detail": [{"type": "int_parsing", "loc": ["body", "prioridade"],
  "msg": "Input should be a valid integer, unable to parse string as an integer",
  "input": "alta"}]}
```

**Sim.** A mensagem diz o campo (`body.prioridade`), o que se esperava
(um inteiro) e o valor recebido (`"alta"`). Quem a recebe sabe o que corrigir
sem ler o código.

&nbsp;

---

**Camada de apoio usada:** a rota gravada da pasta `gravado/`, para as quatro
respostas (sem penalidade). O código da API foi escrito por mim e a imagem
construiu com sucesso; só a execução completa do teste ficou pendente.
