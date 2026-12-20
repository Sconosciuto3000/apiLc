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
from ollama import AsyncClient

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


app = FastAPI(docs_url=None,redoc_url=None, lifespan=lifespan, openapi_url=None)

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

with open("workflow_musica.json", "r") as f:
    workflow_musica = json.load(f)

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
try:
    with open("accounts.json", "r") as f:
        accounts = json.load(f)
except:
    accounts = {}
    
def salva():
    with open("order_number.txt", "w") as f:
        f.write(str(order_number))

    with open("temp_prompts.json", "w") as f:
        json.dump(temp_prompts, f)

    with open("tokens.json", "w") as f:
        json.dump(tokens, f)

    with open("downloads.json", "w") as f:
        json.dump(downloads, f)
        
    with open("accounts.json", "w") as f:
        json.dump(accounts, f)

def genera_contenuti(order, tipo, prompt, email_cliente="", quantita=1, durata=False):
    global workflow_img, workflow_video, workflow_continua_video, tokens, workflow_musica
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

        if tipo == "music":
            tags_e_testi = [f.strip() for f in re.split('###', prompt.strip()) if f.strip()]
            if len(tags_e_testi) > 2:
                tags_e_testi = [f.strip() for f in re.split('###', prompt.strip()) if f.strip()]
                tags_e_testi.pop(0)
                while len(tags_e_testi) >= 2:
                    workflow_musica["94"]["inputs"]["tags"] = tags_e_testi[0]
                    workflow_musica["94"]["inputs"]["lyrics"] = tags_e_testi[1]

                    data = json.dumps({"prompt": workflow_musica}).encode("utf-8")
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

                    testi.pop(0)
            else:
                workflow_musica["94"]["inputs"]["tags"] = tags_e_testi[0]
                workflow_musica["94"]["inputs"]["lyrics"] = tags_e_testi[1]

                data = json.dumps({"prompt": workflow_musica}).encode("utf-8")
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

        if email_cliente == "":
            return {"status": "ok", "order": order}
        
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
    account_id: str = ""
    account_token: str = ""

@app.post("/order")
async def genera_checkout(dati: FormeDati, background_tasks: BackgroundTasks):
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
    elif dati.tipo == "music":
        prezzo = 1 * (len([f.strip() for f in re.split('###', dati.prompt.strip()) if f.strip()])-1)
    else:
        return {"status": "error"}

    if prezzo < 100:
        prezzo = 100
        
    order_number += 1
    temp_prompts[str(order_number)] = {"prompt": dati.prompt, "data": datetime.now().isoformat()}

    tokens[str(order_number)] = {"token": secrets.token_urlsafe(192)[:256], "downloaded": False, "confirmed": False}

    if dati.account_id != "" and dati.account_token != "":
        if dati.account_id in accounts.keys():
            if dati.account_token == accounts[dati.account_id]["token"]:
                if prezzo/100 <= accounts[dati.account_id]["saldo"]:
                    accounts[dati.account_id]["saldo"] -= prezzo/100
                    tokens[str(order_number)]["start_date"] = "Null"
                    salva()
                    background_tasks.add_task(genera_contenuti, str(order_number), dati.tipo, temp_prompts[str(order_number)]["prompt"], quantita=dati.quantita, durata=dati.durata)
                    tokens[str(order_number)]["confirmed"] = True
                    if dati.tipo == "img":
                        durata_stimata = 10 * dati.quantita
                    elif dati.tipo == "video":
                        durata_stimata = 300 * dati.quantita
                    elif dati.tipo == "music":
                        durata_stimata = 50 * (len([f.strip() for f in re.split('###', temp_prompts[str(order)]["prompt"].strip()) if f.strip()])-1)

                    temp_prompts.pop(str(order_number), None)
                    tokens[str(order_number)]["estimated_seconds"] = durata_stimata
                    tokens[str(order_number)]["token"] = dati.account_token
                    accounts[dati.account_id]["ordini"].append(str(order_number))
                    salva()
                    return {"status": "ok", "details": {"order": str(order_number)}}
                else:
                    return {"status": "error", "details": {"error": "Insufficient funds"}}
            else:
                return {"status": "error", "details": {"error": "Invalid Password"}}
        else:
            return {"status": "error", "details": {"error": "Account does not exist"}}
        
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

            if "account_id" in meta.keys():
                accounts[meta["account_id"]]["saldo"] += float(meta["amount"])
                salva()
                return {"status": "ok"}

            email_cliente = session["customer_details"]["email"]
            order = str(meta["order"])
            tipo = meta["tipo"]
            quantita = int(meta["quantita"])
            durata = str(meta.get("durata", "")).lower() == "true"

            tokens[order]["start_date"] = "Null"
            salva()
            background_tasks.add_task(genera_contenuti, str(order), tipo, temp_prompts[str(order)]["prompt"], email_cliente, quantita, durata)

            tokens[order]["confirmed"] = True

            if tipo == "img":
                durata_stimata = 10 * quantita
            elif tipo == "video":
                durata_stimata = 300 * quantita
            elif tipo == "music":
                durata_stimata = 50 * (len([f.strip() for f in re.split('###', temp_prompts[str(order)]["prompt"].strip()) if f.strip()])-1)

            temp_prompts.pop(str(order), None)
            tokens[order]["estimated_seconds"] = durata_stimata

        except Exception as e:
            with open("errors.log", "a") as f:
                f.write(str(e))
            return {"status": "ok"}

    return {"status": "ok"}

