# Bot de WhatsApp para inmobiliarias (demo)

FastAPI + Twilio + Groq (tool-calling) + SQLAlchemy.

## Arranque
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # rellena GROQ_API_KEY y credenciales de Twilio
python -m scripts.seed_properties
uvicorn app.main:app --reload
```

## Probar sin WhatsApp
Abre http://localhost:8000/docs y usa `POST /debug/chat`
(repite con el mismo `phone_number` para comprobar la memoria).

## Conectar con WhatsApp (sandbox de Twilio)
1. `ngrok http 8000`
2. En Twilio > WhatsApp Sandbox: *When a message comes in* = `https://TU-URL/webhook/whatsapp`
   y *Status callback* = `https://TU-URL/webhook/whatsapp/status`
3. Cuando todo funcione: `PUBLIC_BASE_URL=https://TU-URL` y `VALIDATE_TWILIO_SIGNATURE=true`.

## Estructura
- `api/` rutas HTTP · `services/` lógica de negocio · `core/` LLM, Twilio, prompts y tools
- `models/` tablas · `schemas/` datos de entrada · `scripts/` utilidades

## Guion de demo
1. "Hola, busco piso en alquiler en Teatinos"
2. "Hasta 1000 euros"
3. "¿Y algo con 3 habitaciones?"  (usa la memoria)
4. "Quiero visitar el primero"
