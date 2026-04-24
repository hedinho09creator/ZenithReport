import os

class Config:
    # Chave secreta para segurança do Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'chave-secreta-zenith-2026'
    
    # Esta é a linha que está faltando e causando o erro:
    LOG_FILE = '/home/ZenithReport/logs/app.log'
    
    DEBUG = False
    TESTING = False