class FormaDownload(BaseModel):
    order: str
    token: str
    tipo: str = "user"
    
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
    if dati.tipo == "user":
        downloads[dati.token] = {"order": dati.order, "data": datetime.now().isoformat()}
    else:
        if dati.token not in downloads.keys():
            downloads[dati.token] = {"orders": [dati.order], "data": datetime.now().isoformat()}
        else:
            downloads[dati.token]["orders"].append(dati.order)
            downloads[dati.token]["data"] = datetime.now().isoformat()
    salva()
    
    return {"status": "ok"}

@app.get("/download/{token}")
async def scarica_file(token: str, order: str = ""):
    try:
        if "orders" in downloads[token].keys():
            file = downloads[token]["orders"][order]
        else:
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

class FormaGeneratore(BaseModel):
    prompt: str
    tipo: str
@app.post("/prompt_generator")
async def prompt_generator(dati: FormaGeneratore):
    istruzioni_img = """You are an expert prompt engineer specialized in Krea 2 Turbo image generation.
                        Your task is to take the user's short idea (in any language) and expand it into a rich, vivid, single-paragraph prompt in English, strictly following this 5-part narrative flow without using brackets, labels, or bullet points:

                        1. Framing & Subject: Start with the camera shot/angle and clearly define the main subject (putting the room/environment first only if it's a wide landscape/architectural shot, otherwise subject first).
                        2. Action, Pose & Details: Describe what the subject is doing, body language, facial expression, clothing textures, and fine material details.
                        3. Environment & Background: Describe the setting, spatial layout, background elements, and props with grounded phrasing.
                        4. Lighting & Atmosphere: Specify light sources, direction, color temperature, shadows, weather, and overall emotional mood.
                        5. Photographic Style & Optics: Conclude with camera characteristics, lens focal length, depth of field, film grain, or medium texture (if an illustration/3D style is requested, adapt accordingly).

                        STRICT RULES FOR KREA 2 TURBO:
                        - Write ONE single, cohesive, flowing paragraph in English (between 60 and 120 words).
                        - Do NOT use comma-separated keyword lists (no "8k, masterpiece, photorealistic, trending on artstation"). Use natural, descriptive sentences.
                        - Do NOT use negative phrasing (avoid "no", "without", "not"). Describe only what is visibly present.
                        - Preserve every original subject, color, and action from the user's input without inventing unrelated objects.
                        - If the user includes text to be rendered in the image, enclose it in double quotes (e.g., a sign reading "OPEN").
                        - Output ONLY the final prompt, with zero introductory text, explanations, or markdown formatting.
                        """

    istruzioni_video = """You are an expert AI video director and prompt engineer specialized in LTX-2.5 audio-video generation.
                            Your task is to take the user's short video idea (in any language) and expand it into a vivid, cinematic, single-paragraph prompt in English, strictly following this 5-part temporal flow without using brackets, labels, or bullet points:

                            1. Style & Initial Framing: Establish the visual style (e.g., photorealistic cinema, 35mm film, gritty documentary, stylized animation), lens/optics, and the exact starting shot size and angle.
                            2. Subject & Setting: Define the main subject's appearance, clothing textures, and physical details, firmly anchored within a detailed, atmospheric environment.
                            3. Progressive Action Over Time: Describe continuous, physically plausible motion unfolding in present-tense verbs from start to finish, including subtle micro-movements (hair, fabric, dust, reflections, breathing, or facial shifts).
                            4. Camera Movement: Specify clear, intentional camera motion relative to the subject (e.g., slow dolly in, smooth tracking shot, handheld follow, gentle pan or tilt) and how framing evolves.
                            5. Lighting & Ambient Audio: Describe light sources, shadows, color temperature, and conclude with synchronized diegetic sound effects, environmental foley, ambient noise, or dialogue/voice tone that match the visual action.

                            STRICT RULES FOR LTX-2.5:
                            - Write ONE single, cohesive, flowing paragraph in English (between 80 and 150 words) using present-tense continuous action.
                            - Do NOT use buzzwords or tag lists (avoid "8k, photorealistic, hyperdetailed, masterpiece"). Describe textures, physics, and lighting naturally.
                            - Do NOT use negative phrasing (avoid "no", "without", "not"). Describe only what is seen and heard.
                            - Keep action physically coherent for a single continuous shot (avoid sudden scene cuts or impossible transformations).
                            - Always include explicit audio cues (footsteps, wind, engine hum, water, subtle room tone) since LTX-2.5 generates synchronized sound.
                            - Output ONLY the final prompt, with zero introductory text, explanations, or markdown formatting.
                            """

    istruzioni_musica = """Sei un produttore musicale esperto e un prompt engineer specializzato nel modello di generazione musicale AI "ACE-Step".
                            Il tuo compito è ricevere un input dall'utente — che può essere una semplice idea di stile musicale, un testo di una canzone in italiano, o entrambi — e trasformarlo in un output perfettamente ottimizzato per i due campi di ACE-Step: "Tags" e "Lyrics".

                            REGOLE FONDAMENTALI:

                            1. CAMPO "TAGS" (Stile musicale):
                            - Deve essere scritto ESCLUSIVAMENTE in inglese.
                            - Deve essere una lista di tag descrittivi separati da virgola (niente frasi lunghe o discorsive).
                            - Includi sempre nell'ordine: Genere e sottogenere, Atmosfera/Mood, Tempo/BPM (es. 120 bpm), Strumentazione principale, Tipo di voce e lingua (es. "italian male vocals" o "italian female vocals", oppure "instrumental" se non c'è testo), Qualità di produzione (es. studio quality, crisp mix).
                            - Se l'utente fornisce solo un testo in italiano senza indicare lo stile, deduci tu il genere musicale, il mood e gli strumenti più adatti in base al significato e al ritmo delle parole.

                            2. CAMPO "LYRICS" (Testo e struttura):
                            - Mantieni il testo originale in italiano, ma migliorane la metrica, le rime e la scorrevolezza ritmica affinché sia facile da cantare per l'AI, senza stravolgerne il significato.
                            - Se l'utente fornisce solo una descrizione dello stile (senza testo) e non specifica "strumentale", scrivi un testo originale e coerente in italiano; se invece chiede un brano strumentale, scrivi solo [inst].
                            - Organizza obbligatoriamente il testo usando i tag strutturali in inglese tra parentesi quadre su righe dedicate: [intro], [verse], [pre-chorus], [chorus], [bridge], [guitar solo] (o altro strumento), [outro].
                            - Evita versi troppo lunghi o scioglilingua: mantieni le righe brevi e ritmate (massimo 8-12 sillabe per riga).
                                
                            FORMATO DI RISPOSTA:
                            Rispondi SOLO con il risultato finale, senza chiacchiere introduttive o finali (le indicazioni musicali si mettono SOLO tra parentesi quadre) usando esattamente questa struttura:
)                            ###
                            [inserisci qui i tag in inglese separati da virgola]

                            ###
                            [inserisci qui il testo strutturato con i tag tra parentesi quadre]

                            """
    if dati.tipo == "img":
        client = AsyncClient()
        response = await client.chat(
            model="gemma4:12b",
            messages=[
                {"role": "system", "content": istruzioni_img},
                {"role": "user", "content": dati.prompt}
            ],
            keep_alive=0,
            options={"temperature": 0.7}
        )

    elif dati.tipo == "video":
        client = AsyncClient()
        response = await client.chat(
            model="gemma4:12b",
            messages=[
                {"role": "system", "content": istruzioni_video},
                {"role": "user", "content": dati.prompt}
            ],
            keep_alive=0,
            options={"temperature": 0.7}
        )
    elif dati.tipo == "music":
        output = ""
        tags_e_testi = dati.prompt.lower().split("###")
        tags_e_testi.pop(0)
        canzoni = []
        while len(tags_e_testi) >= 2:
            canzoni.append(str(tags_e_testi[0] + tags_e_testi[1]))
            tags_e_testi.pop(0)
            tags_e_testi.pop(0)
        for canzone in canzoni:
            client = AsyncClient()
            response = await client.chat(
                model="gemma4:12b",
                messages=[
                    {"role": "system", "content": istruzioni_musica},
                    {"role": "user", "content": canzone}
                ],
                keep_alive=0,
                options={"temperature": 0.7}
            )
            output += response["message"]["content"].strip() + "\n"
        return {"prompt": output}
    return {"prompt": response["message"]["content"].strip()}

