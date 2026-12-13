# SnapTube API

`snaptube-premium` অ্যাপের extraction যুক্তি (NewPipeExtractor + HTML scraping) এখানে একটি HTTP API হিসেবে করা হয়েছে, **yt-dlp** দিয়ে (YouTube, TikTok, Instagram, Facebook, SoundCloud, Vimeo, Twitter/X ইত্যাদি)।

## Endpoints
| Method | Path | কাজ |
|---|---|---|
| GET | `/api/extract?url=` | ভিডিও তথ্য + `muxed` / `video_only` / `audio` ফরম্যাট ও সরাসরি লিংক |
| GET | `/api/search?q=&limit=` | YouTube সার্চ |
| GET | `/api/playlist?url=&limit=` | প্লেলিস্ট |
| GET | `/api/download?url=&filename=` | লিংক সার্ভারের মাধ্যমে stream (Range সাপোর্ট) |
| GET | `/health` | স্বাস্থ্য পরীক্ষা |

`API_KEY` env সেট থাকলে `X-API-Key` হেডার (বা `?key=`) লাগবে।

## GitHub থেকে ডেপ্লয়
> GitHub Pages শুধু static ফাইল চালায়, Python চালাতে পারে না। তাই কোড GitHub-এ রাখুন, চালান Render/Railway/Fly-এ।

1. নতুন repo বানিয়ে এই ফোল্ডারের সব ফাইল push করুন।
2. [render.com](https://render.com) → New → **Blueprint** → repo বেছে নিন (`render.yaml` নিজেই কনফিগ করবে)।
3. ডেপ্লয় শেষে `https://<name>.onrender.com/` এ ওয়েবসাইট ও `/docs` এ Swagger পাবেন।

লোকালি: `pip install -r requirements.txt && uvicorn app.main:app --reload`

## জানা সীমাবদ্ধতা
- YouTube প্রায়ই ক্লাউড/ডেটাসেন্টার IP ব্লক করে ("Sign in to confirm you're not a bot")। এর সমাধান হিসেবে residential proxy বা cookies লাগতে পারে।
- Free হোস্টিং-এ বড় ভিডিও stream করলে bandwidth/সময়ের সীমা আছে; সম্ভব হলে `/api/extract` এর সরাসরি লিংক ক্লায়েন্টকে দিয়ে সেখান থেকে নামান।
- সাইটের শর্ত ও কপিরাইট আইন মেনে ব্যবহার করুন; শুধু নিজের বা অনুমতিপ্রাপ্ত কন্টেন্টের জন্য।
- `API_KEY` সেট না করলে যে কেউ আপনার সার্ভার ব্যবহার করতে পারবে।

## GitHub Codespaces-এ চালানো (সরাসরি GitHub সার্ভারে)
1. repo পেজে **Code → Codespaces → Create codespace on main**।
2. কিছুক্ষণ পর সার্ভার নিজেই চালু হবে (`.devcontainer` দেখুন)।
3. নিচের **Ports** ট্যাবে 8000 পোর্টের পাশে ভিজিবিলিটি **Public** করলে অন্য ডিভাইস থেকে লিংকটা খোলা যাবে।
- ফ্রি অ্যাকাউন্টে মাসে সীমিত ঘণ্টা মেলে, আর নিষ্ক্রিয় থাকলে Codespace নিজে থেমে যায়। স্থায়ী সার্ভারের জন্য Render ব্যবহার করুন।
