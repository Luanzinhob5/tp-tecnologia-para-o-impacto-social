# Tecnologia para o Impacto Social

Trabalho prático de **Programação Orientada a Objetos** (FAESA): três
protótipos de terminal ligados aos Objetivos de Desenvolvimento Sustentável
(ODS) da ONU.

| Solução | O que faz | ODS | Classes |
| --- | --- | --- | --- |
| [Empresta+](#empresta) | Empréstimo comunitário de equipamentos de saúde | 3, 10 e 12 | 9 |
| [Xepa Solidária](#xepa-solidária) | Excedente de feiras livres para cozinhas comunitárias | 2 e 12 | 10 |
| [Olho d'Água](#olho-dágua) | Ocorrências de água e saneamento com prioridade | 6 e 11 | 9 |

## Como executar

Requer Python 3.10 ou superior. Não há dependências para instalar. Os
comandos devem ser executados na raiz do repositório. No Windows, use `py`
no lugar de `python3`.

```bash
python3 -m empresta_mais.main
python3 -m xepa_solidaria.main
python3 -m olho_dagua.main
```

Cada comando abre um menu com dados de exemplo. Com `--demo`, o programa
percorre o fluxo completo sozinho, incluindo regras que bloqueiam operações:

```bash
python3 -m empresta_mais.main --demo
```

Os dados ficam somente em memória e são perdidos ao sair.

### Testes

```bash
python3 -m unittest -v
```

Além das regras de negócio, os testes conferem se classes, métodos e herança
do código continuam iguais aos dos diagramas.

## Empresta+

**Problema:** muitas famílias precisam por pouco tempo de cadeira de rodas,
muleta ou cama hospitalar e não podem comprar, enquanto há itens parados em
outras casas.

**Como funciona:** o doador entrega o equipamento, um voluntário higieniza,
o beneficiário pega emprestado por um prazo e devolve. O item devolvido volta
para a higienização antes de ser emprestado de novo.

| Conceito | Onde está |
| --- | --- |
| Herança | `CadeiraDeRodas`, `Muleta` e `CamaHospitalar` herdam de `Equipamento` |
| Polimorfismo | `prazo_maximo_dias()`, `protocolo_higienizacao()` e `detalhes()` |
| Encapsulamento | O status só muda por `emprestar()`, `devolver()` e `liberar()` |
| Composição | `Equipamento` cria seus registros de `Higienizacao` |
| Agregação | `BancoComunitario` reúne equipamentos criados fora dele |

![Diagrama de classes do Empresta+](diagramas/empresta_mais.png)

## Xepa Solidária

**Problema:** alimento bom sobra no fim das feiras enquanto cozinhas
comunitárias têm falta.

**Como funciona:** o feirante registra o excedente, a cozinha reserva parte
do lote (os mais próximos de vencer aparecem primeiro), um voluntário com
veículo adequado transporta e a entrega é confirmada.

| Conceito | Onde está |
| --- | --- |
| Herança | Três perfis herdam de `Usuario`; `Hortifruti` e `Preparado`, de `Alimento` |
| Polimorfismo | `resumo_painel()`, `horas_ate_vencer()` e `orientacao()` |
| Encapsulamento | O peso do lote só muda por `retirar()` e `estornar()` |
| Composição | `CentralDeColeta` cria os lotes e as reservas |
| Agregação | A central reúne usuários; o lote recebe um alimento pronto |

![Diagrama de classes da Xepa Solidária](diagramas/xepa_solidaria.png)

## Olho d'Água

**Problema:** vazamentos, esgoto a céu aberto e falta de água demoram a ser
atendidos em comunidades carentes.

**Como funciona:** o morador registra o problema e recebe um protocolo; a
equipe inicia e conclui o atendimento; a fila é ordenada pela prioridade e
as ocorrências fora do prazo são destacadas.

| Conceito | Onde está |
| --- | --- |
| Herança | `Vazamento`, `EsgotoAberto` e `FaltaDeAgua` herdam de `Ocorrencia` |
| Polimorfismo | `calcular_prioridade()` e `prazo_atendimento_horas()` |
| Encapsulamento | O status segue aberta → em atendimento → resolvida |
| Composição | `Ocorrencia` cria sua `Localizacao` e seu histórico |
| Agregação | `CentralDeAtendimento` reúne equipes e ocorrências |

![Diagrama de classes do Olho d'Água](diagramas/olho_dagua.png)

## Estrutura

```text
comum/             exceções e funções de menu usadas pelas três soluções
empresta_mais/     models.py (classes) e main.py (terminal)
xepa_solidaria/    models.py e main.py
olho_dagua/        models.py e main.py
diagramas/         fontes .drawio e imagens .png
tests/             testes com unittest
docs/              texto da entrega e roteiro do vídeo
```

Os diagramas são editados no [draw.io](https://app.diagrams.net). Após uma
alteração, exporte novamente a imagem em **Arquivo > Exportar como > PNG**,
com zoom de 200%, mantendo o mesmo nome.

Sobre o encapsulamento em Python: o prefixo `_` e as `@property` somente de
leitura indicam que o estado deve ser alterado pelos métodos da classe. É uma
convenção da linguagem, não um bloqueio absoluto.

## Limitações

Protótipos acadêmicos, sem banco de dados, autenticação, interface gráfica ou
envio de notificações. Nomes e telefones dos exemplos são fictícios. Os prazos
de validade, empréstimo e atendimento são valores ilustrativos, não normas
sanitárias ou técnicas.
