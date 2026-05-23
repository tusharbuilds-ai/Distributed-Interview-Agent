class TextCleanerService:
    def clean(self,text:str):
        text = text.replace("\n"," ")

        text="".join(text.split())

        return text