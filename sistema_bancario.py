"""Modelos de um sistema bancario com foco em POO e validacao de dados."""

from abc import ABC, abstractmethod
from decimal import Decimal, InvalidOperation
import re


def _valor_monetario(valor):
    """Converte um valor para Decimal e rejeita valores invalidos."""
    try:
        resultado = Decimal(str(valor))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Informe um valor monetario valido.") from None
    if not resultado.is_finite():
        raise ValueError("O valor monetario deve ser finito.")
    return resultado.quantize(Decimal("0.01"))


class Cliente:
    """Representa uma pessoa titular de contas bancarias."""

    def __init__(self, nome, email):
        self.nome = nome
        self.email = email

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, valor):
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ValueError("O nome deve conter ao menos 3 caracteres.")
        self._nome = valor.strip()

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, valor):
        if not isinstance(valor, str) or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", valor.strip()):
            raise ValueError("E-mail invalido.")
        self._email = valor.strip().lower()

    def __str__(self):
        return f"{self.nome} ({self.email})"

    def __repr__(self):
        return f"Cliente(nome={self.nome!r}, email={self.email!r})"


class Conta(ABC):
    """Classe abstrata que define o contrato comum das contas."""

    def __init__(self, numero, titular, saldo=0):
        if not isinstance(numero, str) or not numero.strip():
            raise ValueError("O numero da conta e obrigatorio.")
        if not isinstance(titular, Cliente):
            raise TypeError("O titular deve ser uma instancia de Cliente.")
        self.numero = numero.strip()
        self.titular = titular
        self.saldo = saldo

    @property
    def saldo(self):
        return self._saldo

    @saldo.setter
    def saldo(self, valor):
        valor = _valor_monetario(valor)
        if valor < 0:
            raise ValueError("O saldo nao pode ser negativo.")
        self._saldo = valor

    def depositar(self, valor):
        """Adiciona dinheiro a conta."""
        valor = _valor_monetario(valor)
        if valor <= 0:
            raise ValueError("O deposito deve ser maior que zero.")
        self.saldo = self.saldo + valor
        return self.saldo

    def sacar(self, valor):
        """Retira dinheiro, impedindo saldo insuficiente."""
        valor = _valor_monetario(valor)
        if valor <= 0:
            raise ValueError("O saque deve ser maior que zero.")
        if valor > self.saldo:
            raise ValueError("Saldo insuficiente.")
        self.saldo = self.saldo - valor
        return self.saldo

    def transferir(self, destino, valor):
        """Transfere dinheiro entre contas de forma validada."""
        if not isinstance(destino, Conta):
            raise TypeError("O destino deve ser uma conta bancaria.")
        if destino is self:
            raise ValueError("Nao e permitido transferir para a mesma conta.")
        valor = _valor_monetario(valor)
        self.sacar(valor)
        destino.depositar(valor)

    @abstractmethod
    def calcular_beneficio(self):
        """Calcula o beneficio especifico do tipo de conta."""
        raise NotImplementedError

    def __str__(self):
        return f"Conta {self.numero} | Titular: {self.titular.nome} | Saldo: R$ {self.saldo:.2f}"

    def __repr__(self):
        return f"{self.__class__.__name__}(numero={self.numero!r}, titular={self.titular!r}, saldo={self.saldo!r})"

    def __eq__(self, outro):
        if not isinstance(outro, Conta):
            return NotImplemented
        return self.numero == outro.numero

    def __lt__(self, outro):
        if not isinstance(outro, Conta):
            return NotImplemented
        return self.saldo < outro.saldo


class ContaCorrente(Conta):
    """Conta corrente, cujo beneficio e o limite de servicos gratuitos."""

    def __init__(self, numero, titular, saldo=0, limite_transferencias=5):
        if not isinstance(limite_transferencias, int) or limite_transferencias < 0:
            raise ValueError("O limite de transferencias deve ser um inteiro nao negativo.")
        super().__init__(numero, titular, saldo)
        self.limite_transferencias = limite_transferencias

    def calcular_beneficio(self):
        """Retorna a quantidade de transferencias gratuitas."""
        return self.limite_transferencias

    def __str__(self):
        return f"Conta Corrente | {super().__str__()} | Transferencias gratuitas: {self.limite_transferencias}"

    def __repr__(self):
        return (f"ContaCorrente(numero={self.numero!r}, titular={self.titular!r}, "
                f"saldo={self.saldo!r}, limite_transferencias={self.limite_transferencias!r})")


class ContaPoupanca(Conta):
    """Conta poupanca, que calcula rendimento percentual mensal."""

    def __init__(self, numero, titular, saldo=0, taxa_rendimento=Decimal("0.005")):
        super().__init__(numero, titular, saldo)
        self.taxa_rendimento = taxa_rendimento

    @property
    def taxa_rendimento(self):
        return self._taxa_rendimento

    @taxa_rendimento.setter
    def taxa_rendimento(self, valor):
        taxa = Decimal(str(valor))
        if not taxa.is_finite() or taxa < 0 or taxa > 1:
            raise ValueError("A taxa deve estar entre 0 e 1.")
        self._taxa_rendimento = taxa

    def calcular_beneficio(self):
        """Calcula o rendimento sobre o saldo atual."""
        return (self.saldo * self.taxa_rendimento).quantize(Decimal("0.01"))

    def aplicar_rendimento(self):
        """Aplica o rendimento calculado ao saldo."""
        rendimento = self.calcular_beneficio()
        self.depositar(rendimento) if rendimento > 0 else None
        return rendimento

    def __str__(self):
        return f"Conta Poupanca | {super().__str__()} | Taxa: {self.taxa_rendimento * 100}%"

    def __repr__(self):
        return (f"ContaPoupanca(numero={self.numero!r}, titular={self.titular!r}, "
                f"saldo={self.saldo!r}, taxa_rendimento={self.taxa_rendimento!r})")


class Banco:
    """Gerencia contas; a relacao com Conta e de composicao/agregacao."""

    def __init__(self, nome, contas=None):
        self.nome = nome
        self._contas = []
        for conta in (contas or []):
            self.adicionar_conta(conta)

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("O nome do banco e obrigatorio.")
        self._nome = valor.strip()

    @property
    def contas(self):
        return tuple(self._contas)

    def adicionar_conta(self, conta):
        if not isinstance(conta, Conta):
            raise TypeError("Somente contas validas podem ser adicionadas.")
        if any(item.numero == conta.numero for item in self._contas):
            raise ValueError("Ja existe uma conta com esse numero.")
        self._contas.append(conta)

    def buscar_conta(self, numero):
        for conta in self._contas:
            if conta.numero == numero:
                return conta
        raise LookupError(f"Conta {numero} nao encontrada.")

    def __len__(self):
        return len(self._contas)

    def __iter__(self):
        return iter(self._contas)

    def __str__(self):
        return f"Banco {self.nome} | {len(self)} conta(s)"

    def __repr__(self):
        return f"Banco(nome={self.nome!r}, contas={self._contas!r})"
