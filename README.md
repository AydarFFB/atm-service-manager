
## Инструкция по развертыванию в Ubuntu / WSL

### 1. Установка системных зависимостей и инструментов сборки
```bash
sudo apt update && sudo apt install -y python3-venv build-essential python3-dev
2. Настройка виртуального окружения
python3 -m venv venv
source venv/bin/activate
3. Установка зависимостей Python
pip install -r requirements.txt



















# ATM Service Manager

## Готово

### Инфраструктура

* [x] Django
* [x] SQLite
* [x] Git
* [x] GitHub (SSH)

---

### Банкоматы

* [x] ATM
* [x] Поиск
* [x] Статусы
* [x] Привязка к региону

---

### Регионы

* [x] Region
* [x] Назначение начальника региона (Manager)

---

### Пользователи

* [x] UserProfile
* [x] User
* [x] Region
* [x] Role

Роли:

* [x] SUPER_ADMIN
* [x] REGION_ADMIN
* [x] SERVICE_ENGINEER
* [x] BANK_EMPLOYEE

---

### Заявки

* [x] Ticket
* [x] Привязка к ATM
* [x] Исполнитель = User
* [x] Статусы:

  * Новая
  * В работе
  * Ожидание
  * Завершена

---

### Ремонты

* [x] Repair
* [x] История ремонтов

---

## Следующий этап

### Права доступа

* [ ] SUPER_ADMIN полный доступ
* [ ] REGION_ADMIN работает только со своим регионом
* [ ] SERVICE_ENGINEER видит только заявки своего региона
* [ ] BANK_EMPLOYEE видит только свои заявки

### Пользователи

* [ ] REGION_ADMIN создает сервисников
* [ ] REGION_ADMIN создает сотрудников банка
* [ ] Автоматическая проверка ролей

### Заявки

* [ ] Кнопка "Взять в работу"
* [ ] Фото заявки
* [ ] История изменения статусов

### Ремонты

* [ ] Фото до ремонта
* [ ] Фото после ремонта
* [ ] Запчасти

### Документы

* [ ] PDF-акты

### Статистика

* [ ] Панель SUPER_ADMIN
* [ ] Панель REGION_ADMIN

### Production

* [ ] PostgreSQL
* [ ] Docker
* [ ] Nginx
* [ ] HTTPS

