from fastapi import HTTPException, Header, Body, FastAPI, Response, Request
from postgrest import APIError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .auth import supabase
from pydantic import BaseModel
from supabase_auth.errors import AuthApiError
from .routers import contratos,clientes,questionario
from .core.security import id_user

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
 
class JsonData(BaseModel):
 email : str
 senha : str

@app.post("/login")
async def login(data : JsonData):
 try :

  email = data.email
  password = data.senha

  response = supabase.auth.sign_in_with_password({
   "email": email,
   "password": password
  })

  token = response.session.access_token
  user_data = response.user
  
  return {
   "token": token,
   "email" : user_data.email
  }
 except AuthApiError:
  raise HTTPException(status_code=401, detail="Credenciais Inválidas")

@app.get("/dados_user")
async def dados_user(authorization : str = Header(...)):
 id_usuário = id_user(authorization)

 if not id_usuário:
  raise HTTPException(status_code=401, detail="Usuário não cadastrado")
 
 user_data = supabase.table("usuarios").select("nome, email").eq("id", id_usuário).single().execute()

 return {
  "nome" : user_data.data["nome"],
  "email": user_data.data["email"],
 }

app.include_router(clientes.router_v1, prefix='/v1')
app.include_router(contratos.router_v1, prefix='/v1')
app.include_router(questionario.router_v1, prefix='/v1')


 


 
 

