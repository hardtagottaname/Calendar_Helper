# uvicorn main:app --reload --host 0.0.0.0 --port 8000
# ngrok http 8000
# https://api.telegram.org/bot8577557700:AAH--uZ0Bp0YFtMK6zuoa79NqL-lTHI-IsI/setWebhook?url=xxxxxx/webhook/text
# ngrok_token = "35xcLotyafct7kycgepBUsW2R6D_7QQ55Gpdo1LREfWFsCWLV"

from fastapi import FastAPI, Request
from pydantic import BaseModel
import requests

app = FastAPI()

BOT_TOKEN = "8577557700:AAH--uZ0Bp0YFtMK6zuoa79NqL-lTHI-IsI"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"
FILE_API_URL = f"https://api.telegram.org/file/bot{BOT_TOKEN}"
CHAT_ID = 8147554031

# -------------------------receive text webhook -------------------------
@app.post("/webhook/text")
async def receive_text(request: Request):
    update = await request.json()
    message = update.get("message")
    if not message or "text" not in message:
        return {"ok": True, "msg": "No text"}

    chat_id = message["from"]["id"]
    text = message["text"]

    print(f"收到文字：{text}")
    return {"ok": True, "text": text, "chat_id": chat_id}


# -------------------------receive PDF webhook -------------------------
@app.post("/webhook/pdf")
async def receive_pdf(request: Request):
    update = await request.json()
    message = update.get("message")
    if not message or "document" not in message:
        return {"ok": True, "msg": "No document"}

    document = message["document"]
    file_id = document["file_id"]
    file_name = document.get("file_name", "unknown.pdf")

    print(f"收到 PDF：{file_name}, file_id={file_id}")

    # 取得 file_path
    file_info = requests.get(f"{API_URL}/getFile?file_id={file_id}").json()
    file_path = file_info["result"]["file_path"]
    download_url = f"{FILE_API_URL}/{file_path}"

    print("下載連結：", download_url)

    # 下載 PDF
    pdf_bytes = requests.get(download_url).content
    with open(file_name, "wb") as f:
        f.write(pdf_bytes)

    return {"ok": True, "file_name": file_name, "download_url": download_url}

# -------------------------send message API -------------------------
class SendMessageRequest(BaseModel):
    chat_id: int
    text: str

@app.post("/send_message")
def send_message_api(msg: SendMessageRequest):
    response = requests.post(
        f"{API_URL}/sendMessage",
        data={"chat_id": msg.chat_id, "text": msg.text}
    )
    return response.json()


# requests.post("http://localhost:8000/send_message", data={
#     "chat_id": CHAT_ID,
#     "text": "HIHIHIHI"
# })


# send ok
# curl -X POST "http://localhost:8000/send_message" \
# -H "Content-Type: application/json" \
# -d '{"chat_id":8147554031,"text":"你好，我是 bot"}'
