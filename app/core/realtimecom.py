from fastapi import Request, WebSocket
import asyncio
import json

class GlobalPostNotifier:
    def __init__(self):
        self.listeners: set[asyncio.Queue] = set()

    async def subscribe(self):
        """Creates a new queue for a new visitor."""
        queue = asyncio.Queue()
        self.listeners.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue):
        """Removes the queue when the visitor leaves."""
        self.listeners.remove(queue)

    async def notify_all(self, post_title: str):
        """Broadcasts the title to every active listener."""
        # Task 2 logic: Push a title whenever a new Post is created 
        # message = f"data: New post just published: {post_title}\n\n"
        # for queue in self.listeners:
        #     await queue.put(message)
        payload = {"title": post_title} 
        message = f"data: {json.dumps(payload)}\n\n"
        
        for queue in self.listeners:
            await queue.put(message)


notifier = GlobalPostNotifier()

async def event_generator(request:Request, queue:asyncio.Queue):
    try:
        while True:
            # 2. Check if the user is still there
            if await request.is_disconnected():
                print("Disconnected")
                break
            try:
                print("Waiting for Msg")
                # data = await asyncio.wait_for(queue.get(), 1.0)
                data = await queue.get()
                print(f"Sending {data}")
                yield data
            except asyncio.TimeoutError:
                continue
    finally:
        print("Unsubscribed")
        notifier.unsubscribe(queue)
        
        
class ConnectionManager:
    def __init__(self):
        # Dictionary to store lists of websockets for each post_id
        # Format: { post_id: [WebSocket1, WebSocket2] }
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, post_id: int):
        await websocket.accept()
        if post_id not in self.active_connections:
            self.active_connections[post_id] = []
        self.active_connections[post_id].append(websocket)

    def disconnect(self, websocket: WebSocket, post_id: int):
        if post_id in self.active_connections:
            self.active_connections[post_id].remove(websocket)
            if not self.active_connections[post_id]:
                del self.active_connections[post_id]

    async def broadcast_to_post(self, post_id: int, message: dict):
        """Send a message only to users connected to a specific post_id."""
        if post_id in self.active_connections:
            for connection in self.active_connections[post_id]:
                # send_json automatically serializes the dict
                await connection.send_json(message)

manager = ConnectionManager()