class ConnectionManager:
    def __init__(self):
        self.active_connection={}


    
    async def connect(
            self,
            session_id,
            websocket
    ):
        await websocket.accept()

        self.active_connection[session_id] = websocket

    

    async def send_message(
            self,
            session_id,
            message
    ):
        websocket = self.active_connection.get(session_id)

        if websocket:
            await websocket.send_text(
                message
            )
    
    def disconnect(
            self,
            session_id
    ):
        
        self.active_connection.pop(
            session_id,
            None
        )



connection_manager = ConnectionManager()