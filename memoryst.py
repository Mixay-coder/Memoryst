"""Проверка WAV и CSV без платы. Только стандартная библиотека Python 3."""
from pathlib import Path
import argparse
import csv
import math
import struct
import wave

RATE = 16000
HEADER = ['record_id', 'time_ms']


def example(folder):
    """Два сигнала на 12,5 и 43 с. Существующие записи не заменяем."""
    folder.mkdir(exist_ok=True, parents=True)
    markers = (12500, 43000)
    audio = bytearray(45 * RATE * 2)
    for ms, freq in zip(markers, (440, 880)):
        start = ms * RATE // 1000
        for i in range(RATE // 5):
            sample = int(5000 * math.sin(2 * math.pi * freq * i / RATE))
            struct.pack_into('<h', audio, 2 * (start + i), sample)
    with (folder / '0042.wav').open('xb') as f, (folder / '0042.csv').open(
            'x', newline='', encoding='utf-8') as tags:
        with wave.open(f, 'wb') as stream:
            stream.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
            stream.writeframes(audio)
        writer = csv.writer(tags)
        writer.writerow(HEADER)
        writer.writerows(('0042', ms) for ms in markers)


def check(path):
    with wave.open(str(path), 'rb') as audio:
        if audio.getparams()[:3] != (1, 2, RATE):
            raise ValueError('Нужен WAV PCM 16 бит, 16 кГц, моно')
        frames = audio.getnframes()
        count = 0
        while True:
            data = audio.readframes(4096)
            if not data:
                break
            count += len(data)
        if not frames or count != frames * 2:
            raise ValueError('Пустой или неполный WAV')
    tags = path.with_suffix('.csv')
    if not tags.exists():
        return [], ['CSV отсутствует, доступен только звук']
    valid, errors = [], []
    with tags.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        if next(reader, None) != HEADER:
            return [], ['Неверный заголовок CSV']
        for n, row in enumerate(reader, 2):
            if (len(row) != 2 or row[0] != path.stem or not row[1].isascii()
                    or not row[1].isdigit() or len(row[1]) > 12
                    or int(row[1]) * RATE >= frames * 1000):
                errors.append(f'Пропущена строка {n}')
                continue
            ms = int(row[1])
            valid.append((ms, max(0, ms - 5000)))
    return valid, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('wav', type=Path, nargs='?', default=Path('0042.wav'))
    parser.add_argument('--demo', type=Path, help='Создать пример в новой папке')
    args = parser.parse_args()
    try:
        if args.demo:
            example(args.demo)
            args.wav = args.demo / '0042.wav'
        marks, warnings = check(args.wav)
        for mark, start in marks:
            print(f'Метка {mark} мс, начало воспроизведения {start} мс')
        for warning in warnings:
            print(warning)
        raise SystemExit(int(bool(warnings)))
    except (ValueError, OSError, wave.Error, EOFError) as error:
        parser.error(f'Проверьте файлы: {error}')
