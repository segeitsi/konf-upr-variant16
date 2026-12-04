import argparse
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.parser import ConfigError, parse
from src.xml_output import to_xml

ERROR_STATUS = 2


def main():
    parser = argparse.ArgumentParser(
        description='Преобразовать конфигурацию варианта 16 из stdin в XML.',
    )
    parser.add_argument('-o', '--output', type=Path, required=True,
                        help='путь к выходному файлу XML')
    args = parser.parse_args()
    try:
        source = sys.stdin.buffer.read().decode('utf-8')
        content = to_xml(parse(source))
    except UnicodeDecodeError:
        print('Ошибка: стандартный ввод должен быть в UTF-8.', file=sys.stderr)
        return ERROR_STATUS
    except (ConfigError, OSError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return ERROR_STATUS
    except RecursionError:
        print('Ошибка: слишком много уровней вложенности.', file=sys.stderr)
        return ERROR_STATUS

    try:
        args.output.write_bytes(content)
    except OSError as error:
        print(f'Ошибка: не удалось записать XML: {error}', file=sys.stderr)
        return ERROR_STATUS
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
