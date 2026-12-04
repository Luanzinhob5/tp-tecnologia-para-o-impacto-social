# Roteiro do vídeo (meta: 4min30; limite: 3 a 5 minutos)

**TELA** é o que deve estar aparecendo. **FALA** é o que você lê.

## Antes de gravar

Pasta do projeto:
`/home/lubs/Documents/Faesa/LinguagemDeProgramacaoOrientadaObjeto/tp-tecnologia-para-o-impacto-social`

Deixe aberto, nesta ordem:

1. **Navegador:** https://github.com/Luanzinhob5/tp-tecnologia-para-o-impacto-social
2. **Imagem:** `diagramas/empresta_mais.png`
3. **Imagem:** `diagramas/xepa_solidaria.png`
4. **Imagem:** `diagramas/olho_dagua.png`
5. **Terminal** na pasta do projeto, maximizado e com fonte grande.

Não mostre `docs/entrega.pdf`: a primeira página tem sua matrícula.

Leia este roteiro em outra tela, no celular ou impresso, para ele não aparecer
na gravação.

---

## 1. Abertura (0:00 a 0:20)

**TELA:** GitHub, no topo do README, com a tabela das três soluções.

**FALA:**

> Oi, eu sou o Luan. Este é o meu trabalho de Programação Orientada a Objetos.
> Criei três protótipos em Python ligados aos Objetivos de Desenvolvimento
> Sustentável da ONU: o Empresta Mais, a Xepa Solidária e o Olho d'Água.

---

## 2. Empresta+ (0:20 a 1:40)

### 2.1 Problema e sistema

**TELA:** GitHub, README, seção **Empresta+** (clique no nome na tabela).

**FALA:**

> Muita gente precisa de cadeira de rodas, muleta ou cama hospitalar por pouco
> tempo e não tem como comprar, enquanto há equipamentos parados em outras
> casas. O Empresta Mais é um banco comunitário: alguém doa, um voluntário
> higieniza, a família pega emprestado e depois devolve. Ele atende os ODS 3,
> saúde, 10, redução das desigualdades, e 12, consumo responsável.

### 2.2 Diagrama

**TELA:** `diagramas/empresta_mais.png`. Aponte com o mouse o que está entre
colchetes.

**FALA:**

> [Equipamento, no centro] Equipamento é uma classe abstrata.
> [as três caixas embaixo, à esquerda] Cadeira de rodas, muleta e cama
> hospitalar herdam dela: essa é a herança.
> [prazo_maximo_dias nas três] Cada uma define o seu prazo máximo e a sua
> limpeza: o mesmo método com comportamentos diferentes, que é o polimorfismo.
> [sinal de menos em status] O sinal de menos indica atributo privado. O status
> só muda pelos métodos emprestar, devolver e liberar: encapsulamento.
> [Higienizacao] O equipamento cria seus registros de higienização, uma
> composição, e [BancoComunitario, no alto] o banco agrega os equipamentos.

### 2.3 Demonstração

**TELA:** terminal. Rode e role até o começo da saída:

```bash
clear && python3 -m empresta_mais.main --demo
```

**FALA:**

> [Acervo] Aqui está o acervo, cada item com seu prazo, e uma muleta atrasada.
> [Regra] Tentei emprestar a cama sem higienizar, e o sistema recusou.
> [Higienização] Depois de higienizada, o empréstimo funciona.
> [Devolução] Por fim, a muleta é devolvida e volta para a limpeza.

---

## 3. Xepa Solidária (1:40 a 3:00)

### 3.1 Problema e sistema

**TELA:** GitHub, README, seção **Xepa Solidária**.

**FALA:**

> No fim da feira sobra comida boa, enquanto cozinhas comunitárias têm falta.
> Na Xepa Solidária, o feirante registra a sobra, a cozinha reserva e um
> voluntário faz o transporte. Ela atende os ODS 2, fome zero, e 12, porque
> reduz o desperdício.

### 3.2 Diagrama

**TELA:** `diagramas/xepa_solidaria.png`.

**FALA:**

