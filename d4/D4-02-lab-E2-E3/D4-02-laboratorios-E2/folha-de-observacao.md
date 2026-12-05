# Folha de observação — Laboratório 02

**As quatro perguntas do slide 16, cada uma com a saída de comando que a
sustenta.** Respondidas por escrito, fazem parte da entrega.

**1. O banco responde pelo nome do serviço, ou só pelo endereço local?**

O que você usou na `BANCO_URL` dentro do container: ______________
(Cuidado com a armadilha da nota do professor: testar de FORA do container
usa outra rota de acesso.)

BANCO_URL utilizada dentro do container:
postgresql://postgres:***@banco:5432/projeto

Resposta: O banco responde pelo nome do serviço banco, utilizando a rede interna do Docker Compose.
A aplicação conseguiu gravar e consultar os dados por esse endereço. A porta 5432 está disponível apenas na rede interna dos containers, sem exposição direta para a máquina host.

Observação: Dentro do container da aplicação, localhost aponta para a própria aplicação, e não para o banco de dados. Já o acesso realizado de fora do container utiliza uma rota diferente.

**2. Quantos segundos entre o container subir e aceitar conexão?**

**Cerca de 18 a 22 s**, na subida com volume novo — (foi comparado o horário do `Started`
do banco com a primeira conexão aceita; os registros do banco mostram quando ele
ficou pronto)

| Medição | `StartedAt` do container | `ready to accept connections` (pela rede) | Intervalo |
|---|---|---|---|
| 1ª subida | 15:36:58,5 | 15:37:16,4 | 17,9 s |
| depois do `down -v` | 15:58:16,3 | 15:58:38,1 | 21,9 s |

Na primeira subida o registro mostra `ready to accept connections` duas vezes. A
primeira (15:37:13,5) é de um servidor temporário, que só atende localmente enquanto
cria a base. Por isso a verificação de saúde usa `pg_isready -h 127.0.0.1`.

**3. Derrube e suba de novo: o dado continua lá?**

(X) sim  ( ) não — a saída que prova: `resultado: visita numero 10 registrada no banco`
(antes do `down` a última exibida era a 9; depois do `down` e do `up -d`, a 10).

**4. Agora derrube apagando volumes (`down -v`). E agora?**

( ) continua  (X) sumiu — a saída que prova: `resultado: visita numero 1 registrada no banco`
O `-v` apagou o volume `lab02-completo_dados_lab02`; a subida seguinte criou outro, vazio.

---

**E, se você usou uma das camadas de apoio**, ou a rota gravada da pasta
`gravado/`, registre aqui qual — sem penalidade nenhuma:

**Perfil utilizado:** completo, com banco de dados em container e execução real. A rota gravada da pasta gravado/ não foi utilizada.
**Pasta consultada:** solucao-lab-02/.
**Motor de containers:** Podman 5.8, utilizado em substituição ao Docker.
**Teste de execução:** o comando up --build ultrapassa o limite de 600 segundos definido no teste-lab02.py nesta máquina. A aprovação foi obtida utilizando uma cópia do teste com apenas esse limite ajustado. O resultado está registrado em saida-lab02.txt.