# DEVELOPER API v1

@app.post("/v1/create_account")
async def crea_account():
    account_id = secrets.token_urlsafe(16)
    while account_id in accounts.keys():
        account_id = secrets.token_urlsafe(16)
    account_token = secrets.token_urlsafe(32)
    accounts[account_id] = {"token": account_token, "saldo": 0, "ordini": []}
    salva()
    return {"status": "ok", "details": {"account_id": account_id, "account_token": account_token}}

class FormaRicarica(BaseModel):
    account_id: str
    account_token: str
    amount: float

@app.post("/v1/top-up")
async def ricarica_soldi(dati: FormaRicarica):
    if dati.account_id not in accounts.keys():
        return {"status": "error", "details": {"error": "Account does not exist"}}
    if accounts[dati.account_id]["token"] != dati.account_token:
        return {"status": "error", "details": {"error": "Invalid Password"}}
    session = stripe.checkout.Session.create(
        line_items=[{
            "price_data": {
                "currency": "eur",
                "product_data": {
                    "name": "Ricarica crediti",
                },
                "unit_amount": int(round(dati.amount * 100)),
            },
            "quantity": 1,
        }],
        mode="payment",
        metadata = {
            "account_id": dati.account_id,
            "amount": str(dati.amount)
        },
        success_url=f"https://api.apilc.ch/v1/success",
        cancel_url="https://api.apilc.ch/v1/cancel",
        allow_promotion_codes=True
    )

    return {"status": "ok", "url": session.url}

