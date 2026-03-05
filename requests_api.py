import requests

HOST = 'http://127.0.0.1:8000'

def register(username, email, password):
    resp = requests.post(f'{HOST}/register',
                         json={'username': username, 'email': email, 'password': password})
    print(f'Register: {resp.status_code}')
    if resp.status_code == 201:
        print('User created:', resp.json())
    else:
        print('Error:', resp.json())
    return resp.status_code == 201

def login(email, password):
    resp = requests.post(f'{HOST}/login', json={'email': email, 'password': password})
    print(f'Login: {resp.status_code}')
    if resp.status_code == 200:
        data = resp.json()
        token = data['access_token']
        print('Login successful, token:', token[:20] + '...')
        return token
    else:
        print('Error:', resp.json())
        return None

def create_ad(token, title, description):
    headers = {'Authorization': f'Bearer {token}'}
    resp = requests.post(f'{HOST}/advertisements',
                         json={'title': title, 'description': description},
                         headers=headers)
    print(f'Create ad: {resp.status_code}')
    print(resp.json())
    return resp.json().get('id')

def get_ad(ad_id):
    resp = requests.get(f'{HOST}/advertisements/{ad_id}')
    print(f'Get ad {ad_id}: {resp.status_code}')
    print(resp.json())

def patch_ad(token, ad_id, updates):
    headers = {'Authorization': f'Bearer {token}'}
    resp = requests.patch(f'{HOST}/advertisements/{ad_id}',
                          json=updates,
                          headers=headers)
    print(f'Patch ad {ad_id}: {resp.status_code}')
    print(resp.json())

def delete_ad(token, ad_id):
    headers = {'Authorization': f'Bearer {token}'}
    resp = requests.delete(f'{HOST}/advertisements/{ad_id}', headers=headers)
    print(f'Delete ad {ad_id}: {resp.status_code}')
    if resp.status_code == 204:
        print('Deleted (no content)')
    else:
        print(resp.json())

if __name__ == '__main__':
    print('=== ТЕСТИРОВАНИЕ API ===')

    # Регистрация
    print('\n--- Регистрация пользователя ---')
    register('testuser', 'test@example.com', 'secret123')

    # Логин
    print('\n--- Логин ---')
    token = login('test@example.com', 'secret123')
    if not token:
        exit(1)

    print('\n--- Создание объявления ---')
    ad_id = create_ad(token, 'Selling an aquarium fish', 'Neon fish, really cool')

    if ad_id:
        print('\n--- Получение объявления ---')
        get_ad(ad_id)

        print('\n--- Обновление объявления ---')
        patch_ad(token, ad_id, {
            'title': 'Selling a rare neon fish',
            'description': 'Very cool, price down'
        })

        print('\n--- Получение обновленного объявления ---')
        get_ad(ad_id)

        print('\n--- Удаление объявления ---')
        delete_ad(token, ad_id)

        print('\n--- Проверка удаления ---')
        get_ad(ad_id)