# A rede da universidade

Este é o levantamento da rede como ela funciona hoje, feito a partir do que contou quem a opera. É daqui que a equipe parte para montar a bancada. O que está escrito aqui já existe e não se discute nesta fase; o que não está escrito é decisão de vocês (ver [O que fica com a equipe](#o-que-fica-com-a-equipe)).

> Imporante :
> - **Memória:** são quatro EXOS, então reservem pelo menos 4 a 5 GB para a GNS3 VM.
> - **Antes de fechar o projeto:** rodem `save configuration` em cada roteador, senão a configuração se perde.

## Como o campus está organizado

O campus é dividido em **regiões**, e cada região tem um roteador no **núcleo**. Os roteadores do núcleo estão ligados uns aos outros por fibra e formam **uma rede só**: estão todos no mesmo segmento, cada um com um endereço nele. Na bancada ficam três regiões, com os roteadores em triângulo.

```mermaid
flowchart TB
    PROV["PROVEDOR<br/>(a internet)"]
    subgraph N["Núcleo: uma rede só"]
        RG1["RG-1<br/>região 1"]
        RG2["RG-2<br/>região 2"]
        RG3["RG-3<br/>região 3"]
    end
    PC21["PC-21<br/>prédio 21"]
    PR31["PR-31<br/>roteador do prédio 31"]
    PC31["PC-31<br/>prédio 31"]

    PROV ---|"saída"| RG1
    RG1 ---|"fibra"| RG2
    RG1 ---|"fibra"| RG3
    RG2 -.-|"fibra de reserva"| RG3
    RG2 --- PC21
    RG3 ---|"distribuição da região 3"| PR31
    PR31 --- PC31

    classDef rt fill:#3E6B9C,stroke:#1F3A5F,color:#fff
    classDef pr fill:#D98E04,stroke:#8A5A00,color:#fff
    classDef pc fill:#ffffff,stroke:#3E6B9C
    class RG1,RG2,RG3 rt
    class PR31 pr
    class PROV,PC21,PC31 pc
```

O triângulo tem um cabo a mais do que o necessário. O cabo entre as regiões 2 e 3 é de **reserva**: não carrega tráfego enquanto os outros dois estão bons (ativos e operacionais) e passa a carregar sozinho, sem ninguém mexer, quando um deles cai.

Entre os roteadores do núcleo, o roteamento é dinâmico, com **RIP versão 2**. A única saída para a internet fica na **região 1**, num enlace com o provedor.

Cada **prédio** tem a sua rede e um roteador próprio. É um equipamento simples, administrado pelo pessoal do prédio, e não participa do protocolo do núcleo: para ele, tudo o que não é do prédio sai pela região. Os roteadores dos prédios de uma região ficam numa rede que eles dividem com o roteador da região, a **distribuição** da região.

Na bancada, o prédio 31 (região 3) está completo, com o seu roteador. O prédio 21 (região 2) está simplificado: para economizar memória, a rede dele fica ligada direto no roteador da região.

### A bancada (gns3)

O projeto do GNS3 já vem com todos os cabos ligados e nenhuma configuração. Cada PC representa todos os computador

| Na bancada | Equipamento | Papel |
|---|---|---|
| RG-1, RG-2, RG-3 | EXOS | o roteador do núcleo de cada região |
| PR-31 | EXOS | o roteador do prédio 31 (no campus, um equipamento bem mais simples) |
| PROVEDOR | VPCS | um computador do lado do provedor: faz o papel da internet |
| PC-21, PC-31 | VPCS | os computadores dos prédios 21 e 31 |

#### Mapa de portas

| Equipamento | Porta | Ligada a | O que é |
|---|---|---|---|
| RG-1 | 1 | RG-2, porta 1 | fibra do núcleo |
| RG-1 | 2 | RG-3, porta 1 | fibra do núcleo |
| RG-1 | 3 | PROVEDOR | a saída |
| RG-2 | 2 | RG-3, porta 2 | fibra de **reserva** |
| RG-2 | 3 | PC-21 | o prédio 21 |
| RG-3 | 3 | PR-31, porta 1 | a distribuição da região 3 |
| PR-31 | 2 | PC-31 | o prédio 31 |

O cabo de reserva vem **suspenso** no projeto. Religuem quando o núcleo estiver pronto para ele.

## Endereçamento

A universidade usa o bloco `10.60.0.0/16`, com um plano que vale para o campus inteiro:

- **Núcleo:** `10.60.0.0/24`. O roteador da região *r* fica com o endereço `.r`.
- **Distribuição:** a região *r* usa a *r*-ésima `/27` de `10.60.1.0/24`. O roteador da região fica com o primeiro endereço útil, e os roteadores dos prédios com os seguintes.
- **Prédios:** o prédio *n* da região *r* usa `10.60.(10r+n).0/24`, sempre com o gateway no `.254`. O prédio 31 é o prédio 1 da região 3.
- **Saída:** o provedor entregou o enlace `203.0.113.0/30` e ficou com o `.1`. Do lado dele, o bloco da universidade já aponta para o RG-1.

Na bancada, isso dá:

| Rede | Prefixo | Endereços |
|---|---|---|
| Núcleo | `10.60.0.0/24` | RG-1 `.1`, RG-2 `.2`, RG-3 `.3` |
| Saída | `203.0.113.0/30` | PROVEDOR `.1`, RG-1 `.2` |
| Distribuição da região 3 | `10.60.1.64/27` | RG-3 `.65`, PR-31 `.66` |
| Prédio 21 | `10.60.21.0/24` | gateway `.254` no RG-2, PC-21 `.10` |
| Prédio 31 | `10.60.31.0/24` | gateway `.254` no PR-31, PC-31 `.10` |

O PROVEDOR usa o RG-1 como gateway.

## O que fica com a equipe

O levantamento **não diz como a rede faz o que faz**. Isso é com vocês, e cada escolha precisa estar justificada na apresentação:

- como o cabo de reserva fica fora do caminho em operação normal e entra sozinho na falha;
- em quais interfaces o RIP fala, e o que cada roteador anuncia;
- como as redes dos prédios ficam conhecidas no núcleo, já que os roteadores dos prédios não falam RIP;
- como a saída para a internet chega às três regiões;
- os nomes e os IDs das VLANs, seguindo uma regra única escrita por vocês (sem acento nem espaço nos nomes; sem os IDs 1 e 4095, reservados no EXOS).