> [Usuario e as três caixas abaixo] Aqui há duas heranças. Feirante, cozinha e
> voluntário são usuários.
> [Alimento, embaixo à esquerda] Hortifruti e preparado são alimentos.
> [horas_ate_vencer e resumo_painel] Cada alimento calcula em quantas horas
> vence, e cada usuário monta o próprio resumo: polimorfismo.
> [Lote, retirar e estornar] O peso do lote só muda por retirar e estornar,
> então nunca fica negativo: encapsulamento.
> [CentralDeColeta, no alto] A central cria os lotes e as reservas, que é
> composição, e agrega os usuários.

### 3.3 Demonstração

**TELA:** terminal. A saída é longa: comece no topo e vá rolando.

```bash
clear && python3 -m xepa_solidaria.main --demo
```

**FALA:**

> [Lotes] Os lotes aparecem do mais urgente para o menos urgente.
> [Reserva] A cozinha reserva vinte quilos de banana.
> [Regra do peso] A voluntária de bicicleta só leva quinze, então o sistema
> recusa.
> [Entrega] O voluntário de carro assume e entrega.
> [Segunda regra] Também não dá para reservar mais do que existe no lote.
> [Painel] E o painel mostra o impacto de cada participante.

---

## 4. Olho d'Água (3:00 a 4:20)

### 4.1 Problema e sistema

**TELA:** GitHub, README, seção **Olho d'Água**.

**FALA:**

> Em comunidades carentes, vazamentos, esgoto aberto e falta de água demoram a
> ser resolvidos. No Olho d'Água, o morador registra o problema, recebe um
> protocolo e acompanha o atendimento. Ele atende os ODS 6, água e saneamento,
> e 11, cidades sustentáveis.

### 4.2 Diagrama

**TELA:** `diagramas/olho_dagua.png`.

**FALA:**

> [Ocorrencia e as três subclasses] Vazamento, esgoto aberto e falta de água
> herdam de Ocorrência.
> [calcular_prioridade] Cada um calcula sua prioridade e seu prazo, e a central
> ordena a fila sem precisar saber o tipo: polimorfismo.
> [status e historico] O status só avança de aberta para em atendimento e
> depois resolvida: encapsulamento.
> [Localizacao e Atualizacao] A ocorrência cria a própria localização e o
> histórico, uma composição.

### 4.3 Demonstração

**TELA:** terminal.

```bash
clear && python3 -m olho_dagua.main --demo
```

**FALA:**

> [Fila] A fila mostra o mais urgente primeiro e marca o que está atrasado.
> [Regra] Não é possível resolver sem antes iniciar o atendimento.
> [Protocolo] Depois do atendimento, o histórico registra cada passo.
> [Última fila] E a ocorrência resolvida sai da fila.

---

## 5. Encerramento (4:20 a 4:30)

**TELA:** GitHub, topo do repositório, com as pastas visíveis.

**FALA:**

> O código está no GitHub, com README, diagramas e testes. Obrigado!

---

## Se passar do tempo

Corte a frase da segunda regra na Xepa e a da última fila no Olho d'Água.

## Para estudar antes

| Pergunta provável | Resposta curta | Onde ver |
| --- | --- | --- |
| O que é uma classe abstrata aqui? | Herda de `ABC` e tem `@abstractmethod`; não pode ser instanciada | `empresta_mais/models.py`, linha 47 |
| O que faz `super().__init__()`? | Executa o construtor da classe mãe | `empresta_mais/models.py`, linha 128 em diante |
| Onde há polimorfismo de verdade? | O mesmo código chama o método sem testar o tipo | `olho_dagua/models.py`, linha 330; `xepa_solidaria/main.py`, linha 101 |
| Como funciona o encapsulamento? | Prefixo `_` por convenção e `@property` só de leitura | `empresta_mais/models.py`, linhas 100 a 120 |
| Composição x agregação? | Na composição o dono cria a parte; na agregação recebe pronta | `liberar` (linha 108) x `receber_doacao`, em `empresta_mais/models.py` |
| Para que serve `@dataclass(frozen=True)`? | Gera o construtor e impede alterar os campos | `olho_dagua/models.py`, linhas 25 a 50 |
| Por que `Decimal` no peso? | Evita erro de arredondamento do `float` | `xepa_solidaria/models.py`, linha 213 |
| E se o usuário digitar errado? | A exceção de domínio é capturada e o menu continua | `comum/terminal.py` |
