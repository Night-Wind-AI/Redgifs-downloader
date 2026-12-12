import os
import time
import requests

USERNAME = os.getenv("REDGIFS_USERNAME") or "apple"
BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def get_auth_token():
    r = requests.get(
        "https://api.redgifs.com/v2/auth/temporary",
        headers=REQUEST_HEADERS,
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["token"]


def get_profile_videos(username, token, count=30, page=1):
    headers = {
        **REQUEST_HEADERS,
        "Authorization": f"Bearer {token}",
    }

    params = {
        "count": count,
        "page": page,
        "order": "latest",
    }

    for endpoint in [
        f"https://api.redgifs.com/v2/users/{username}/search",
        f"https://api.redgifs.com/v2/users/{username}/gifs",
    ]:
        r = requests.get(endpoint, headers=headers, params=params, timeout=30)
        if r.status_code == 200:
            return r.json()

    return {}


def build_telegram_payload(chat_id, caption, width=None, height=None, duration=None):
    payload = {
        "chat_id": chat_id,
        "caption": str(caption),
        "supports_streaming": "true",
    }

    if width and height:
        payload["width"] = int(width)
        payload["height"] = int(height)

    if duration:
        payload["duration"] = int(float(duration))

    return payload


def download_video_bytes(video_url, token=None):
    headers = dict(REQUEST_HEADERS)
    if token:
        headers["Authorization"] = f"Bearer {token}"

    r = requests.get(video_url, headers=headers, timeout=60)
    r.raise_for_status()
    return r.content


def send_to_telegram(
    video_url,
    gif_id,
    width=None,
    height=None,
    duration=None,
    token=None,
    force_file_upload=True,
):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
    base_data = build_telegram_payload(
        CHAT_ID,
        caption=gif_id,
        width=width,
        height=height,
        duration=duration,
    )

    if not force_file_upload:
        data = {**base_data, "video": video_url}
        r = requests.post(url, data=data, timeout=60)
        if r.status_code == 200:
            print(f"Sent (by URL): {gif_id}")
            return True
        print(f"URL send failed for {gif_id}, retrying as file upload: {r.text}")

    try:
        video_bytes = download_video_bytes(video_url, token=token)
        files = {
            "video": (f"{gif_id or 'video'}.mp4", video_bytes, "video/mp4")
        }
        r = requests.post(url, data=base_data, files=files, timeout=120)
        if r.status_code == 200:
            print(f"Sent (as file): {gif_id}")
            return True

        print(f"Telegram Error: {r.text}")
        return False
    except Exception as exc:
        print(f"Upload failed for {gif_id}: {exc}")
        return False


def main():
    print(f"Fetching videos for user: {USERNAME}")
    token = get_auth_token()
    page = 1

    while True:
        data = get_profile_videos(
            USERNAME,
            token,
            count=30,
            page=page,
        )

        gifs = data.get("gifs", [])
        if not gifs:
            break

        for gif in gifs:
            gif_id = gif.get("id")
            urls = gif.get("urls", {})

            video_url = urls.get("hd") or urls.get("sd")
            if not video_url:
                continue

            width = gif.get("width")
            height = gif.get("height")
            duration = gif.get("duration")

            send_to_telegram(
                video_url=video_url,
                gif_id=gif_id,
                width=width,
                height=height,
                duration=duration,
                token=token,
                force_file_upload=True,
            )

            time.sleep(1)

        if len(gifs) < 30:
            break

        page += 1


if __name__ == "__main__":
    main()
