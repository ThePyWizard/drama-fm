"""python main.py: makes one 5-second test video with the Higgsfield API.

Every run is a billable request. HF_KEY is read from the environment, or from
.env.local next to this file, and is never printed.
"""
import sys
from pathlib import Path

import higgsfield_client
import httpx
from dotenv import load_dotenv

MODEL = "bytedance/seedance-2.5/text-to-video"
ARGUMENTS = {
    "prompt": "A cinematic scene at sunset",
    "duration": 5,
    "resolution": "720p",
    "aspect_ratio": "16:9",
}
PROBLEMS = {
    "failed": "The generation failed.",
    "canceled": "The request was canceled.",
    "nsfw": "The request was blocked by content moderation.",
}


def video_url(result):
    """Returns the video URL, or raises RuntimeError unless the request completed with one."""
    status = result.get("status")
    if status != "completed":
        reason = PROBLEMS.get(status, f"Unexpected final status: {status!r}.")
        detail = result.get("error") or result.get("detail")
        raise RuntimeError(f"{reason} {detail}" if detail else reason)
    video = result.get("video")
    url = video.get("url") if isinstance(video, dict) else None
    if not url:
        raise RuntimeError("The request completed but returned no video URL.")
    return url


def main():
    load_dotenv(Path(__file__).with_name(".env.local"))
    try:
        result = higgsfield_client.subscribe(
            MODEL,
            arguments=ARGUMENTS,
            # The id lets you look a request up later without paying for a new one.
            on_enqueue=lambda request_id: print(f"Request {request_id} queued", file=sys.stderr),
        )
        print(video_url(result))
    except higgsfield_client.CredentialsMissedError:
        print("HF_KEY is missing. Add it to .env.local as key-id:key-secret.", file=sys.stderr)
        return 1
    except (higgsfield_client.HiggsfieldClientError, httpx.HTTPError, RuntimeError, ValueError) as error:
        print(f"No video: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
