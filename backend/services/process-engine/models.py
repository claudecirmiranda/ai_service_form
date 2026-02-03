from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Aqui você define as tabelas do serviço
# Exemplo:
# from sqlalchemy import Column, Integer, String
#
# class Example(Base):
#     __tablename__ = "examples"
#     id = Column(Integer, primary_key=True, index=True)
#     name = Column(String, index=True)