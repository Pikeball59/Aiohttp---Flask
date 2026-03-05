from aiohttp import web
import pydantic
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models import (
    AsyncSessionLocal, UserModel, AdModel,
    CreateUserModel, LoginUserModel, CreateAdModel,
    UpdateAdModel, HTTPError
)
from auth import hash_password, check_password, create_access_token, decode_token

async def _serialize_ad(ad):
    """ Функция для сериализации объявления"""
    return {
        'id': ad.id,
        'title': ad.title,
        'description': ad.description,
        'created_at': ad.created_at.isoformat() if ad.created_at else None,
        'owner': ad.user.username if ad.user else ad.owner,
    }


async def get_current_user(request: web.Request) -> int:
    """Получение текущего пользователя из JWT токена"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        raise HTTPError(401, 'Missing or invalid token')

    token = auth_header[7:]
    try:
        payload = decode_token(token)
        user_id = payload.get('sub')
        if not user_id:
            raise HTTPError(401, 'Invalid token')
        return int(user_id)
    except Exception:
        raise HTTPError(401, 'Invalid token')

# Регистрация пользователя
async def register(request: web.Request) -> web.Response:
    try:
        data = await request.json()
    except Exception:
        raise HTTPError(400, 'Invalid JSON')

    try:
        validated = CreateUserModel(**data).model_dump()
    except pydantic.ValidationError as er:
        raise HTTPError(400, er.errors())

    async with AsyncSessionLocal() as session:
        # Проверяем, существует ли пользователь с таким email или username
        existing = await session.execute(
            select(UserModel).where(
                (UserModel.email == validated['email']) |
                (UserModel.username == validated['username'])
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPError(409, 'User with this email or username already exists')

        user = UserModel(
            username=validated['username'],
            email=validated['email'],
            password_hash=hash_password(validated['password'])
        )
        session.add(user)
        await session.commit()

        return web.json_response({
            'id': user.id,
            'username': user.username,
            'email': user.email
        }, status=201)

# Логин пользователя
async def login(request: web.Request) -> web.Response:
    try:
        data = await request.json()
    except Exception:
        raise HTTPError(400, 'Invalid JSON')

    try:
        validated = LoginUserModel(**data).model_dump()
    except pydantic.ValidationError as er:
        raise HTTPError(400, er.errors())

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(UserModel).where(UserModel.email == validated['email'])
        )
        user = result.scalar_one_or_none()

        if not user or not check_password(validated['password'], user.password_hash):
            raise HTTPError(401, 'Invalid email or password')

        token = create_access_token({'sub': user.id, 'username': user.username, 'email': user.email})
        return web.json_response({
            'access_token': token,
            'token_type': 'bearer',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        })

# Получение объявления (GET)
async def get_ad(request: web.Request) -> web.Response:
    ad_id = int(request.match_info['id'])

    async with AsyncSessionLocal() as session:
        query = select(AdModel).where(AdModel.id == ad_id).options(selectinload(AdModel.user))
        result = await session.execute(query)
        ad = result.scalar_one_or_none()

        if ad is None:
            raise HTTPError(404, 'Ad not found')

        return web.json_response(await _serialize_ad(ad))


# Создание объявления (POST)
async def create_ad(request: web.Request) -> web.Response:
    user_id = await get_current_user(request)

    try:
        data = await request.json()
    except Exception:
        raise HTTPError(400, 'Invalid JSON')

    try:
        validated = CreateAdModel(**data).model_dump()
    except pydantic.ValidationError as er:
        raise HTTPError(400, er.errors())

    async with AsyncSessionLocal() as session:
        # Получаем пользователя для owner
        user = await session.get(UserModel, user_id)
        if not user:
            raise HTTPError(404, 'User not found')

        ad = AdModel(
            user_id=user_id,
            owner=user.username,  # owner берется из username пользователя
            **validated
        )
        session.add(ad)
        await session.commit()

        # Загружаем пользователя для ответа
        await session.refresh(ad, ['user'])

        return web.json_response(await _serialize_ad(ad), status=201)

# Обновление объявления (PATCH)
async def patch_ad(request: web.Request) -> web.Response:
    user_id = await get_current_user(request)
    ad_id = int(request.match_info['id'])

    try:
        data = await request.json()
    except Exception:
        raise HTTPError(400, 'Invalid JSON')

    try:
        validated = UpdateAdModel(**data).model_dump(exclude_unset=True)
    except pydantic.ValidationError as er:
        raise HTTPError(400, er.errors())

    async with AsyncSessionLocal() as session:
        ad = await session.get(AdModel, ad_id)
        if ad is None:
            raise HTTPError(404, 'Ad not found')

        # Проверяем, является ли пользователь владельцем
        if ad.user_id != user_id:
            raise HTTPError(403, 'You can only update your own ads')

        for key, value in validated.items():
            setattr(ad, key, value)

        await session.commit()
        await session.refresh(ad, ['user'])

        return web.json_response(await _serialize_ad(ad))

# Удаление объявления (DELETE)
async def delete_ad(request: web.Request) -> web.Response:
    user_id = await get_current_user(request)
    ad_id = int(request.match_info['id'])

    async with AsyncSessionLocal() as session:
        ad = await session.get(AdModel, ad_id)
        if ad is None:
            raise HTTPError(404, 'Ad not found')

        # Проверяем, является ли пользователь владельцем
        if ad.user_id != user_id:
            raise HTTPError(403, 'You can only delete your own ads')

        await session.delete(ad)
        await session.commit()
        return web.Response(status=204)