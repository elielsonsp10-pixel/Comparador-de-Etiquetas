from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from io import BytesIO
import json, os
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
import pytesseract

BASE=Path(__file__).resolve().parent
MAX_BYTES=12*1024*1024
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/','/index.html'):
            self.send_error(404);return
        data=(BASE/'celular_etiquetas.html').read_bytes()
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_POST(self):
        if self.path!='/ocr':self.send_error(404);return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=MAX_BYTES:raise ValueError('Foto vazia ou maior que 12 MB.')
            raw=self.rfile.read(size)
            with Image.open(BytesIO(raw)) as im:
                if im.width*im.height>30000000:raise ValueError('Imagem grande demais.')
                im=ImageOps.exif_transpose(im).convert('RGB')
            if im.width<1400:
                factor=min(3,1400/im.width)
                im=im.resize((round(im.width*factor),round(im.height*factor)))
            im=ImageEnhance.Contrast(ImageOps.grayscale(im)).enhance(1.6)
            im=im.filter(ImageFilter.SHARPEN)
            text=pytesseract.image_to_string(im,lang='eng',config='--psm 11')
            self.reply(200,{'text':text.strip()})
        except Exception as e:self.reply(400,{'error':str(e)})
    def reply(self,status,obj):
        data=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def log_message(self,fmt,*args):pass
if __name__=='__main__':
    host='0.0.0.0';port=int(os.environ.get('PORT','8765'))
    print('Comparador de etiquetas iniciado. Porta:',port,flush=True)
    print('No celular, abra http://IP_DO_COMPUTADOR:8765',flush=True)
    print('O computador e o celular precisam estar na mesma rede Wi-Fi.',flush=True)
    ThreadingHTTPServer((host,port),Handler).serve_forever()
