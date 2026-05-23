import asyncio
import httpx
import websockets
import json

BASE_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000"

SESSION_ID = "test-session-002"
USER_ID = "test-user-002"


async def test_interview_flow():

    print("\n" + "=" * 50)
    print("INTERVIEW AGENT - FLOW TEST")
    print("=" * 50)

    async with httpx.AsyncClient() as client:

        print("\n[1] POST /api/interview/start")

        try:
            response = await client.post(
                f"{BASE_URL}/api/interview/start",
                json={
                    "session_id": SESSION_ID,
                    "user_id": USER_ID
                }
            )

            data = response.json()

            print(f"Status: {response.status_code}")
            print(json.dumps(data, indent=2))

            session_active = data.get(
                "can_start_session",
                False
            )

            user_active = data.get(
                "user_active",
                False
            )

            if not session_active or not user_active:
                print("\n❌ Auth check failed")
                return

            print("\n✅ Auth Passed")

        except Exception as e:
            print(f"\n❌ Start Failed: {e}")
            return

    print("\n[2] Connecting WebSocket...")

    ws_url = (
        f"{WS_URL}/api/interview/ws/"
        f"{SESSION_ID}"
    )

    print(f"URL: {ws_url}")

    try:

        async with websockets.connect(ws_url) as ws:

            print("✅ WebSocket Connected")

            print("\n[3] Waiting for mediator...")

            while True:

                try:

                    message = await ws.recv()

                    print("\n" + "=" * 50)
                    print("MESSAGE RECEIVED")
                    print("=" * 50)

                    try:
                        parsed = json.loads(message)

                        print(
                            json.dumps(
                                parsed,
                                indent=2
                            )
                        )

                    except Exception:
                        print(message)

                except websockets.ConnectionClosed:
                    print(
                        "\n❌ WebSocket Closed"
                    )
                    break

                except Exception as e:
                    print(
                        f"\n❌ Receive Error: {e}"
                    )
                    break

    except Exception as e:
        print(
            f"\n❌ WebSocket Connection Failed: {e}"
        )


if __name__ == "__main__":
    asyncio.run(
        test_interview_flow()
    )