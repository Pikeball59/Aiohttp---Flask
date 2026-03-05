REST API на aiohttp для сайта объявлений. Переписан с Flask.

## Возможности
- ✅ Регистрация, вход (JWT)
- ✅ Создание/просмотр/редактирование/удаление объявлений
- ✅ Редактировать/удалять может только владелец

## Быстрый старт

### Docker
```bash
cp .env.example .env
docker-compose up --build
```

### Локально
```bash
pip install -r requirements.txt
python server.py
```

Сервер: http://localhost:8000

## API

### Авторизация
| Метод | URL | Тело запроса |
|-------|-----|--------------|
| POST | `/register` | `{"username", "email", "password"}` |
| POST | `/login` | `{"email", "password"}` |

### Объявления
| Метод | URL | Тело запроса | Auth |
|-------|-----|--------------|------|
| POST | `/advertisements` | `{"title", "description"}` | ✅ |
| GET | `/advertisements/{id}` | - | ❌ |
| PATCH | `/advertisements/{id}` | `{"title", "description"}` (опционально) | ✅* |
| DELETE | `/advertisements/{id}` | - | ✅* |

\* только владелец

## Примеры

```bash
# Регистрация
curl -X POST localhost:8000/register -H "Content-Type: application/json" \
  -d '{"username":"ivan","email":"ivan@mail.com","password":"123"}'

# Вход (получите токен)
curl -X POST localhost:8000/login -H "Content-Type: application/json" \
  -d '{"email":"ivan@mail.com","password":"123"}'

# Создать объявление (с токеном)
curl -X POST localhost:8000/advertisements -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" -d '{"title":"Велосипед","description":"Горный"}'

# Получить объявление
curl localhost:8000/advertisements/1

# Обновить (только владелец)
curl -X PATCH localhost:8000/advertisements/1 -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" -d '{"title":"Новый заголовок"}'

# Удалить (только владелец)
curl -X DELETE localhost:8000/advertisements/1 -H "Authorization: Bearer TOKEN"
```

## Тестирование
```bash
python requests_api.py
```

## Переменные окружения (.env)
```env
POSTGRES_USER='имя пользователя БД'
POSTGRES_PASSWORD='пароль БД'
POSTGRES_DB='название базы данных'
JWT_SECRET_KEY='секретный ключ для JWT'

```

## Коды ответов
- **200** - OK
- **201** - создано
- **204** - удалено
- **400** - неверный запрос
- **401** - не авторизован
- **403** - недостаточно прав
- **404** - не найдено
- **409** - уже существует

## Структура
```
├── server.py
├── models.py
├── views.py
├── routes.py
├── auth.py
├── requests_api.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```
```