from aiohttp import web
from views import (
    register, login, get_ad,
    create_ad, patch_ad, delete_ad
)

routes = web.RouteTableDef()

# авторизация
routes.post('/register')(register)
routes.post('/login')(login)

# получение объявлений
routes.get('/advertisements/{id:\d+}')(get_ad)

# требуют авторизацию
routes.post('/advertisements')(create_ad)
routes.patch('/advertisements/{id:\d+}')(patch_ad)
routes.delete('/advertisements/{id:\d+}')(delete_ad)

# проверка
async def root(request):
    return web.Response(text='Aiohttp Advertisements API is running')

routes.get('/')(root)