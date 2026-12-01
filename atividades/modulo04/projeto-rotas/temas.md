# Os temas

Toda equipe monta a mesma rede e passa nos mesmos testes. Além disso, cada uma investiga **uma pergunta** sobre essa rede e a responde na apresentação, com um experimento feito na bancada. Os temas são escolhidos em sala, e cada um tem um número de vagas.

| Tema                                              | Vagas |
| ------------------------------------------------  | ----- |
| [A1 - O protocolo](#o-protocolo)                       | 1     |
| [A2 - Segurança](#segurança)                           | 1     |

| Tema                                              | Vagas |
| ------------------------------------------------  | ----- |
| [C1 - O cabo do núcleo](#o-cabo-do-núcleo)             | 2     |
| [C2 - A saída](#a-saída)                               | 2     |
| [C3 - Um roteador do núcleo](#um-roteador-do-núcleo)   | 2     |
| [C4 - Sem protocolo](#sem-protocolo)                   | 2     |


Responder bem é mostrar: montar um experimento que qualquer pessoa da turma consiga repetir, medir, e explicar o resultado. As equipes que dividem um tema trabalham separadas e apresentam uma depois da outra, e a turma compara as duas respostas.


## Para todas as equipes

Uma pergunta vai aparecer em todas as apresentações: **e se a universidade tivesse sete regiões e quarenta prédios?** O que mudaria no que vocês fizeram, no plano de endereçamento, nas tabelas e no protocolo?


## Apresentações

Apresentações bases

### O protocolo

**O que o RIP manda, quando e para quem?** Ninguém na turma teve aula de RIP, e esta equipe é quem vai apresentá-lo, a partir do que ele faz na rede de vocês. Capturem o tráfego do protocolo no núcleo e mostrem o que vai dentro de uma mensagem, de quanto em quanto tempo ela sai e para onde. Mostrem também o que muda da versão 1 para a 2, e por que a rede da universidade usa a 2. A apresentação de vocês abre o dia e dá às outras equipes o vocabulário do protocolo.


### Segurança

Expliquem implicações e limitações de segurança do protocolo.

**O pessoal de um prédio administra o próprio roteador. Ele consegue desviar o tráfego do campus?** 

> **É possivel demonstrar** mas aqui é extra
>
> Dica : Usem o PR-31 como o roteador de um prédio mal-intencionado, ou só mal configurado, e mostrem até onde ele consegue chegar. Depois, mostrem uma defesa que funciona no equipamento que vocês têm, e o que ela não resolve.


## Cenários

Cenarios que seram demonstrados

### O cabo do núcleo

**Quando uma fibra do núcleo cai, quem percebe e quem resolve?** O teste de corte da base já mede quanto tempo a rede fica sem caminho. Especifiquem em que camada a falha é resolvida, o que o RIP fica sabendo dela e por que o número que vocês mediram é esse. Comparem com os números que a turma mediu na aula de STP.

### A saída

**Quando o enlace do provedor cai, o que as outras regiões ficam sabendo, e quando?** Derrubem a saída e acompanhem, nas regiões 2 e 3, o que acontece com o caminho para a internet: se ele some, quando some, e o que acontece enquanto isso com quem tenta sair. A forma como vocês configuraram a saída muda a resposta: mostrem pelo menos duas e comparem.

### Um roteador do núcleo

**Quando um roteador do núcleo desliga, quanto tempo os outros levam para esquecer as redes dele?** Desliguem um roteador do núcleo e acompanhem as tabelas dos outros dois até a rede ficar coerente de novo, medindo cada etapa. Depois, encurtem esse tempo e mostrem o que isso custa.

### Sem protocolo

**E se essa rede não tivesse protocolo de roteamento nenhum?** Montem a mesma rede, com os mesmos requisitos, só com rotas estáticas, inclusive a de reserva. Passem nos testes de aceite e repitam o teste de corte. Contem quantas rotas vocês escreveram e quantas teriam de escrever num campus de sete regiões. Por fim, testem as falhas dos outros temas: onde a rota estática se sai bem e onde ela não percebe nada?




