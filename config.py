import mysql.connector

class Config(object):
    SECRET_KEY = "ClaveSecreta"
    SESSION_COOKIE_SECURE = False


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://EMPT:Banquito02@127.0.0.1:3307/taqueria"
    SQLALCHEMY_TRACK_MODIFICATIONS = False