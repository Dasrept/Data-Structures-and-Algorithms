# Лабораторная работа 4

Вариант 6. Реализованы MergeSort, CountingSort, RadixSort LSD, HeapSort и перенесён QuickSort из ЛР3.

Основные файлы:

- [`lab04-mergesort-linear-heapsort.py`](lab04-mergesort-linear-heapsort.py) — решение;
- [`lab04-full-code.py`](lab04-full-code.py) — отдельная копия полного кода;
- [`lab04-report.md`](lab04-report.md) — отчёт, таблица свойств и ответы для защиты;
- [`lab04_timings.csv`](lab04_timings.csv) — все результаты замеров;
- `lab04_*.png` — log-log графики.

Запуск из корня репозитория:

```powershell
python lab04/lab04-mergesort-linear-heapsort.py --variant 6 --out lab04
```

Перед замерами программа запускает проверки. Для каждой точки измерения выполняется прогрев и 5 повторов; фиксируется медиана.
