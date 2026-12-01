# A rede de uma universidade


Uma universidade montou, há alguns anos, a rede que liga os prédios do seu campus. Quem fez o projeto já não está lá, e a documentação se perdeu. A rede continua funcionando, mas ninguém sabe ao certo como, e a administração de TI quer entendê-la antes de mexer em qualquer coisa. A equipe de vocês foi chamada para reconstruí-la em bancada.

> **Ordem de serviço**
>
> - **Escopo:** montar em bancada a rede descrita no [levantamento](rede.md), provar que ela funciona, investigar uma pergunta sobre ela e apresentar o resultado
> - Esta fase usa **RIP** e rotas estaticas

**Importante** : O RIP não terá aula própria: estudá-lo faz parte do trabalho. As fontes são o RFC 2453 e a documentação do EXOS (os comandos começam com `configure rip` e `enable rip`). Os testes de corte seguem o que fizemos nas aulas de STP e de rotas estáticas.

<!-- | Etapa | O que a equipe faz |
|---|---|
| [1. Montagem](#etapa-1-montagem) | Configura a rede do levantamento na bancada |
| [2. Testes de aceite](#etapa-2-testes-de-aceite) | Prova que a rede funciona, inclusive na falha |
| [3. O tema](#etapa-3-o-tema) | Investiga uma pergunta sobre a rede |
| [4. Apresentação](#etapa-4-apresentação) | Mostra a rede e a resposta em 10 minutos | -->

## Etapa 1: ambiente

Tudo o que se sabe da rede está no [levantamento](rede.md): como o campus se organiza, o diagrama da bancada, o mapa de portas, o plano de endereçamento e a lista do que fica a cargo da equipe. Leiam o levantamento inteiro antes de configurar o primeiro roteador.

A bancada é o projeto [`gns3/projeto-rotas.gns3project`](gns3/projeto-rotas.gns3project). Os cabos já estão ligados, e nenhum equipamento vem configurado. A instalação do GNS3, da EXOS-VM e do VPCS está no [tutorial da disciplina](../../docs/README.md).

## Etapa 2: testes de aceite

A rede só é dada como pronta quando passa em todos os testes abaixo.

| # | Teste | Resultado esperado |
|--:|---|---|
| 1 | Cada PC pinga o seu gateway | responde |
| 2 | O PC-21 pinga o PC-31 | responde |
| 3 | O PC-21 e o PC-31 pingam o PROVEDOR | respondem |
| 4 | `show iproute` nos três roteadores do núcleo | as redes dos dois prédios e o caminho para a internet aparecem, e a equipe sabe dizer de onde veio cada rota |
| 5 | Em operação normal, o cabo de reserva | não carrega tráfego, e a equipe sabe mostrar isso |
| 6 | O teste de corte | o PC-31 volta a alcançar o PROVEDOR depois do corte e depois da religação |

**O teste de corte** é feito do mesmo jeito por todas as equipes, para que os números possam ser comparados entre si. Deixem um ping contínuo do PC-31 para o PROVEDOR e suspendam o cabo entre o RG-1 e o RG-3 (botão direito no cabo, *Suspend*). Contem os pings perdidos até o caminho voltar. Religuem o cabo (*Resume*) e contem de novo. Repitam três vezes e guardem os seis números.

## Etapa 3: o tema

Cada equipe escolhe, em sala, uma pergunta sobre a rede e a responde com um experimento na bancada. Os temas, as vagas e o que cada um pede estão em [temas.md](temas.md).

## Etapa 4: apresentação

Cada equipe tem **10 minutos**, com demonstração na bancada. A ordem segue a da [lista de temas](temas.md): o protocolo abre o dia, porque dá o vocabulário às outras equipes, e a segurança fecha.

Os slides mostram:

1. **A rede de vocês** sobre o diagrama da bancada: as VLANs, onde o roteamento é dinâmico e onde é estático, e como o cabo de reserva funciona.
2. **Os números do teste de corte**, com uma explicação para eles.
3. **O tema:** a pergunta, o experimento, o resultado e o que ele quer dizer.
4. **O que vocês mudariam**, se a rede fosse de vocês.

Em todas as apresentações vai aparecer a mesma pergunta: e se fossem sete regiões e quarenta prédios?

## Entrega

A entrega é um único arquivo `entrega-<equipe>.zip`, enviado pelo SIGAA:

```
entrega-<equipe>.zip
├── projeto-rotas.gns3project     projeto GNS3 exportado
├── apresentacao.pdf              os slides
└── config/                       configuração de cada roteador
    ├── rg-1.txt
    ├── rg-2.txt
    ├── rg-3.txt
    └── pr-31.txt
```

- **O projeto:** rodem `save configuration` nos quatro roteadores e exportem em **File → Export portable project**, sem *Include base images*.
- **A configuração:** a saída de `show configuration` de cada roteador, num arquivo com o nome dele em minúsculas. Rodem `disable clipaging` antes, para a saída vir inteira.
- **Uso de IA:** declarem, com o link ou o histórico.