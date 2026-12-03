# Roteiro do vídeo (meta: 4min30; limite: 3 a 5 minutos)

## Antes de gravar

- Terminal na raiz do projeto, com fonte grande.
- Os três diagramas abertos (as páginas deitadas do PDF).
- Comandos prontos: `python3 -m <pasta>.main --demo`.
- Ensaiar uma vez com cronômetro.

## 0:00 a 0:20 | Abertura

> "Oi, eu sou o Luan. Neste trabalho de Programação Orientada a Objetos criei
> três protótipos em Python ligados aos Objetivos de Desenvolvimento
> Sustentável: Empresta+, Xepa Solidária e Olho d'Água."

## 0:20 a 1:40 | Empresta+

**Problema e sistema**

> "Muita gente precisa de cadeira de rodas, muleta ou cama hospitalar por
> pouco tempo e não pode comprar. O Empresta+ é um banco comunitário: alguém
> doa, um voluntário higieniza, a família pega emprestado e devolve. Atende os
> ODS 3, 10 e 12."

**Diagrama**

> "Equipamento é uma classe abstrata, e cadeira, muleta e cama herdam dela:
> isso é herança. Cada uma tem seu prazo máximo e seu protocolo de limpeza:
> polimorfismo. O status é protegido e só muda pelos métodos emprestar,
> devolver e liberar: encapsulamento. O equipamento cria os próprios registros
> de higienização, uma composição, e o banco agrega os equipamentos."

**Demonstração:** `python3 -m empresta_mais.main --demo`

> "Aqui o sistema recusa emprestar uma cama sem higienização. Depois de
> higienizar, o empréstimo funciona, e a muleta atrasada é devolvida."

## 1:40 a 3:00 | Xepa Solidária

**Problema e sistema**

> "No fim da feira sobra comida boa, enquanto cozinhas comunitárias têm falta.
> O feirante registra a sobra, a cozinha reserva e um voluntário transporta.
> Atende os ODS 2 e 12."

**Diagrama**

> "Há duas heranças: feirante, cozinha e voluntário são usuários; hortifruti e
> preparado são alimentos. Cada alimento calcula em quantas horas vence, e cada
> usuário monta seu resumo no painel: polimorfismo. O peso do lote só muda por
> retirar e estornar, então nunca fica negativo. A central cria lotes e
> reservas, e agrega os usuários."

**Demonstração:** `python3 -m xepa_solidaria.main --demo`

> "Os lotes aparecem por urgência. A voluntária de bicicleta não aguenta 20
> quilos, então o sistema recusa, e o voluntário de carro entrega. O painel
> mostra o total."

## 3:00 a 4:20 | Olho d'Água

**Problema e sistema**

> "Vazamentos e esgoto aberto demoram a ser atendidos. O morador registra,
> recebe um protocolo, e a equipe atualiza o status. Atende os ODS 6 e 11."

**Diagrama**

> "Vazamento, esgoto e falta de água herdam de Ocorrencia. Cada um calcula sua
> prioridade e seu prazo, e a central ordena a fila sem precisar saber o tipo:
> polimorfismo. O status só avança na ordem certa: encapsulamento. A ocorrência
> cria sua localização e seu histórico: composição."

**Demonstração:** `python3 -m olho_dagua.main --demo`

> "A fila mostra o mais urgente primeiro e marca o que está atrasado. Não dá
> para resolver sem iniciar o atendimento. Depois, o histórico registra cada
> passo."

## 4:20 a 4:30 | Encerramento

> "O código está no GitHub, com README e testes. Obrigado!"

## Para estudar antes (o enunciado exige saber explicar o código)

| Pergunta provável | Resposta curta | Onde ver |
| --- | --- | --- |
| O que é uma classe abstrata aqui? | Herda de `ABC` e tem `@abstractmethod`; não pode ser instanciada | `Equipamento`, `Alimento`, `Ocorrencia` |
| O que faz `super().__init__()`? | Executa o construtor da classe mãe | Subclasses |
| Onde há polimorfismo de verdade? | Um mesmo código chama o método sem testar o tipo | `fila_por_prioridade`, `mostrar_painel`, `Emprestimo.__init__` |
| Como funciona o encapsulamento em Python? | Prefixo `_` por convenção e `@property` só de leitura | Todos os `models.py` |
| Composição x agregação? | Na composição o dono cria a parte; na agregação recebe pronta | `liberar` x `receber_doacao` |
| Para que serve `@dataclass(frozen=True)`? | Gera o construtor e impede alterar os campos | `Higienizacao`, `Localizacao` |
| Por que `Decimal` no peso? | Evita erro de arredondamento do `float` | `Lote` |
| E se o usuário digitar errado? | A exceção de domínio é capturada e o menu continua | `comum/terminal.py` |
