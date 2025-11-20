import json
from channels.generic.websocket import AsyncWebsocketConsumer
import redis
from asgiref.sync import sync_to_async
import os

class CounterConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'counter_updates'
        
        # Определяем окружение
        is_production = os.getenv('DJANGO_ENV') == 'production'
        
        # Создаем Redis клиент в зависимости от окружения
        try:
            if is_production:
                # Production: Unix socket
                self.redis_client = redis.Redis(
                    unix_socket_path='/home/u35459/redis.socket',
                    decode_responses=True,
                    socket_connect_timeout=5
                )
            else:
                # Development: TCP
                self.redis_client = redis.Redis(
                    host='127.0.0.1',
                    port=6379,
                    decode_responses=True,
                    socket_connect_timeout=5
                )
            
            # Тестируем подключение
            await sync_to_async(self.redis_client.ping)()
            print("✅ Redis подключен успешно")
            
        except Exception as e:
            print(f"❌ Redis недоступен: {e}")
            self.redis_client = None
        
        # Присоединяемся к группе
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        await self.send_current_count()

    async def send_current_count(self):
        """Отправляет текущее значение счетчика"""
        try:
            if self.redis_client:
                count = await sync_to_async(self.redis_client.get)('button_count') or '0'
            else:
                count = '0'
                
            await self.send(text_data=json.dumps({
                'type': 'count_update',
                'count': count
            }))
        except Exception as e:
            print(f"Ошибка при отправке счетчика: {e}")
            await self.send(text_data=json.dumps({
                'type': 'count_update',
                'count': '0'
            }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        
        if hasattr(self, 'redis_client') and self.redis_client:
            self.redis_client.close()

    async def receive(self, text_data):
        try:
            text_data_json = json.loads(text_data)
            action = text_data_json.get('action')
            
            if action == 'increment':
                await self.increment_counter()
                
        except Exception as e:
            print(f"Ошибка в receive: {e}")

    async def increment_counter(self):
        """Увеличивает счетчик и рассылает обновление"""
        try:
            if self.redis_client:
                new_count = await sync_to_async(self.redis_client.incr)('button_count')
            else:
                # Если Redis недоступен, используем фиктивное значение
                new_count = 0
            
            # Отправляем обновление всем в группе
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'count_message',
                    'count': new_count
                }
            )
                
        except Exception as e:
            print(f"Ошибка при увеличении счетчика: {e}")

    async def count_message(self, event):
        """Обрабатывает сообщения от группы"""
        count = event['count']
        
        await self.send(text_data=json.dumps({
            'type': 'count_update',
            'count': count
        }))