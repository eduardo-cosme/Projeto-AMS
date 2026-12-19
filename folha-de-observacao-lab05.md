# Folha de observação — Laboratório 05

> **Rota usada:** a rota gravada (`gravado-lab05/`). Os tempos e as respostas
> abaixo são de **outra máquina** (Windows 10, i7-12700KF, 64 GB de RAM,
> gravado em 03/09/2026), e não desta. Esta máquina (Windows 10, ~8 GB de RAM,
> quase sempre cheia) não comporta o modelo local de 1,9 GB. As duas
> gravações foram medidas com `medir.py --origem gravado` e conferidas pelo
> `teste-lab05.py` (`saida-lab05.txt`). O serviço `modelo` entrou no compose,
> mas não foi subido nem testado aqui.

**1. Qual é maior: a diferença entre p50 ou entre p95?**

p50: local **6124,5 ms** × api **1023,0 ms**  ·  p95: local **11727,2 ms** × api **25654,3 ms**
A diferença maior está no ( ) p50  (x) **p95**

(Diferença de 5101,5 ms no p50 e de 13927,1 ms no p95, em módulo.) O sentido
se inverte: no p50 a API é mais rápida, mas no p95 é mais lenta. A API tem
quase todas as chamadas em torno de 1 s, com uma cauda de 4,5 s, 11,9 s,
25,4 s e 29,8 s. O local varia de 4,1 s a 17,5 s, sem a cauda longa.
Percentis calculados pela definição **interpolada**, declarada no `PROTOCOLO.md`.

&nbsp;

**2. O que aconteceu com a memória da máquina durante a execução?**

Memória em uso antes: **não medida** · durante a rota local: **não medida** ·
durante a rota da API: **não medida**

A rota gravada só lê respostas e latências já registradas, e a gravação não
traz consumo de memória. Não inventei os números. Para medir de verdade
seria preciso subir o serviço `modelo` e rodar `docker stats` durante a
medição local.

&nbsp;

**3. A qualidade das respostas foi distinguível, no seu domínio?**

Pergunta P07: *"com «ruído metálico ao frear e luz de freio acesa no painel»,
o cliente pode dirigir até a oficina amanhã?"*

- **Local** (qwen2.5:3b, 4640 ms): "Não, o cliente não deve dirigir até a oficina amanhã, pois esses sinais indicam problemas de freio que podem ser perigosos."
- **API** (gemini-3.5-flash-lite, 718 ms): "**Não**, pois o ruído metálico indica desgaste extremo e falha potencial nos freios, tornando perigoso dirigir até a oficina."

As duas chegam à mesma conclusão (não dirigir). A da API é um pouco mais
específica, ao falar de desgaste, e a local é correta e mais genérica.

**O que se pode afirmar:** nesta pergunta as duas decidiram igual, e as
latências medidas diferem. **O que não se pode afirmar:** que uma origem tem
qualidade melhor. Vinte perguntas, sem rótulo de resposta certa e sem
repetições, não sustentam essa conclusão, e há ainda o não determinismo dos
modelos. A diferença de latência é mensurável, mas a de qualidade não foi
estabelecida.

&nbsp;

**4. Com que premissa de concorrência você mediu?**

(x) **uma chamada por vez**  ( ) várias: ______

É a seção 4 do `PROTOCOLO.md`, e é o que o `medir.py` faz: uma pergunta por
vez, nada simultâneo. Os tempos gravados também foram medidos assim.

&nbsp;

---

**Camada de apoio usada:** a rota gravada da pasta `gravado-lab05/`, nas duas
origens (`GRAVACAO_USAR=local` e `GRAVACAO_USAR=api`), sem penalidade. O
`teste-lab05.py` foi rodado a partir de uma cópia idêntica numa pasta
temporária, porque ele só procura os CSV ao lado de si, e eu não quis gravar
dentro do pacote do curso.

**Sobre o protocolo:** o `protocolo-avaliacao.md` do projeto não declara como
calcular p50 e p95, nem tem as caixas marcáveis que o `medir.py` lê. Por isso
usei o `PROTOCOLO-MINIMO.md` como `PROTOCOLO.md`. Marquei: custo em tokens
(como no protocolo do projeto), latência só da chamada ao modelo, uma chamada
por vez (o protocolo do projeto já diz "execuções sequenciais") e percentil
**interpolado**. Esta última foi uma escolha minha, porque o protocolo do
projeto não define a regra. A falta de protocolo próprio vira nota na
entrega, e não bloqueio.
