# Технічна документація Log Anomaly Detector

## 2. Схеми структур даних

### Схема структури БД

Програма не використовує базу даних. Дані зберігаються у пам'яті у вигляді об'єктів pandas DataFrame та експортуються у CSV файли.

### Структура основних даних

Основна структура даних - pandas DataFrame з наступними колонками:

| Колонка | Тип | Опис |
|---------|-----|------|
| date | string | Дата та час запису у форматі YYYY-MM-DD HH:MM:SS |
| level | string | Рівень логування (INFO, WARNING, ERROR) |
| message | string | Текст повідомлення |
| value | int | Числове значення з лог-запису |
| level_code | int | Код рівня (1=INFO, 2=WARNING, 3=ERROR) |
| msg_len | int | Довжина повідомлення у символах |
| anomaly | int | Результат аналізу (-1=аномалія, 1=нормальний) |

### Схема зв'язків між файлами/класами

```mermaid
classDiagram
    class main {
        +run_app()
    }
    class app_ui {
        +run_app()
        +load_config()
        +load_file()
        +analyze()
        +save_report_as()
        +show_chart()
        +show_report()
    }
    class log_parser {
        +parse_log(file_path)
    }
    class anomaly_detector {
        +detect_anomalies(df, contamination)
    }
    class report_generator {
        +save_report(df, path)
    }
    class file_handler {
        +validate_file(path)
    }
    class logger {
        +setup_logger()
    }

    main --> app_ui : запускає
    app_ui --> log_parser : парсинг
    app_ui --> anomaly_detector : аналіз
    app_ui --> report_generator : збереження
    app_ui --> file_handler : перевірка
    app_ui --> logger : логування

    log_parser --> pandas.DataFrame : повертає
    anomaly_detector --> sklearn.IsolationForest : використовує
    report_generator --> pandas.DataFrame : зберігає
```

## 3. Блок-схема алгоритмів

### Основний процес аналізу

```mermaid
flowchart TD
    A[Початок] --> B[Запуск програми]
    B --> C[Ініціалізація логування]
    C --> D[Завантаження конфігурації]
    D --> E[Створення GUI]
    E --> F[Очікування дій користувача]

    F --> G{Дія користувача}
    G -->|Обрати файл| H[Відкрити діалог вибору файлу]
    H --> I[Перевірка файлу]
    I --> J[Відображення шляху]
    J --> F

    G -->|Аналізувати| K[Перевірка файлу]
    K --> L[Парсинг лог-файлу]
    L --> M[Виявлення аномалій]
    M --> N[Відображення результатів]
    N --> O[Генерація звіту]
    O --> F

    G -->|Зберегти звіт| P[Перевірка наявності даних]
    P --> Q[Відкрити діалог збереження]
    Q --> R[Збереження у файл]
    R --> F

    G -->|Вихід| S[Закінчення]

    I -->|Помилка| T[Показати повідомлення про помилку]
    T --> F

    K -->|Помилка| T
    L -->|Помилка| T
    M -->|Помилка| T
    P -->|Помилка| T
    Q -->|Помилка| T
```

### Алгоритм парсингу лог-файлу

```mermaid
flowchart TD
    A[Початок парсингу] --> B[Відкрити файл для читання]
    B --> C[Ініціалізація списку даних]
    C --> D[Читати рядок файлу]

    D --> E{Кінець файлу?}
    E -->|Так| F{Список даних порожній?}
    E -->|Ні| G[Застосувати регулярний вираз]

    G --> H{Збіг знайдено?}
    H -->|Так| I[Розбити на групи: date, level, message, value]
    H -->|Ні| D

    I --> J[Додати до списку даних]
    J --> D

    F -->|Так| K[Помилка: порожній файл]
    F -->|Ні| L[Створити DataFrame]
    L --> M[Додати level_code]
    M --> N[Додати msg_len]
    N --> O[Повернути DataFrame]

    K --> P[Кінець з помилкою]
    O --> Q[Кінець успішно]

    B -->|Помилка відкриття| R[Помилка: файл не знайдено]
    R --> P
```

### Алгоритм виявлення аномалій

```mermaid
flowchart TD
    A[Початок аналізу] --> B[Отримати DataFrame та contamination]
    B --> C[Створити модель IsolationForest]
    C --> D[Вибрати ознаки: value, level_code, msg_len]
    D --> E[Навчити модель]
    E --> F[Отримати передбачення]
    F --> G[Додати колонку anomaly до DataFrame]
    G --> H[Повернути DataFrame]

    C -->|Помилка| I[Помилка: недостатньо даних]
    I --> J[Кінець з помилкою]

    H --> K[Кінець успішно]
```

### Алгоритм збереження звіту

```mermaid
flowchart TD
    A[Початок збереження] --> B[Отримати DataFrame та шлях]
    B --> C[Перевірити існування директорії]
    C --> D[Зберегти DataFrame у CSV]
    D --> E[Кінець успішно]

    C -->|Директорія не існує| F[Створити директорію]
    F --> D

    D -->|Помилка запису| G[Помилка: немає прав доступу]
    G --> H[Кінець з помилкою]
```

---

**Стандарт блок-схем**: ДСТУ ISO 5807:2016
**Формат діаграм**: Mermaid
**Версія документації**: 1.0
**Дата**: 5 травня 2026</content>
<parameter name="filePath">c:\Users\Evgeniy\Desktop\Лабораторні 3 курс 2 семестр\Інформаційно-технологічній супровід\log-analyzer-generator\project\tech.md