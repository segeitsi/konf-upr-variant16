from dataclasses import dataclass
from pathlib import Path
import re

from lark import Lark, UnexpectedInput, v_args
from lark.visitors import Transformer_NonRecursive, VisitError

GRAMMAR = Path(__file__).with_name('config.lark')
PARSER = Lark.open(str(GRAMMAR), parser='lalr', propagate_positions=True)
INVALID_XML_CHAR = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]')


class ConfigError(ValueError):
    def __init__(self, line, column, message):
        super().__init__(f'строка {line}, столбец {column}: {message}')


@dataclass(frozen=True)
class Number:
    text: str


@v_args(inline=True)
class ConfigTransformer(Transformer_NonRecursive):
    def __init__(self):
        super().__init__()
        self.constants = {}

    def start(self, *values):
        return [value for value in values if value is not None]

    def number(self, token):
        return Number(str(token))

    def string(self, token):
        text = token[1:-1]
        bad = INVALID_XML_CHAR.search(text)
        if bad:
            column = token.column + bad.start() + 1
            raise ConfigError(token.line, column, 'символ недопустим в XML')
        return text

    def array(self, *values):
        return values

    def declaration(self, name, value):
        if name in self.constants:
            raise ConfigError(name.line, name.column,
                              f'константа {name} уже объявлена')
        self.constants[str(name)] = value

    @v_args(meta=True, inline=True)
    def reference(self, meta, name):
        if name not in self.constants:
            raise ConfigError(meta.line, meta.column,
                              f'константа {name} ещё не объявлена')
        return self.constants[name]


def parse(source):
    try:
        tree = PARSER.parse(source)
        return ConfigTransformer().transform(tree)
    except UnexpectedInput as error:
        raise syntax_error(error, source) from None
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from None
        raise


def syntax_error(error, source):
    if getattr(error, 'token', None) == '':
        line = source.count('\n') + 1
        column = len(source.rsplit('\n', 1)[-1]) + 1
        return ConfigError(line, column, 'синтаксическая ошибка: конец ввода')
    context = error.get_context(source, span=30).rstrip()
    return ConfigError(error.line, error.column,
                       f'синтаксическая ошибка\n{context}')