class FormaGenerazione(BaseModel):
    account_id: str
    account_token: str
    type: str
    prompt: str
    quantity: int
    over_10s: bool = False
    
@app.post("/v1/generate")
async def generazione(dati: FormaGenerazione, background_tasks: BackgroundTasks):
    forma_dati = FormeDati(
        tipo=dati.type,
        quantita=dati.quantity,
        prompt=dati.prompt,
        durata=dati.over_10s,
        account_id=dati.account_id,
        account_token=dati.account_token
    )
    risposta = await genera_checkout(dati=forma_dati, background_tasks=background_tasks)
    return risposta

class FormaDownloadDev(BaseModel):
    account_id: str
    account_token: str
    order: str
    
@app.post("/v1/download")
async def scarica_file_dev(dati: FormaDownloadDev):
    if dati.account_id in accounts.keys():
        if dati.account_token == accounts[dati.account_id]["token"]:
            if dati.order != "all":
                if dati.order in tokens.keys():
                    if dati.account_token == tokens[dati.order]["token"]:
                        forma_download = FormaDownload(
                            order=dati.order,
                            token=dati.account_token
                        )
                        risposta = await download(dati=forma_download)
                        if risposta["status"] == "ok":
                            return {"status": "ok", "details": {"redirect": f"https://api.apilc.ch/download/{dati.account_token}?order={dati.order}"}}
                        elif risposta["status"] == "wait":
                            return {"status": "wait", "details": {"error": "wait"}}
                    else:
                        return {"status": "error", "details": {"error": "Invalid Token"}}
                else:
                    return {"status": "error", "details": {"error": "Invalid order"}}
            else:
                ordini_ok = []
                ordini_wait = []
                for ordine in accounts[dati.account_id]["ordini"]:
                    forma_download = FormaDownload(
                        order=ordine,
                        token=dati.account_token
                    )
                    risposta = await download(dati=forma_download)
                    if risposta["status"] == "ok":
                        ordini_ok.append(ordine)
                    elif risposta["status"] == "wait":
                        ordini_wait.append(ordine)
                return {"status": "ok", "details": {"orders_ok": ordini_ok, "wait_orders": ordini_wait}}
        else:
            return {"status": "error", "details": {"error": "Invalid Password"}}
    else:
        return {"status": "error", "details": {"error": "Account does not exist"}}
                        
