from fastapi import FastAPI, Request
from postgrest import APIError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .routers import contratos,clientes,questionario, teste

app = FastAPI()

app.add_middleware(
 CORSMiddleware,
 allow_origins=[
    "https://www.selahconsultoria.com.br",
    "https://selahconsultoria.com.br",
    "http://localhost:5174",
    "http://localhost:5173"
],
 allow_credentials=True,
 allow_methods=["*"],
 allow_headers=["*"]
)

ERROR = {
 "23505" : (409, "Já existe um registro para esse cpf"),
 "23503" : (409, "Operação bloqueada : existe outro registro vinculado"),
 "23514" : (422, "Valor inválido para esse campo"),
}

@app.exception_handler(APIError)
async def tratar_erro(request : Request, exc : APIError):
 code = exc.code
 status, mensagem = ERROR.get(code,(500, "Erro ao consultar o banco de dados"))
 return JSONResponse(status_code=status, content={'detail' : mensagem})

app.include_router(clientes.router_v1, prefix='/v1')
app.include_router(contratos.router_v1, prefix='/v1')
app.include_router(questionario.router_v1, prefix='/v1')
app.include_router(teste.router_teste, prefix="")


 


 
 

