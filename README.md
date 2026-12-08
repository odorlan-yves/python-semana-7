# Desafio Sprint 7 — Sistema Bancário com POO

Projeto em Python que simula um sistema bancário simples para demonstrar classes, objetos, encapsulamento, herança, polimorfismo, abstração e métodos especiais.

## Estrutura

- `sistema_bancario.py`: classes e regras de negócio.
- `main.py`: demonstração com 10 contas, operações, polimorfismo e exceções.
- `test_sistema_bancario.py`: testes automatizados com `unittest`.

## Diagrama de classes

```mermaid
classDiagram
    class Cliente {
        -str nome
        -str email
        +__init__(nome, email)
        +__str__()
        +__repr__()
    }
    class Conta {
        <<abstract>>
        #str numero
        #Cliente titular
        -Decimal saldo
        +depositar(valor)
        +sacar(valor)
        +transferir(destino, valor)
        +calcular_beneficio()*
        +__str__()
        +__repr__()
        +__eq__(outro)
        +__lt__(outro)
    }
    class ContaCorrente {
        +int limite_transferencias
        +calcular_beneficio()
    }
    class ContaPoupanca {
        +Decimal taxa_rendimento
        +calcular_beneficio()
        +aplicar_rendimento()
    }
    class Banco {
        -list contas
        +adicionar_conta(conta)
        +buscar_conta(numero)
    }
    Conta <|-- ContaCorrente
    Conta <|-- ContaPoupanca
    Cliente "1" --> "0..*" Conta : titular
    Banco "1" o-- "0..*" Conta : gerencia
```

## Decisões de modelagem

- **Herança:** `ContaCorrente` e `ContaPoupanca` são contas bancárias, portanto herdam de `Conta`. A classe base concentra depósito, saque, transferência e validação do saldo.
- **Abstração:** `Conta` herda de `ABC` e define `calcular_beneficio()` como contrato abstrato. Cada tipo de conta implementa esse comportamento de maneira própria.
- **Composição/agregação:** `Conta` mantém uma referência ao objeto `Cliente` titular, e `Banco` gerencia uma coleção de contas. Cliente e conta são entidades independentes; por isso, a relação não é modelada por herança.
- **Dinheiro:** os valores monetários usam `Decimal`, evitando imprecisões comuns de `float`.

## Encapsulamento e validações

As propriedades validam os dados tanto na criação quanto em alterações posteriores:

- `Cliente.nome`: exige texto com pelo menos três caracteres.
- `Cliente.email`: valida um formato básico de e-mail e normaliza para minúsculas.
- `Conta.saldo`: aceita apenas valores monetários finitos e não negativos.
- `ContaPoupanca.taxa_rendimento`: aceita taxas entre 0 e 1.
- `Banco.nome`: não aceita nome vazio.

Depósitos e saques também rejeitam valores não positivos; saques não podem exceder o saldo. O banco impede números de conta duplicados.

## Como executar

Requer Python 3.10 ou superior. Não há dependências externas.

```bash
python main.py
```

Para executar os testes:

```bash
python -m unittest -v
```

## Exemplo de uso

```python
from sistema_bancario import Cliente, ContaPoupanca

cliente = Cliente("Ana Souza", "ana@email.com")
conta = ContaPoupanca("CP100", cliente, 1000, taxa_rendimento=0.01)
conta.depositar(250)
rendimento = conta.aplicar_rendimento()

print(conta)
print(f"Rendimento aplicado: R$ {rendimento:.2f}")
```

## Polimorfismo e métodos especiais

A demonstração percorre uma lista com instâncias de `ContaCorrente` e `ContaPoupanca`, chamando `calcular_beneficio()` sem precisar verificar o tipo concreto. A conta corrente retorna sua quantidade de transferências gratuitas; a poupança calcula o rendimento sobre o saldo.

As classes implementam `__str__` e `__repr__`. As contas também implementam `__eq__` (comparação pelo número) e `__lt__` (ordenação pelo saldo), além de `Banco.__len__` e `Banco.__iter__`.

## Testes e demonstração

O arquivo `main.py` cria 5 clientes e 10 contas, demonstra operações, polimorfismo, ordenação e tratamento de exceções com `try/except`. A suíte automatizada contém testes de depósitos, saques, transferências, rendimento, validações, comparação e gerenciamento de contas.
