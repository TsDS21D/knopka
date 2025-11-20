// test_redis.js
import { createClient } from 'redis';

async function testRedis() {
    const client = createClient({
        socket: {
            host: 'localhost',
            port: 6379
        }
    });

    client.on('error', (err) => console.log('Redis Client Error', err));
    client.on('connect', () => console.log('Redis Client Connected'));

    try {
        await client.connect();
        await client.set('key', 'Hello from Redis!');
        const value = await client.get('key');
        console.log('Retrieved value:', value);
        
        await client.set('counter', '100');
        await client.incr('counter');
        const counter = await client.get('counter');
        console.log('Counter value:', counter);
        
    } catch (err) {
        console.error('Error:', err);
    } finally {
        await client.quit();
    }
}

testRedis();