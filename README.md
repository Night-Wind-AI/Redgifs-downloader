# Telegram Video Sender (GitHub Actions)

Fetches videos for a specified RedGIFs user and sends them to a Telegram chat with explicit video dimensions (`width`, `height`, `duration`, `supports_streaming`) and direct MP4 upload support.

## Setup

1. Upload all files in this folder to your GitHub repository (make sure the `.github/workflows/send_videos.yml` path is preserved).
2. In your repository, go to **Settings** -> **Secrets and variables** -> **Actions** and add:
   - `BOT_TOKEN`: Your Telegram bot token
   - `CHAT_ID`: Your target Telegram group or chat ID
   - `REDGIFS_USERNAME` *(optional)*: Default username for scheduled runs
3. Go to **Actions** -> **Send Videos to Telegram** -> **Run workflow**, enter the target `username`, and click **Run workflow**.
