# Autenticação e autorização

## Preparar o ambiente

No PowerShell, na pasta mini-biblioteca, instale as dependências no mesmo
ambiente virtual que executará o Django:

```powershell
python -m pip install -r requirements.txt
```

Configure o arquivo ".env" com base no ".env.example". Esta aplicação usa
"users.User" como usuário personalizado e autentica por e-mail e senha.

## Banco novo

Em um banco novo, execute:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

As telas ficam em "/conta/entrar/" e "/conta/cadastro/". Após o login, o usuário
vai para a lista de livros. O botão "Sair" encerra a sessão e retorna ao
login.

## Banco que já usava auth.User

Faça um backup antes. O modelo personalizado reutiliza a tabela
"auth_user" e as tabelas de grupos e permissões existentes, preservando IDs,
senhas e vínculos. Não apague essas tabelas nem copie os usuários para outra
tabela.

### 1. Resolva e-mails repetidos

O e-mail precisa ser único. no PostgreSQL:

```sql
SELECT email, COUNT(*)
FROM auth_user
GROUP BY email
HAVING COUNT(*) > 1;
```

Confirme com os titulares qual endereço válido deve ser usado por cada conta. Não apague contas nem atribua endereços arbitrários. A migração
users.0002_alter_user_email valida a unicidade e interrompe sem aplicar a
restrição enquanto houver duplicatas.

### 2. Reconcilie o histórico antigo

Como o histórico existente já tem admin.0001_initial, o Django pode reportar
que essa migração foi aplicada antes da dependência users.0001_initial.
Depois do backup e de resolver os e-mails, abra o shell:

```powershell
python manage.py shell
```

Registre somente a migração inicial de "users" como aplicada. A tabela que
ela criaria já existe como "auth_user":

```python
from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("""
        INSERT INTO django_migrations (app, name, applied)
        SELECT 'users', '0001_initial', CURRENT_TIMESTAMP
        WHERE NOT EXISTS (
            SELECT 1 FROM django_migrations
            WHERE app = 'users' AND name = '0001_initial'
        )
    """)
```

Saia do shell e aplique as migrações restantes:

```powershell
python manage.py migrate
python manage.py showmigrations users biblioteca
```

## CSRF no login

O formulário de login inclui {% csrf_token %} e o middleware CSRF permanece
ativo. Se o 403 persistir, confira o campo “Reason given for
failure” na página de erro; não desative o middleware nem remova o token.

## Livros existentes

Não é possível inferir quem cadastrou os livros antigos. A migração deixa
registered_by vazio nesses registros; eles não poderão ser editados ou
excluídos pelas telas até que um responsável seja confirmado. Para atribuí-los depois de decidir quem deve assumir a responsabilidade:

```python
from biblioteca.models import Book
from users.models import User

responsavel = User.objects.get(email="bibliotecario@example.com")
Book.objects.filter(registered_by__isnull=True).update(registered_by=responsavel)
```
