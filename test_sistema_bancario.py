"""Testes automatizados para o sistema bancario."""

import unittest
from decimal import Decimal

from sistema_bancario import Banco, Cliente, ContaCorrente, ContaPoupanca


class TestSistemaBancario(unittest.TestCase):
    def setUp(self):
        self.cliente = Cliente("Maria Silva", "maria@email.com")
        self.corrente = ContaCorrente("001", self.cliente, 100)
        self.poupanca = ContaPoupanca("002", self.cliente, 200, Decimal("0.01"))

    def test_deposito(self):
        self.corrente.depositar(50)
        self.assertEqual(self.corrente.saldo, Decimal("150.00"))

    def test_saque(self):
        self.corrente.sacar(25)
        self.assertEqual(self.corrente.saldo, Decimal("75.00"))

    def test_saldo_nao_pode_ser_negativo(self):
        with self.assertRaises(ValueError):
            self.corrente.saldo = -1

    def test_deposito_invalido(self):
        with self.assertRaises(ValueError):
            self.corrente.depositar(0)

    def test_saque_sem_saldo(self):
        with self.assertRaises(ValueError):
            self.corrente.sacar(1000)

    def test_transferencia(self):
        self.corrente.transferir(self.poupanca, 30)
        self.assertEqual(self.corrente.saldo, Decimal("70.00"))
        self.assertEqual(self.poupanca.saldo, Decimal("230.00"))

    def test_rendimento_poupanca(self):
        rendimento = self.poupanca.aplicar_rendimento()
        self.assertEqual(rendimento, Decimal("2.00"))
        self.assertEqual(self.poupanca.saldo, Decimal("202.00"))

    def test_polimorfismo(self):
        self.assertEqual(self.corrente.calcular_beneficio(), 5)
        self.assertEqual(self.poupanca.calcular_beneficio(), Decimal("2.00"))

    def test_email_invalido(self):
        with self.assertRaises(ValueError):
            Cliente("Joao Silva", "email-invalido")

    def test_banco_e_contas(self):
        banco = Banco("Banco Teste", [self.corrente, self.poupanca])
        self.assertEqual(len(banco), 2)
        self.assertIs(banco.buscar_conta("001"), self.corrente)

    def test_conta_duplicada(self):
        banco = Banco("Banco Teste", [self.corrente])
        with self.assertRaises(ValueError):
            banco.adicionar_conta(ContaCorrente("001", self.cliente, 10))

    def test_comparacao_de_contas(self):
        self.assertLess(self.corrente, self.poupanca)
        self.assertEqual(self.corrente, ContaCorrente("001", self.cliente, 0))


if __name__ == "__main__":
    unittest.main()
