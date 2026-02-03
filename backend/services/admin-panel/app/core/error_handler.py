from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        msg = str(exc.orig).lower()

        if "unique constraint" in msg or "unique violation" in msg:
            return JSONResponse(
                status_code=400,
                content={"detail": "Já existe um registro com estes dados (violação de unicidade)."}
            )

        return JSONResponse(
            status_code=400,
            content={"detail": "Erro de integridade de dados."}
        )
