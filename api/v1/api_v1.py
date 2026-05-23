from fastapi import APIRouter
from api.v1.routes import route_test
from api.v1.routes.users import route_users
from api.v1.routes.agents import routes_agents
from api.v1.routes.users import route_users
from api.v1.routes.agents.routes_agents import interview_router

api_router_v1 = APIRouter()


api_router_v1.include_router(route_test.router,prefix="/checking")


# AUTH Routes Group (ARG)
api_router_v1.include_router(route_users.router,prefix="/auth/onboard")
api_router_v1.include_router(route_users.login_router,prefix="/auth/login")
api_router_v1.include_router(route_users.otp_router,prefix="/auth/login/otp-auth")

api_router_v1.include_router(routes_agents.interview_router,prefix="/interview")

api_router_v1.include_router(routes_agents.router,prefix="/chat")
api_router_v1.include_router(route_users.rag_router,prefix="/upload-document")
api_router_v1.include_router(route_users.retrieval_router,prefix="/retrieval")


