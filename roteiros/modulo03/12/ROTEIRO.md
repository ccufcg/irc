# Guia prático da Aula 12: Segurança na Borda

Este guia reproduz, passo a passo, as demonstrações da aula 12 (*Segurança na Borda: Port Security, DHCP Snooping, DAI e ACLs*). Ele segue a mesma ordem da aula: primeiro você vê os **ataques funcionando** sem nenhuma proteção; depois liga cada defesa e testa de novo, observando o ataque ser barrado.

| Parte | O que você vai fazer | Na aula, depois de |
|---|---|---|
| [0. Preparação](#0-preparação) | Abrir o cenário e conferir o ponto de partida | — |
| [1. Os ataques sem proteção](#1-os-ataques-sem-proteção) | DHCP falso e ARP spoofing funcionando | Seção de motivação |
| [2. Port security](#2-port-security) | Limitar MACs por porta e ver o excedente descartado | Seção de Port Security |
| [3. DHCP snooping](#3-dhcp-snooping) | Marcar porta confiável e barrar o DHCP falso | Seção de DHCP Snooping |
| [4. DAI](#4-dai) | Barrar o ARP falso usando a binding table | Seção de DAI |
| [5. Limpeza](#5-limpeza) | Desfazer tudo para o próximo guia | — |

Reserve cerca de **1 h 30**. As partes são **cumulativas**: cada uma parte do estado deixado pela anterior.

> **Dica:** antes de cada parte, tire um *snapshot* no GNS3 (*Edit → Manage snapshots*). Se algo der errado, você volta ao início da parte sem recomeçar tudo.

---

## 0. Preparação

### O cenário

Use o projeto `12-borda`. A topologia é um único switch EXOS-VM — que nesta aula também é o **servidor DHCP** da rede — com quatro containers Linux (imagem `irc-lab`):

```mermaid
flowchart TB
    SW["EXOS-VM<br/>SW-ACESSO<br/>10.0.0.254<br/>servidor DHCP"]
    VM1["IRC-VM-1<br/>porta 1<br/>host extra"]
    VM2["IRC-VM-2<br/>porta 2<br/>Cliente"]
    VM3["IRC-VM-3<br/>porta 4<br/>Atacante"]
    VM4["IRC-VM-4<br/>porta 7<br/>Impressora (IP fixo)"]

    SW ---|"porta 1"| VM1
    SW ---|"porta 2"| VM2
    SW ---|"porta 4"| VM3
    SW ---|"porta 7"| VM4

    classDef sw fill:#3E6B9C,stroke:#1F3A5F,color:#fff
    classDef pc fill:#fff,stroke:#5F6B7A,color:#22272E
    classDef atk fill:#fff,stroke:#D98E04,color:#22272E
    class SW sw
    class VM1,VM2,VM4 pc
    class VM3 atk
```

### Plano de endereçamento

Tudo na VLAN `Default`, sub-rede `10.0.0.0/24`:

| Host | Porta | IP | Papel |
|---|---|---|---|
| IRC-VM-1 | 1 | `10.0.0.1/24` (fixo) | Host extra (não usado nas demos) |
| IRC-VM-2 | 2 | via DHCP | Cliente (vítima) |
| IRC-VM-3 | 4 | `10.0.0.3/24` (fixo) | Atacante |
| IRC-VM-4 | 7 | `10.0.0.50/24` (fixo) | Impressora |
| EXOS-VM  | — | `10.0.0.254/24` | Switch / gateway / **servidor DHCP** |

### Acessando os equipamentos

1. Inicie todos os nós (▶ verde). O EXOS-VM leva alguns minutos para subir.
2. Clique duas vezes num nó para abrir o console.
3. No **EXOS**, o usuário é `admin` e a senha é vazia (só tecle Enter).
4. Nos **containers**, o console abre direto num shell `bash` como `root`.

### Ponto de partida

Confira que nenhuma proteção está ativa:

```
# No EXOS-VM:
show vlan
show fdb
show ip-security dhcp-snooping entries vlan Default
```

**O que procurar:** todas as portas na VLAN `Default`; nenhuma entrada de snooping; nenhum limite de MACs configurado.

<!-- PROFESSOR: colar aqui a saída real de "show vlan" e "show ip-security dhcp-snooping entries vlan Default" -->

No **EXOS-VM**, configure o próprio switch como servidor DHCP legítimo (pool `10.0.0.100-10.0.0.200`, gateway `10.0.0.254`). Primeiro dê à VLAN `Default` o IP `10.0.0.254/24` — o EXOS exige um IP na VLAN antes de aceitar o range e o default-gateway do DHCP:

```
# EXOS-VM:
configure vlan Default ipaddress 10.0.0.254/24
configure vlan Default dhcp-address-range 10.0.0.100 - 10.0.0.200
configure vlan Default dhcp-options default-gateway 10.0.0.254
enable dhcp ports 2 vlan Default
```

Confirme que o servidor está ativo:

```
# EXOS-VM:
show dhcp-server
```

<!-- PROFESSOR: confirmar na EXOS-VM 32.6 a sintaxe de "show dhcp-server" e se "enable dhcp ports" pede a lista de portas de cliente (aqui, só a porta 2: a VM-2 é o único host que pede DHCP). -->

Na VM-2, peça um endereço para confirmar que o DHCP funciona:

```bash
# IRC-VM-2:
dhclient -v eth0
ip addr show eth0
ip route
```

**O que procurar:** a VM-2 recebeu um IP no range `.100-.200` e o gateway é `10.0.0.254`.

---

## 1. Os ataques sem proteção

**Objetivo:** ver o DHCP falso e o ARP spoofing funcionando, sem nenhuma proteção ativa no switch.

```mermaid
flowchart LR
    VM3["VM-3<br/>Atacante<br/>porta 4"]
    SW["SW-ACESSO"]
    VM2["VM-2<br/>Cliente<br/>porta 2"]

    VM3 ---|"DHCP falso /<br/>ARP falso"| SW
    SW ---|"entrega ao<br/>cliente"| VM2

    classDef sw fill:#3E6B9C,stroke:#1F3A5F,color:#fff
    classDef atk fill:#D98E0422,stroke:#D98E04
    classDef pc fill:#fff,stroke:#5F6B7A,color:#22272E
    class SW sw
    class VM3 atk
    class VM2 pc
```

### 1.1 DHCP falso

Na VM-3, suba um segundo servidor DHCP com um **gateway diferente** (`10.0.0.3`, o próprio atacante):

```bash
# IRC-VM-3:
dnsmasq --no-daemon --interface=eth0 --dhcp-range=10.0.0.100,10.0.0.200,255.255.255.0,1h --dhcp-option=3,10.0.0.3 --log-dhcp --bind-interfaces --listen-address=10.0.0.3
```

Na VM-2, renove o endereço algumas vezes e observe qual gateway recebeu:

```bash
# IRC-VM-2:
dhclient -r eth0
dhclient -v eth0
ip route show default
```

Repita 3-4 vezes. Às vezes o gateway será `10.0.0.254` (legítimo), às vezes `10.0.0.3` (falso).

**O que procurar:** o gateway muda entre os pedidos. O cliente não sabe qual é o verdadeiro.

<!-- PROFESSOR: colar aqui a saída real de "ip route show default" mostrando o gateway falso -->

Pare o DHCP falso na VM-3 (`Ctrl+C`).

### 1.2 ARP spoofing

Primeiro, na VM-2, faça um ping para popular a cache ARP e confira o MAC do gateway:

```bash
# IRC-VM-2:
ping -c 1 10.0.0.254
ip neigh show 10.0.0.254
```

Anote o MAC do gateway. Agora, na VM-3, envie ARPs falsos dizendo "o IP `10.0.0.254` está no meu MAC":

```bash
# IRC-VM-3:
arping -U -c 5 -I eth0 -S 10.0.0.254 10.0.0.254
```

<!-- PROFESSOR: confirmar a sintaxe do arping na imagem irc-lab. Alternativa: "arping -U -c 5 -I eth0 10.0.0.254" ou usar "arpspoof" se disponível. O -S força o IP de origem. -->

Na VM-2, confira se o MAC do gateway mudou:

```bash
# IRC-VM-2:
ip neigh show 10.0.0.254
```

**O que procurar:** o MAC do gateway agora é o da VM-3. O tráfego da VM-2 para fora passaria pelo atacante.

Limpe a cache ARP da VM-2 antes de continuar:

```bash
# IRC-VM-2:
ip neigh flush dev eth0
```

### Testar

| O que aconteceu | Era esperado? |
|---|---|
| O DHCP falso entregou gateway errado | Sim — o switch não distingue servidores |
| O ARP spoofing trocou o MAC do gateway na cache | Sim — o ARP não tem autenticação |

### Para pensar

1. O atacante precisa derrubar o servidor legítimo para o DHCP falso funcionar?

<details><summary>Resposta</summary>

Não. Basta responder antes do legítimo (ou esgotar o pool com Discovers falsos). O cliente fica com a primeira resposta que chegar.

</details>

2. O ARP spoofing enche a FDB? Em que ele difere do MAC flooding?

<details><summary>Resposta</summary>

Não. O ARP spoofing usa o MAC verdadeiro do atacante (ou um só MAC falso). Ele mira um host específico (o gateway), enquanto o MAC flooding inunda a tabela inteira para forçar broadcast.

</details>

---

## 2. Port security

**Objetivo:** limitar o número de MACs que o switch aprende em cada porta. Quando o limite é ultrapassado, o MAC excedente é descartado.

```mermaid
flowchart TB
    SW["SW-ACESSO<br/>limit-learning 2"]
    VM2["VM-2<br/>porta 2"]
    VM3["VM-3<br/>porta 4"]

    SW ---|"máx 2 MACs"| VM2
    SW ---|"máx 2 MACs"| VM3

    classDef sw fill:#3E6B9C,stroke:#1F3A5F,color:#fff
    classDef pc fill:#fff,stroke:#5F6B7A,color:#22272E
    class SW sw
    class VM2,VM3 pc
```

### 2.1 Configurar o limite

No switch, limite as portas de acesso a 2 MACs (um pelo host, um de margem):

```
# EXOS-VM:
configure ports 2 vlan Default limit-learning 2
configure ports 4 vlan Default limit-learning 2
configure ports 7 vlan Default limit-learning 2
```

<!-- PROFESSOR: confirmar a sintaxe com "vlan Default" na EXOS-VM 32.6. A documentação diz que o limit-learning exige a VLAN. -->

Verifique:

```
# EXOS-VM:
show fdb ports 2
show fdb ports 4
```

### 2.2 Testar o limite

Na VM-3, gere tráfego com vários MACs falsos usando o script da aula 8B:

```bash
# IRC-VM-3:
python3 /opt/mac_flooding.py --count 5 --interface eth0
```

<!-- PROFESSOR: confirmar se o mac_flooding.py está disponível em /opt/ na imagem irc-lab, ou copiar do cenário 8B. -->

No switch, confira quantos MACs apareceram na porta 4:

```
# EXOS-VM:
show fdb ports 4
show log
```

**O que procurar:** apenas 2 MACs na porta 4, mesmo que 5 tenham sido enviados. O log deve registrar a violação.

<!-- PROFESSOR: colar aqui a saída real de "show fdb ports 4" e "show log" -->

### Testar

| Teste | Resultado esperado |
|---|---|
| `show fdb ports 4` depois do flooding | No máximo 2 MACs |
| `show log` | Violação de limit-learning na porta 4 |
| Ping normal da VM-2 para VM-1 | Funciona (o MAC real é um só) |

### Para pensar

1. Se o atacante usar sempre o mesmo MAC falso (em vez de vários), o limit-learning barra o ataque?

<details><summary>Resposta</summary>

Não. Com um só MAC falso, o total na porta é 2 (o real + o falso), dentro do limite. O limit-learning protege contra MAC flooding (muitos MACs), não contra spoofing de um MAC.

</details>

### Não funcionou? Confira

- `configure ports 4 vlan Default limit-learning 2` deu erro → confirme que a porta está na VLAN `Default` (`show vlan`).
- O flooding não gerou nenhuma violação → a EXOS-VM pode não implementar limit-learning no plano de dados virtualizado. Nesse caso, observe o conceito e siga para a próxima parte.

---

## 3. DHCP snooping

**Objetivo:** marcar a porta do servidor DHCP como confiável. O switch descarta respostas DHCP vindas de qualquer outra porta.

```mermaid
flowchart TB
    SW["SW-ACESSO<br/>DHCP snooping"]
    VM1["VM-1<br/>porta 1<br/>trusted ✔"]
    VM2["VM-2<br/>porta 2"]
    VM3["VM-3<br/>porta 4<br/>untrusted ✘"]

    SW ---|"porta 1"| VM1
    SW ---|"porta 2"| VM2
    SW ---|"porta 4"| VM3

    classDef sw fill:#3E6B9C,stroke:#1F3A5F,color:#fff
    classDef trust fill:#2E7D5B22,stroke:#2E7D5B
    classDef untrust fill:#D98E0422,stroke:#D98E04
    classDef pc fill:#fff,stroke:#5F6B7A,color:#22272E
    class SW sw
    class VM1 trust
    class VM3 untrust
    class VM2 pc
```

### 3.1 Habilitar o snooping

```
# EXOS-VM:
enable ip-security dhcp-snooping vlan Default ports all violation-action drop-packet
```

Repare que **não há porta confiável para marcar**: o servidor DHCP legítimo é o próprio switch, não um host ligado a uma porta. As respostas do servidor nascem dentro do switch — não chegam por uma porta não confiável, então o snooping não as descarta. O `trust-for dhcp-server` só seria necessário se o servidor estivesse em outro equipamento, atrás de um uplink (veja *Para pensar*).

<!-- PROFESSOR: confirmar na EXOS-VM 32.6 que, com o snooping em "ports all" e o switch como servidor, a VM-2 ainda recebe endereço (as ofertas internas do switch não podem ser barradas pelo snooping). -->

Verifique:

```
# EXOS-VM:
show ip-security dhcp-snooping entries vlan Default
```

Ainda não há entradas (ninguém pediu DHCP depois de ligar o snooping).

### 3.2 Testar com o servidor legítimo

Na VM-2, peça um endereço:

```bash
# IRC-VM-2:
dhclient -r eth0
dhclient -v eth0
ip addr show eth0
ip route show default
```

**O que procurar:** a VM-2 recebeu endereço e o gateway é `10.0.0.254`.

No switch, confira que a binding table foi preenchida:

```
# EXOS-VM:
show ip-security dhcp-snooping entries vlan Default
```

**O que procurar:** uma entrada com o MAC da VM-2, o IP atribuído, porta 2, VLAN Default.

<!-- PROFESSOR: colar aqui a saída real de "show ip-security dhcp-snooping entries vlan Default" -->

### 3.3 Testar com o servidor falso

Na VM-3, suba o DHCP falso de novo:

```bash
# IRC-VM-3:
dnsmasq --no-daemon --interface=eth0 --dhcp-range=10.0.0.100,10.0.0.200,255.255.255.0,1h --dhcp-option=3,10.0.0.3 --log-dhcp --bind-interfaces --listen-address=10.0.0.3
```

Na VM-2, renove o endereço:

```bash
# IRC-VM-2:
dhclient -r eth0
dhclient -v eth0
ip route show default
```

**O que procurar:** o gateway é **sempre** `10.0.0.254`. O Offer da VM-3 foi descartado pelo switch.

No switch, confirme a violação:

```
# EXOS-VM:
show ip-security dhcp-snooping violations vlan Default
show log
```

<!-- PROFESSOR: colar aqui a saída real de "show ip-security dhcp-snooping violations vlan Default" -->

Pare o DHCP falso na VM-3 (`Ctrl+C`).

### Testar

| Teste | Resultado esperado |
|---|---|
| VM-2 recebe endereço do servidor legítimo | Sim — porta 1 é trusted |
| VM-2 recebe gateway `10.0.0.3` | **Não** — Offer da porta 4 descartado |
| Binding table tem entrada da VM-2 | Sim |
| Violations mostra descarte na porta 4 | Sim |

### Para pensar

1. Se o servidor DHCP estivesse em outro switch, acessível pelo tronco, o que precisaria mudar?

<details><summary>Resposta</summary>

A porta do tronco (uplink) também precisaria ser marcada como confiável. Sem isso, o switch descarta as respostas do servidor que chegam pelo tronco. É o erro mais comum de snooping.

</details>

2. O DHCP snooping barra o ARP spoofing?

<details><summary>Resposta</summary>

Não diretamente. Ele barra o DHCP falso e constrói a binding table, que é a base para o DAI barrar o ARP. Sem o snooping, o DAI não tem tabela para consultar.

</details>

### Não funcionou? Confira

- VM-2 não recebeu endereço nenhum → confira se o servidor DHCP do switch está ativo (`show dhcp-server`) e se o snooping em `ports all` não está barrando as próprias ofertas do switch (`show log`).
- O DHCP falso na VM-3 enviou Offer, mas o cliente não recebeu → o snooping está funcionando corretamente.
- `show ip-security dhcp-snooping entries` vazio depois do pedido legítimo → **ponto crítico para a Parte 4**: o DAI depende dessa tabela. Com o servidor DHCP interno, pode ser que o snooping não registre as concessões do próprio switch. Confira `show log`. Se a tabela não popular, a Parte 4 só funciona com entradas estáticas (veja o aviso lá).

---

## 4. DAI

**Objetivo:** com o snooping ativo, ligar o DAI para barrar ARPs falsos. O switch confere o remetente do ARP contra a binding table.

**Pré-requisito:** o snooping da Parte 3 deve estar ativo e a VM-2 deve ter uma entrada na binding table.

```mermaid
flowchart TB
    SW["SW-ACESSO<br/>DHCP snooping + DAI"]
    VM2["VM-2<br/>porta 2<br/>na binding table"]
    VM3["VM-3<br/>porta 4<br/>ARP falso → descartado"]
    VM4["VM-4<br/>porta 7<br/>IP fixo (sem entrada)"]

    SW ---|"porta 2"| VM2
    SW ---|"porta 4"| VM3
    SW ---|"porta 7"| VM4

    classDef sw fill:#3E6B9C,stroke:#1F3A5F,color:#fff
    classDef ok fill:#2E7D5B22,stroke:#2E7D5B
    classDef blocked fill:#D98E0422,stroke:#D98E04
    classDef warn fill:#D98E0422,stroke:#D98E04
    class SW sw
    class VM2 ok
    class VM3 blocked
    class VM4 warn
```

### 4.1 Confirmar a binding table

Antes de ligar o DAI, confirme que a VM-2 tem entrada:

```
# EXOS-VM:
show ip-security dhcp-snooping entries vlan Default
```

Se a VM-2 não tiver entrada, peça um endereço novamente (`dhclient -v eth0` na VM-2).

<!-- PROFESSOR: ponto a validar na bancada — como o servidor DHCP é o próprio switch, confirme que a concessão da VM-2 aparece aqui. Se a tabela ficar vazia, o DAI barraria TODO ARP legítimo; nesse caso, crie entradas estáticas para a VM-2 (como se faz com a VM-4 no passo 4.5) ou volte a usar um container como servidor. -->

### 4.2 Ver o ataque sem DAI

Na VM-2, confirme o MAC do gateway:

```bash
# IRC-VM-2:
ping -c 1 10.0.0.254
ip neigh show 10.0.0.254
```

Na VM-3, envie ARP falso:

```bash
# IRC-VM-3:
arping -U -c 5 -I eth0 -S 10.0.0.254 10.0.0.254
```

Na VM-2, confira se o MAC mudou:

```bash
# IRC-VM-2:
ip neigh show 10.0.0.254
```

**O que procurar:** o MAC do gateway mudou para o da VM-3 — o ataque funciona porque o DAI ainda não está ligado.

Limpe a cache:

```bash
# IRC-VM-2:
ip neigh flush dev eth0
```

### 4.3 Ligar o DAI

```
# EXOS-VM:
enable ip-security arp validation vlan Default ports 2,4,7 violation-action drop-packet
```

<!-- PROFESSOR: confirmar a sintaxe na EXOS-VM 32.6. O DAI exige o DHCP snooping habilitado. -->

### 4.4 Repetir o ataque com DAI ativo

Na VM-2, popule a cache de novo:

```bash
# IRC-VM-2:
ping -c 1 10.0.0.254
ip neigh show 10.0.0.254
```

Anote o MAC (deve ser o MAC real do EXOS-VM).

Na VM-3, repita o ARP falso:

```bash
# IRC-VM-3:
arping -U -c 5 -I eth0 -S 10.0.0.254 10.0.0.254
```

Na VM-2, confira:

```bash
# IRC-VM-2:
ip neigh show 10.0.0.254
```

**O que procurar:** o MAC do gateway **não mudou**. O ARP falso foi descartado pelo switch.

No switch, confirme:

```
# EXOS-VM:
show ip-security arp validation vlan Default
show log
```

<!-- PROFESSOR: colar aqui a saída real de "show log" mostrando a violação de ARP validation -->

### 4.5 O problema do IP fixo

A VM-4 tem IP fixo (`10.0.0.50`) e não passou pelo DHCP: ela não tem entrada na binding table. Teste:

```bash
# IRC-VM-4:
ping -c 2 10.0.0.254
```

**O que procurar:** o ping **não funciona** — os ARPs da VM-4 são descartados pelo DAI porque não há entrada.

Agora crie uma associação estática para a VM-4:

```
# EXOS-VM:
configure ip-security dhcp-bindings add ip 10.0.0.50 mac <MAC-da-VM-4> vlan Default server-port 1 client-port 7 lease-time 0
```

<!-- PROFESSOR: substituir <MAC-da-VM-4> pelo MAC real. Obtenha com "show fdb ports 7" ou "ip link show eth0" na VM-4. O lease-time 0 torna a associação estática (permanente). Com o servidor DHCP agora no próprio switch, confirmar na 32.6 qual valor de "server-port" o comando aceita (não há mais porta de servidor física). -->

Repita o ping:

```bash
# IRC-VM-4:
ping -c 2 10.0.0.254
```

**O que procurar:** agora funciona — o DAI aceita os ARPs da VM-4 porque há uma entrada estática.

### Testar

| Teste | Resultado esperado |
|---|---|
| ARP falso da VM-3 sem DAI | Cache da VM-2 envenenada |
| ARP falso da VM-3 com DAI | Cache da VM-2 intacta |
| `show log` depois do ataque com DAI | Violação de ARP validation na porta 4 |
| Ping da VM-4 (IP fixo) sem entrada estática | Falha — ARPs descartados |
| Ping da VM-4 depois de criar a entrada estática | Funciona |

### Para pensar

1. O DAI sozinho, sem snooping, funcionaria?

<details><summary>Resposta</summary>

Não. O DAI confere o ARP contra a binding table, que é construída pelo snooping. Sem snooping, a tabela está vazia e o DAI descarta tudo (inclusive tráfego legítimo).

</details>

2. Por que a impressora (IP fixo) parou de funcionar quando o DAI foi ligado? Qual a solução mais sustentável a longo prazo?

<details><summary>Resposta</summary>

Porque ela não passou pelo DHCP e não tem entrada na binding table. A solução mais sustentável é usar **reserva de IP no DHCP** em vez de IP fixo: a impressora faz DHCP normalmente e sempre recebe o mesmo IP, mas o snooping registra a associação automaticamente. A entrada estática funciona, mas é mais uma configuração para manter.

</details>

### Não funcionou? Confira

- `enable ip-security arp validation` deu erro → o snooping precisa estar habilitado primeiro.
- O ARP spoofing ainda funciona com DAI ativo → `show ip-security arp validation vlan Default` lista as portas? Se não, o comando não aplicou. Na EXOS-VM, pode não funcionar no plano de dados virtualizado.
- A VM-4 continua sem funcionar depois da entrada estática → confira o MAC com `show fdb ports 7` e compare com o que está na entrada.

---

## 5. Limpeza

Desfaça tudo para deixar o cenário limpo:

```
# EXOS-VM:
disable ip-security arp validation vlan Default ports 2,4,7
disable ip-security dhcp-snooping vlan Default ports all
configure ports 2 vlan Default unlimited-learning
configure ports 4 vlan Default unlimited-learning
configure ports 7 vlan Default unlimited-learning
delete ip-security dhcp-bindings ip 10.0.0.50 vlan Default
disable dhcp ports 2 vlan Default
```

<!-- PROFESSOR: confirmar a sintaxe de desabilitação na EXOS-VM 32.6. Se quiser zerar também o escopo do servidor, confira se há "unconfigure vlan Default dhcp-address-range". -->

Nos containers, pare qualquer `dnsmasq` que ainda esteja rodando (`Ctrl+C` ou `killall dnsmasq`).

---

## Resumo dos comandos

### EXOS-VM

| Para… | Comando |
|---|---|
| Configurar o switch como servidor DHCP | `configure vlan Default ipaddress <ip>/<prefixo>` + `configure vlan Default dhcp-address-range <ini> - <fim>` + `configure vlan Default dhcp-options default-gateway <gw>` + `enable dhcp ports <p> vlan Default` |
| Parar o servidor DHCP | `disable dhcp ports <p> vlan Default` |
| Limitar MACs por porta | `configure ports <p> vlan Default limit-learning <N>` |
| Desfazer o limite | `configure ports <p> vlan Default unlimited-learning` |
| Habilitar DHCP snooping | `enable ip-security dhcp-snooping vlan Default ports all violation-action drop-packet` |
| Marcar porta como confiável | `configure trusted-ports <p> trust-for dhcp-server` |
| Desmarcar porta confiável | `unconfigure trusted-ports <p> trust-for dhcp-server` |
| Ver binding table | `show ip-security dhcp-snooping entries vlan Default` |
| Ver violações de snooping | `show ip-security dhcp-snooping violations vlan Default` |
| Habilitar DAI | `enable ip-security arp validation vlan Default ports <lista> violation-action drop-packet` |
| Desabilitar DAI | `disable ip-security arp validation vlan Default ports <lista>` |
| Associação estática (IP fixo) | `configure ip-security dhcp-bindings add ip <IP> mac <MAC> vlan Default server-port 1 client-port <p> lease-time 0` |
| Ver log de violações | `show log` |

### Containers Linux

| Para… | Comando |
|---|---|
| Pedir IP por DHCP | `dhclient -v eth0` |
| Liberar o IP | `dhclient -r eth0` |
| Ver endereço e gateway | `ip addr show eth0` / `ip route show default` |
| Ver cache ARP | `ip neigh` |
| Limpar cache ARP | `ip neigh flush dev eth0` |
| Subir DHCP falso | `dnsmasq --no-daemon --interface=eth0 --dhcp-range=... --dhcp-option=3,<gw-falso> ...` |
| ARP spoofing | `arping -U -c 5 -I eth0 -S <IP-alvo> <IP-alvo>` |
