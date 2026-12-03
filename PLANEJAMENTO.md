# Planejamento: Tecnologia para o Impacto Social (POO, 10 pontos)

Trabalho individual. Fonte: `Enunciado - Trabalho Único (10 pontos).html`.

## 1. O que precisa ser entregue

- [ ] Três soluções distintas, cada uma com problema, ODS e descrição do sistema
      (usuários, funcionamento e sustentabilidade social, econômica e ambiental)
- [ ] Três diagramas de classes UML, com no mínimo 7 classes cada
- [ ] Três protótipos executáveis, coerentes com os diagramas
- [ ] Repositório público no GitHub com README
- [ ] Vídeo de 3 a 5 minutos
- [ ] PDF com nome, matrícula, link do repositório, link do vídeo, textos e diagramas

| Critério | Pontos |
| --- | --- |
| Protótipo funcional e GitHub | 3,0 |
| Modelagem orientada a objetos | 2,5 |
| Vídeo explicativo | 2,0 |
| Alinhamento social e criatividade | 1,5 |
| Organização e formatação | 1,0 |

## 2. Soluções propostas

As ideias fogem dos exemplos do enunciado ou os adaptam, porque originalidade vale nota.

### A. Empresta+ (ODS 3, 10 e 12)

**Problema:** famílias de baixa renda precisam de cadeira de rodas, muleta ou cama
hospitalar por pouco tempo e não podem comprar, enquanto outras têm esses itens parados.

**Sistema:** banco comunitário de empréstimo. Doadores cadastram equipamentos,
voluntários higienizam, beneficiários solicitam e devolvem.
**Usuários:** doadores, beneficiários e voluntários de uma associação de bairro.

Classes (9): `Equipamento` (abstrata), `CadeiraDeRodas`, `Muleta`, `CamaHospitalar`,
`Doador`, `Beneficiario`, `Emprestimo`, `Higienizacao`, `BancoComunitario`.

- Herança: três tipos de `Equipamento`.
- Polimorfismo: `prazo_maximo_dias()` e `protocolo_higienizacao()`.
- Encapsulamento: o status do equipamento só muda por `emprestar()`, `devolver()` e `liberar()`.
- Relações: composição `Equipamento` → `Higienizacao`; agregação
  `BancoComunitario` → `Equipamento`; associação `Emprestimo` → `Beneficiario`.

### B. Xepa Solidária (ODS 2 e 12)

**Problema:** sobra alimento bom no fim das feiras livres enquanto cozinhas
comunitárias têm falta.

**Sistema:** o feirante registra o excedente, a cozinha reserva por urgência de
validade e um voluntário faz o transporte.
**Usuários:** feirantes, cozinhas comunitárias e voluntários.

Classes (10): `Usuario` (abstrata), `Feirante`, `CozinhaComunitaria`, `Voluntario`,
`Alimento` (abstrata), `Hortifruti`, `Preparado`, `Lote`, `Reserva`, `CentralDeColeta`.

- Herança: usuários e alimentos.
- Polimorfismo: `horas_ate_vencer()` e `resumo_painel()`.
- Encapsulamento: o peso disponível do lote não pode ser alterado diretamente nem ficar negativo.
- Relações: composição `Lote` → `Alimento`; agregação `CentralDeColeta` → `Usuario`;
  associação `Reserva` → `Lote`.

### C. Olho d'Água (ODS 6 e 11)

**Problema:** vazamentos e falta de saneamento demoram a ser atendidos em
comunidades carentes.

**Sistema:** o morador registra a ocorrência e recebe um protocolo, a equipe
atualiza o status e o gestor vê a fila por prioridade.
**Usuários:** moradores, equipe de manutenção e gestor.

Classes (9): `Morador`, `EquipeManutencao`, `Localizacao`, `Ocorrencia` (abstrata),
`Vazamento`, `EsgotoAberto`, `FaltaDeAgua`, `Atualizacao`, `CentralDeAtendimento`.

- Herança: três tipos de `Ocorrencia`.
- Polimorfismo: `calcular_prioridade()` e `prazo_atendimento_horas()`.
- Encapsulamento: o status segue a ordem aberta → em atendimento → resolvida.
- Relações: composição `Ocorrencia` → `Atualizacao` e `Localizacao`; agregação
  `CentralDeAtendimento` → `EquipeManutencao`; associação `Ocorrencia` → `Morador`.

O enunciado exige herança em apenas uma solução. As três usam herança,
polimorfismo e encapsulamento para facilitar a avaliação e a explicação no vídeo.

## 3. Decisões técnicas

- Python 3.10+ com apenas a biblioteca padrão, como no trabalho anterior da disciplina.
- Menu interativo no terminal, com dados de exemplo já carregados.
- Dados somente em memória: o enunciado pede protótipo, não persistência.
- `abc` para classes abstratas, `@property` e atributos privados para encapsulamento,
  type hints, PEP 8 e exceções próprias.
- Testes com `unittest` para as regras principais de cada solução.

```text
tp-tecnologia-para-o-impacto-social/
├── README.md
├── .gitignore
├── comum/              menu do terminal e exceções base
├── empresta_mais/      main.py, models.py
├── xepa_solidaria/     main.py, models.py
├── olho_dagua/         main.py, models.py
├── tests/
├── diagramas/          três .dot (Graphviz) e três .png
└── docs/               texto da entrega, PDF e roteiro do vídeo
```

## 4. Etapas

| # | Etapa | Pronto quando |
| --- | --- | --- |
| 1 | Aprovar temas e classes | As três soluções estão confirmadas |
| 2 | Desenhar os diagramas (Graphviz) | Atributos, métodos, visibilidade e multiplicidades legíveis |
| 3 | Implementar A | `python3 -m empresta_mais.main` percorre o fluxo completo e os testes passam |
| 4 | Implementar B | Idem |
| 5 | Implementar C | Idem |
| 6 | Conferir código contra diagramas | Mesmas classes, nomes e relações |
| 7 | README e publicação no GitHub | Repositório abre em janela anônima |
| 8 | Redigir o texto e gerar o PDF | Cabeçalho completo e diagramas legíveis |
| 9 | Roteiro, ensaio e gravação | Vídeo entre 3 e 5 minutos, com link acessível |
| 10 | Revisão final | Checklist da seção 1 completo |

Fazer commits ao fim de cada etapa, para o histórico mostrar a evolução.

## 5. Roteiro base do vídeo (cerca de 4min30)

| Tempo | Conteúdo |
| --- | --- |
| 0:00–0:20 | Apresentação e visão geral |
| 0:20–1:40 | Empresta+: problema, ODS, sistema, diagrama e demonstração |
| 1:40–3:00 | Xepa Solidária: mesma sequência |
| 3:00–4:20 | Olho d'Água: mesma sequência |
| 4:20–4:30 | Encerramento |

Em cada solução, apontar onde estão herança, polimorfismo e encapsulamento.

## 6. Andamento

Etapas 1 a 7 concluídas. Das etapas 8 e 9, o texto, o gerador do PDF e o
roteiro estão prontos.

Pendências do aluno:

- Confirmar a data de entrega (não aparece no enunciado).
- Estudar o código, usando as perguntas de `docs/roteiro_video.md`.
- Gravar e publicar o vídeo.
- Gerar o PDF final com o link do vídeo:
  `python3 docs/gerar_pdf.py --nome "..." --matricula "..." --video "..."`.
- Conferir o PDF e enviar no AVA.
