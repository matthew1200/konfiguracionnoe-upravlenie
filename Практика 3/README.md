# Практическая работа №3 · Вариант 20

Ассемблер учебной виртуальной машины. Исходная программа — массив JSON.
Каждая команда — объект с полями `op` (мнемоника) и `arg` (целое число).
Эталонные команды находятся в `examples/reference.json`.

```powershell
.\run.bat assemble examples/reference.json reference.bin --test
py -3 -m unittest discover -s tests -v
```
