import json
import os
import random
import shutil
import time
import urllib.request
import zipfile
import re
from pathlib import Path
import stripe
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
import secrets
from datetime import datetime, timezone, timedelta
import asyncio
from contextlib import asynccontextmanager
import threading
import smtplib
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid
import copy

coda_lock = threading.Lock()

load_dotenv()

async def pulizia():
    while True:
        for key, element in list(temp_prompts.items()):
            if (datetime.now() - datetime.fromisoformat(element["data"])).days >= 7:
                temp_prompts.pop(key, None)
        for key, element in list(tokens.items()):
            if element["downloaded"] == True:
                if (datetime.now() - datetime.fromisoformat(element["date"])).days >= 7:
                    os.remove(os.path.join(r"C:\Users\moran\Documents\Progetti\apiLc\files", f"order_{key}.zip"))
                    tokens.pop(key, None)
        for key, element in list(downloads.items()):
            if (datetime.now() - datetime.fromisoformat(element["data"])).days >= 7:
                downloads.pop(key, None)

        salva()
        
        await asyncio.sleep(86400)
    
@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(pulizia())
    yield
    task.cancel()


app = FastAPI(docs_url=None,redoc_url=None, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

stripe.api_key = os.getenv("STRIPE_API_KEY")

WEBHOOK_KEY = os.getenv("WEBHOOK_KEY")

SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = 587
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

with open(r"mail\file_pronti.html", "r") as f:
    email_html = f.read()

log_file = "errors.log"

with open("workflow_img.json", "r") as f:
    workflow_img = json.load(f)

with open("workflow_video.json", "r") as f:
    workflow_video = json.load(f)

with open("workflow_continua_video.json", "r") as f:
    workflow_continua_video = json.load(f)

try:
    with open("order_number.txt", "r") as f:
        order_number = int(f.read())
except:
    order_number = 0
try:
    with open("temp_prompts.json", "r") as f:
        temp_prompts = json.load(f)
except:
    temp_prompts = {}
try:
    with open("tokens.json", "r") as f:
        tokens = json.load(f)
except:
    tokens = {}
try:
    with open("downloads.json", "r") as f:
        downloads = json.load(f)
except:
    downloads = {}

def salva():
    with open("order_number.txt", "w") as f:
        f.write(str(order_number))

    with open("temp_prompts.json", "w") as f:
        json.dump(temp_prompts, f)

    with open("tokens.json", "w") as f:
        json.dump(tokens, f)

    with open("downloads.json", "w") as f:
        json.dump(downloads, f)

def genera_contenuti(order, tipo, prompt, email_cliente, quantita=1, durata=False):
    global workflow_img, workflow_video, workflow_continua_video, tokens
    with coda_lock:
        tokens[str(order)]["start_date"] = datetime.now(timezone.utc).isoformat()
        if tipo == "img":
            if quantita > 1:
                frasi = [f.strip() for f in re.split('\n', prompt.strip()) if f.strip()]
                #frasi = [
                #    f"{frasi[i]} + {frasi[i+1]}" if i + 1 < len(frasi) else frasi[i]
                #    for i in range(0, len(frasi), 2)
                #]
                prompt_tmp = frasi[0]

            if not quantita > 1:
                workflow_img["30:19"]["inputs"]["value"] = prompt
                workflow_img["30:3"]["inputs"]["seed"] = random.randint(1, 999999999)
                
                data = json.dumps({"prompt": workflow_img}).encode("utf-8")
                req = urllib.request.Request(
                    "http://127.0.0.1:8188/prompt",
                    data=data,
                    headers = {"Content-Type": "application/json"}
                )
                res = json.loads(urllib.request.urlopen(req).read())
                prompt_id = res["prompt_id"]

                while True:
                    hist_res = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{prompt_id}").read())
                    if prompt_id in hist_res:
                        outputs = hist_res[prompt_id]["outputs"]
                        break
                    time.sleep(0.5)
            else:
                while len(frasi) != 0:
                    workflow_img["30:19"]["inputs"]["value"] = frasi[0]
                    workflow_img["30:3"]["inputs"]["seed"] = random.randint(1, 999999999)
                    
                    data = json.dumps({"prompt": workflow_img}).encode("utf-8")
                    req = urllib.request.Request(
                        "http://127.0.0.1:8188/prompt",
                        data=data,
                        headers = {"Content-Type": "application/json"}
                    )
                    res = json.loads(urllib.request.urlopen(req).read())
                    prompt_id = res["prompt_id"]

                    while True:
                        hist_res = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{prompt_id}").read())
                        if prompt_id in hist_res:
                            outputs = hist_res[prompt_id]["outputs"]
                            break
                        time.sleep(0.5)

                    frasi.pop(0)
        if tipo == "video":
            if durata:
                frasi = [f.strip() for f in re.split('\n', prompt.strip()) if f.strip()]
                #frasi = [
                #    f"{frasi[i]} + {frasi[i+1]}" if i + 1 < len(frasi) else frasi[i]
                #    for i in range(0, len(frasi), 2)
                #]
                prompt_tmp = frasi[0]
                frasi.pop(0)
            if durata:
                workflow_video["405:376"]["inputs"]["value"] = prompt_tmp
            else:
                workflow_video["405:376"]["inputs"]["value"] = prompt
            workflow_video["405:338"]["inputs"]["noise_seed"] = random.randint(1, 999999999)
            workflow_video["405:339"]["inputs"]["noise_seed"] = random.randint(1, 999999999)
            
            data = json.dumps({"prompt": workflow_video}).encode("utf-8")
            req = urllib.request.Request(
                "http://127.0.0.1:8188/prompt",
                data=data,
                headers = {"Content-Type": "application/json"}
            )
            res = json.loads(urllib.request.urlopen(req).read())
            prompt_id = res["prompt_id"]

            while True:
                hist_res = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{prompt_id}").read())
                if prompt_id in hist_res:
                    outputs = hist_res[prompt_id]["outputs"]
                    break
                time.sleep(0.5)

            if durata:
                while len(frasi) != 0:
                    nome_file = [f["filename"] for o in outputs.values() for v in o.values() if isinstance(v, list) for f in v if isinstance(f, dict) and "filename" in f][0]
                    path_video = os.path.join(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output", nome_file)
                    temp_path = os.path.join(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\input", nome_file) + ".png"
                    os.system(f'ffmpeg -y -sseof -1 -i "{path_video}" -update 1 -q:v 1 "{temp_path}"')
                    prompt_temp = prompt + f'. La parte che devi generare è "{frasi[0]}". Assicurati che in base al prompt precedente non sbagli a creare personaggi, animali, audio o altre cose del genere. Continua la generazione'
                    workflow_continua_video["395"]["inputs"]["image"] = nome_file + ".png"
                    workflow_continua_video["398:376"]["inputs"]["value"] = prompt_temp
                    workflow_continua_video["398:339"]["inputs"]["noise_seed"] = random.randint(1, 999999999)
                    workflow_continua_video["398:338"]["inputs"]["noise_seed"] = random.randint(1, 999999999)

                    data = json.dumps({"prompt": workflow_continua_video}).encode("utf-8")
                    req = urllib.request.Request(
                        "http://127.0.0.1:8188/prompt",
                        data=data,
                        headers = {"Content-Type": "application/json"}
                    )
                    res = json.loads(urllib.request.urlopen(req).read())
                    prompt_id = res["prompt_id"]

                    while True:
                        hist_res = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{prompt_id}").read())
                        if prompt_id in hist_res:
                            outputs = hist_res[prompt_id]["outputs"]
                            break
                        time.sleep(0.5)

                    frasi.pop(0)

                out_dir = Path(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output")
                final_path = Path(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output\output.mp4")
                clips = sorted(out_dir.glob("*.mp4"))
                n = len(clips)

                if n == 1:
                    os.system(f'ffmpeg -y -i "{str(clips[0])}" -c copy "{final_path}"')
                elif n > 1:
                    ins = " ".join(f'-i "{c}"' for c in clips)
                    v_cat = "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v];"
                    a_cat = "".join(f"{'[0:a]' if i==1 else f'[a{i-1}]'}[{i}:a]acrossfade=d=0.3{'[a]' if i==n-1 else f'[a{i}]'};" for i in range(1, n))
                    os.system(f'ffmpeg -y {ins} -filter_complex "{v_cat}{a_cat[:-1]}" -map "[v]" -map "[a]" "{final_path}"')

                for c in clips:
                    c.unlink()


        shutil.rmtree(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\temp")
        os.makedirs(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\temp", exist_ok=True)

        shutil.make_archive(
            rf"C:\Users\moran\Documents\Progetti\apiLc\files\order_{order}",
            "zip",
            root_dir=r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output",
            base_dir="."
        )

        shutil.rmtree(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output")
        os.makedirs(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output", exist_ok=True)
        shutil.rmtree(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\input")
        os.makedirs(r"C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\input", exist_ok=True)

        msg_text = (
            f"Il suo file è pronto\n\n"
            f"Numero d'ordine: {str(order)}\n\n"
            f"Conservi questi dati per scaricare i suoi file da https://apilc.ch/download/"
            )

        email_link = f"https://apilc.ch/download?order={str(order)}"
        email_html_temp = copy.deepcopy(email_html)
        email_html_temp = email_html_temp.replace("{order}", str(order))
        email_html_temp = email_html_temp.replace("{link_download}", f"https://apilc.ch/download?order={str(order)}")
        
        msg = EmailMessage()
        msg["Subject"] = f"Ordine {order} - apiLc.ch"
        msg["From"] = formataddr(("apiLc Support", EMAIL_USER))
        msg["To"] = email_cliente
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain="apilc.ch")
        msg["Reply-To"] = EMAIL_USER
        msg["Importance"] = "normal"
        msg.set_content(msg_text)
        msg.add_alternative(email_html_temp, subtype="html")

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            server.send_message(msg)

        return {"status": "ok", "order": order}

class FormeDati(BaseModel):
    tipo: str
    quantita: int
    prompt: str
    durata: bool = False

@app.post("/order")
async def genera_checkout(dati: FormeDati):
    global order_number
    prezzo = 0
    if dati.tipo == "img":
        if dati.quantita < 1000:
            prezzo = dati.quantita * 0.01 * 100
        elif dati.quantita == 1000:
            prezzo = 500
        elif dati.quantita == 2500:
            prezzo = 1000
        elif dati.quantita == 5000:
            prezzo = 1500
        else:
            return {"status": "error"}
    elif dati.tipo == "video":
        prezzo = len([f.strip() for f in re.split('\n', dati.prompt.strip()) if f.strip()])/12 * 100
    else:
        return {"status": "error"}

    if prezzo < 100:
        prezzo = 100
        
    order_number += 1
    temp_prompts[str(order_number)] = {"prompt": dati.prompt, "data": datetime.now().isoformat()}

    tokens[str(order_number)] = {"token": secrets.token_urlsafe(192)[:256], "downloaded": False, "confirmed": False}
    
    session = stripe.checkout.Session.create(
        line_items=[{
            "price_data": {
                "currency": "eur",
                "product_data": {
                    "name": "apiLc Generazioni IA",
                },
                "unit_amount": int(round(prezzo)),
            },
            "quantity": 1,
        }],
        mode="payment",
        metadata = {
            "order": str(order_number),
            "tipo": dati.tipo,
            "quantita": str(dati.quantita),
            "durata": str(dati.durata),
            "token": tokens[str(order_number)]["token"]
        },
        success_url=f"https://apilc.ch/download?order={order_number}&token={tokens[str(order_number)]['token']}&new=true",
        cancel_url="https://apilc.ch",
        allow_promotion_codes=True
    )

    salva()
    
    return {"status": "ok", "url": session.url}

@app.post("/webhook/stripe")
async def stripe_webhook(request: Request, background_tasks: BackgroundTasks):
    global temp_prompts
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, WEBHOOK_KEY)
    except:
        raise HTTPException(status_code=400, detail="Tentata falsificazione di pagamento")

    if event["type"] == "checkout.session.completed":
        try:
            session = event["data"]["object"]
            meta = session["metadata"].to_dict()

            email_cliente = session["customer_details"]["email"]
            order = str(meta["order"])
            tipo = meta["tipo"]
            quantita = int(meta["quantita"])
            durata = str(meta.get("durata", "")).lower() == "true"
            
            tokens[order]["start_date"] = "Null"
            salva()
            background_tasks.add_task(genera_contenuti, str(order), tipo, temp_prompts[str(order)]["prompt"], email_cliente, quantita, durata)
            temp_prompts.pop(str(order), None)

            tokens[order]["confirmed"] = True

            if tipo == "img":
                durata_stimata = 10 * quantita
            elif tipo == "video":
                durata_stimata = 300 * quantita

            tokens[order]["estimated_seconds"] = durata_stimata
             
        except Exception as e:
            with open("errors.log", "a") as f:
                f.write(str(e))
            return {"status": "ok"}

    return {"status": "ok"}

class FormaDownload(BaseModel):
    order: str
    token: str
    
@app.post("/download")
async def download(dati: FormaDownload):
    try:
        ordine = tokens[dati.order]
    except:
        return {"status": "error", "detail": "Ordine non trovato"}
    if ordine["confirmed"] != True:
        return {"status": "error", "detail": "Ordine non pagato"}
    if ordine["token"] != dati.token:
        return {"status": "error", "detail": "Token non valido"}
    if f"order_{dati.order}.zip" not in os.listdir(r"C:\Users\moran\Documents\Progetti\apiLc\files"):
        return {"status": "wait", "estimated_seconds": ordine["estimated_seconds"], "start_date": ordine["start_date"]}
    ordine["date"] = datetime.now().isoformat()
    downloads[dati.token] = {"order": dati.order, "data": datetime.now().isoformat()}

    salva()
    
    return {"status": "ok"}

@app.get("/download/{token}")
async def scarica_file(token: str):
    try:
        file = downloads[token]["order"]
    except:
        return {"status": "error", "detail": "File non disponibile"}
    percorso_zip = os.path.join(r"C:\Users\moran\Documents\Progetti\apiLc\files", f"order_{file}.zip")

    tokens[str(file)]["downloaded"] = True

    salva()
    
    return FileResponse(
        path=percorso_zip,
        filename=f"apiLc_{file}.zip",
        media_type="application/zip"
    )

@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots():
    return "User-agent: *\nDisallow: /"
