# Схема базы данных

- **User** расширяет Django AbstractUser, хранит роль и уникальный email.
- **Category** — именованные категории; удаление категории с заявками запрещено (PROTECT).
- **Ticket** — заявка с уникальным SH-номером, автором, категорией, ответственным, статусом, приоритетом и датами.
- **TicketComment** — комментарии к заявке и автор; каскадно удаляются вместе с тикетом.
- **TicketHistory** — журнал изменений; пользователь может быть удалён, запись сохранится.

Связи: User 1:N Ticket (author), User 1:N Ticket (assignee), Category 1:N Ticket, Ticket 1:N TicketComment, User 1:N TicketComment, Ticket 1:N TicketHistory, User 1:N TicketHistory.

```mermaid
erDiagram
  USER ||--o{ TICKET : creates
  USER o|--o{ TICKET : assigned
  CATEGORY ||--o{ TICKET : classifies
  TICKET ||--o{ TICKET_COMMENT : has
  USER ||--o{ TICKET_COMMENT : writes
  TICKET ||--o{ TICKET_HISTORY : records
  USER o|--o{ TICKET_HISTORY : performs
  USER { int id PK
    string username
    string email UK
    string role
  }
  CATEGORY { int id PK
    string name UK
    text description
  }
  TICKET { int id PK
    string number UK
    string title
    text description
    string status
    string priority
    text resolution
    int author_id FK
    int assignee_id FK
    int category_id FK
  }
  TICKET_COMMENT { int id PK
    int ticket_id FK
    int author_id FK
    text text
  }
  TICKET_HISTORY { int id PK
    int ticket_id FK
    int user_id FK
    string change_type
    text old_value
    text new_value
  }
```

