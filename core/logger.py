from loguru import logger
class LogManager:
    def __init__(self):

        self.logger = logger
    

    def info(self,message:str):
        self.logger.info(message)
    
    def warning(self,message:str):
        self.logger.warning(message)

    def error(self,message:str):
        self.logger.error(message)

    def exception(self, e : Exception):
        self.logger.exception(e)


logger = LogManager()