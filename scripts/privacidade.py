"""Filtro de privacidade aplicado aos textos que vao para o site publico.

O XML do Lattes tem campos que o curriculo publico nao mostra (cidade e pais de
nascimento, nacionalidade). O extrator atual nao os envia ao modelo, mas o das primeiras
versoes (V0, V1-base, V1-NFC) enviava, e o modelo os escreveu em descricoes e relatorios.
Alem disso, um resumo publico trazia um e-mail pessoal. Antes de exportar, este modulo:

- remove as frases que falam de nascimento, terra natal ou nacionalidade de alguem;
- troca enderecos de e-mail por "[e-mail removido]".

As relacoes cuja descricao inteira e sobre nascimento sao descartadas pelo exportador
(a propria ligacao "pessoa - cidade natal" revelaria o dado). Os arquivos em runs/, que
ficam so na maquina do autor, nao sao alterados: o filtro vale so para a publicacao.
"""

from __future__ import annotations

import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NASCIMENTO = re.compile(
    r"\bbirth(?:place| city| country)?\b|\bborn\b|\bnasceu\b|\bnascid[oa] em\b|"
    r"cidade (?:de )?nascimento|cidade natal|pa[ií]s (?:de nascimento|natal)|local de nascimento|terra natal|"
    r"holds? nationality|\bnacionalidade (?:brasileira|portuguesa)\b|\bportuguese national\b",
    re.IGNORECASE,
)
# Frase: termina em ponto, exclamacao ou interrogacao seguidos de espaco, ou em quebra de linha.
FRASES = re.compile(r"[^.!?\n]*(?:[.!?]+(?=\s|$)|\n|$)")


def sanitizar(texto: str) -> str:
    """Texto sem frases sobre nascimento ou nacionalidade e sem e-mails."""

    if not texto:
        return texto
    if NASCIMENTO.search(texto):
        texto = "".join(f for f in FRASES.findall(texto) if not NASCIMENTO.search(f))
        texto = re.sub(r"[ \t]{2,}", " ", texto).strip()
    return EMAIL.sub("[e-mail removido]", texto)


def so_sobre_nascimento(texto: str) -> bool:
    """A descricao inteira e sobre nascimento (nao sobra nada depois do filtro)?"""

    return bool(texto) and bool(NASCIMENTO.search(texto)) and not sanitizar(texto).strip()
