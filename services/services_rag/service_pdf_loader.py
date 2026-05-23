from pypdf import PdfReader

class PDFLoaderService:
    def __init__(self,logger):
        self.logger = logger
    
    def load_pdf(self,path:str):
        reader = PdfReader(path)
        full_text = ""

        for page in reader.pages:
            text = page.extract_text()

            if text:
                full_text += text + '\n'
        
        return full_text
    
