"""Execucao demonstrativa do sistema bancario."""

from decimal import Decimal
from sistema_bancario import Banco, Cliente, ContaCorrente, ContaPoupanca


def main():
    banco = Banco("Banco Horizonte")

    clientes = [
        Cliente("Ana Souza", "ana@email.com"),
        Cliente("Bruno Lima", "bruno@email.com"),
        Cliente("Carla Mendes", "carla@email.com"),
        Cliente("Daniel Rocha", "daniel@email.com"),
        Cliente("Eduarda Alves", "eduarda@email.com"),
    ]

    contas = [
        ContaCorrente("CC001", clientes[0], 1200, 8),
        ContaPoupanca("CP001", clientes[0], 2500, Decimal("0.01")),
        ContaCorrente("CC002", clientes[1], 850, 5),
        ContaPoupanca("CP002", clientes[1], 1800, Decimal("0.008")),
        ContaCorrente("CC003", clientes[2], 430, 3),
        ContaPoupanca("CP003", clientes[2], 3200, Decimal("0.012")),
        ContaCorrente("CC004", clientes[3], 970, 6),
        ContaPoupanca("CP004", clientes[3], 1500, Decimal("0.01")),
        ContaCorrente("CC005", clientes[4], 2100, 10),
        ContaPoupanca("CP005", clientes[4], 4000, Decimal("0.015")),
    ]

    for conta in contas:
        banco.adicionar_conta(conta)

    print(f"=== {banco} ===")
    print("\nContas cadastradas:")
    for conta in banco:
        print(conta)

    print("\nDemonstracao de polimorfismo:")
    for conta in banco:
        print(f"{conta.numero}: beneficio = {conta.calcular_beneficio()}")

    print("\nOperacoes:")
    contas[0].depositar(Decimal("150.00"))
    contas[0].transferir(contas[1], Decimal("50.00"))
    rendimento = contas[1].aplicar_rendimento()
    print(f"Deposito e transferencia realizados. Rendimento da poupanca: R$ {rendimento:.2f}")
    print(f"Saldo final de {contas[0].numero}: R$ {contas[0].saldo:.2f}")
    print(f"Saldo final de {contas[1].numero}: R$ {contas[1].saldo:.2f}")

    print("\nTratamento de entradas invalidas:")
    operacoes_invalidas = [
        lambda: Cliente("Jo", "email-invalido"),
        lambda: contas[0].depositar(-10),
        lambda: contas[0].sacar(999999),
        lambda: setattr(contas[1], "saldo", -1),
    ]
    for operacao in operacoes_invalidas:
        try:
            operacao()
        except (ValueError, TypeError) as erro:
            print(f"Entrada rejeitada: {erro}")

    print("\nOrdenacao de contas pelo saldo (__lt__):")
    for conta in sorted(banco):
        print(f"{conta.numero}: R$ {conta.saldo:.2f}")


if __name__ == "__main__":
    main()
