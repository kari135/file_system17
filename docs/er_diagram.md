ER-диаграмма базы данных

erDiagram
    FOLDERS ||--o{ FILES : contains
    FILES ||--o{ FILE_TAGS : has
    TAGS ||--o{ FILE_TAGS : assigned

    FOLDERS {
        int id PK
        string name
        string description
    }

    FILES {
        int id PK
        string original_name
        string storage_name
        string file_type
        int size
        datetime created_at
        int folder_id FK
    }

    TAGS {
        int id PK
        string name
    }

    FILE_TAGS {
        int file_id PK, FK
        int tag_id PK, FK
    }

Описание связей

- FOLDERS — FILES: одна папка может содержать много файлов.
- FILES — FILE_TAGS: один файл может иметь несколько тегов.
- TAGS — FILE_TAGS: один тег может быть связан с несколькими файлами.

Таблица FILE_TAGS реализует связь многие-ко-многим между файлами и тегами.