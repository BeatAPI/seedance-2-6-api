# beatapi-seedance-2-6

Python client for the [Seedance 2.6 API](https://beatapi.io/seedance-2.6-api) on BeatAPI. Generate videos programmatically through a clean wrapper powered by your `BEATAPI_API_KEY`.

See current request parameters in the [Seedance 2.6 API Documentation](https://beatapi.io/docs/api-reference/video-api/seedance-2-6), explore working prompts in the [Seedance 2.6 Prompt Gallery](https://beatapi.io/seedance-2-6-prompts), and check pay-as-you-go rates on [BeatAPI Pricing](https://beatapi.io/pricing).

## Installation

```bash
python -m pip install beatapi-seedance-2-6
export BEATAPI_API_KEY="your-api-key"
```

## Python

```python
from beatapi_seedance_2_6 import build_video_payload, create_task, wait_for_task

payload = build_video_payload(
    prompt="Golden-hour tracking shot across coastal cliffs with natural surf audio.",
    model="seedance-2.6",           # or "seedance-2.6-flash"
    duration=8,                     # 4-30s (omit when task_type="edit")
    resolution="1080p",             # 720p / 1080p / 4K for 2.6; 720p / 1080p for 2.6-flash
    aspect_ratio="16:9",            # adaptive, 21:9, 16:9, 4:3, 1:1, 3:4, 9:16
    generate_audio=True,
    task_type="auto",               # auto | reference | edit | extend
)
task = create_task(payload)
result = wait_for_task(task["id"])
print(result)
```

## Pricing snapshot

An 8-second 720p clip without reference video costs $1.570248 on Seedance 2.6 or $0.653112 on Flash.

## Resources

- **Model Page**: [Seedance 2.6 API](https://beatapi.io/seedance-2.6-api)
- **Pricing**: [BeatAPI Pricing](https://beatapi.io/pricing)
- **API Reference**: [Seedance 2.6 API Documentation](https://beatapi.io/docs/api-reference/video-api/seedance-2-6)
- **Prompt Examples**: [Seedance 2.6 Prompt Gallery](https://beatapi.io/seedance-2-6-prompts)
- **Repository**: [BeatAPI/seedance-2-6-api on GitHub](https://github.com/BeatAPI/seedance-2-6-api)
- **Issues**: [BeatAPI/seedance-2-6-api issues](https://github.com/BeatAPI/seedance-2-6-api/issues)
