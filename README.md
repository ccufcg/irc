# Interconexão de Redes de Computadores (IRC)

Repositório público da disciplina **Interconexão de Redes de Computadores**, do curso de Ciência da Computação da Universidade Federal de Campina Grande (UFCG / CEEI / UASC). Carga horária de 60h, 4 créditos.

Aqui ficam as atividades práticas, os roteiros das demonstrações de aula e os tutoriais do ambiente de laboratório (GNS3).

## Por onde começar

1. **Prepare o ambiente.** Siga o [tutorial de instalação do GNS3 e dos appliances](atividades/docs/README.md). Isso é feito uma única vez, antes do primeiro laboratório.
2. **Acompanhe as atividades.** A lista de atividades, com status e link para cada enunciado, está em [atividades/](atividades/README.md).
3. **Reveja as aulas.** Os roteiros para reproduzir em casa as demonstrações feitas em sala estão em [roteiros/](roteiros/README.md).

## Conteúdo do repositório

| Pasta | O que tem |
|---|---|
| [`atividades/docs/`](atividades/docs/README.md) | Tutoriais de instalação e uso do ambiente (GNS3, IRC-Lab, EXOS) |
| [`atividades/`](atividades/README.md) | Enunciados das atividades práticas e projetos avaliativos, organizados por módulo |
| [`roteiros/`](roteiros/README.md) | Roteiros passo a passo das demonstrações de aula e os cenários do GNS3 para importar |

## Módulos da disciplina

| Módulo | Título | Assuntos |
|---|---|---|
| 01 | Revisão de Conceitos | OSI x TCP/IP; endereçamento IPv4 e roteamento; sinalização (baud, Nyquist, Shannon); multiplexação |
| 02 | Cabeamento Estruturado e Infraestrutura Física | Normas (NBR 14565, TIA-568); cabeamento metálico e óptico; transceivers; GPON; projeto de cabeamento |
| 03 | Interconexão de Camada 2 | Switches e domínios de colisão/broadcast; VLANs e 802.1Q; LACP; Spanning Tree; ACL, port security, DHCP snooping, DAI; 802.1X |
| 04 | Roteamento | ARP, IP, TCP/UDP; tabela de roteamento; RIP; OSPF; multicast |
| 05 | BGP e Interconexão entre Domínios | Sistemas autônomos; atributos e políticas BGP; trânsito, peering e IX.br; hijacking, RPKI, RTBH |
| 06 | QoS e Engenharia de Tráfego | QoS (marcação, policing/shaping, filas, DiffServ); MPLS; SD-WAN |
| 07 | VPN | Túneis site-to-site e acesso remoto; IPsec e IKEv2; WireGuard |
| 08 | IPv6 e NAT | Endereçamento IPv6, NDP, SLAAC, DHCPv6; mecanismos de transição; NAT44 e CGNAT |

## Licença

O material deste repositório é distribuído sob a licença [GPL-3.0](LICENSE).
