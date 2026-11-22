import base64
import json
import urllib.request
import urllib.error

from pathlib import Path


# ======================================================
# CIVICTWIN AI - LOCAL VISION AI SERVICE
# ======================================================

OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL_NAME = "qwen2.5vl:3b"


# ======================================================
# ANALYSE INFRASTRUCTURE IMAGE
# ======================================================

def analyse_infrastructure_image(image_path):

    image_path = Path(image_path)

    if not image_path.exists():

        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )


    # --------------------------------------------------
    # READ AND ENCODE IMAGE
    # --------------------------------------------------

    with open(image_path, "rb") as file:

        image_data = base64.b64encode(
            file.read()
        ).decode("utf-8")


    # --------------------------------------------------
    # AI ANALYSIS PROMPT
    # --------------------------------------------------

    prompt = """
You are CivicTwin AI, an intelligent public infrastructure
inspection assistant.

Your task is to analyse the uploaded infrastructure photograph.

Carefully inspect the visible image.

Do not invent damage or assume something is damaged
without visible evidence.

Return your answer using EXACTLY the following headings:

Infrastructure Type:
Identify the infrastructure visible in the photograph.
Examples: Road, Bridge, Streetlight, Water Pipeline,
Footpath or Unknown.

Visible Damage:
Describe the damage that can actually be observed.
If no damage is visible, clearly state that.

Detailed Observations:
Explain the visible condition, location and approximate
extent of the damage where possible.
Do not invent measurements.

Severity: Low, Medium, High or Uncertain

Use these guidelines:

Low:
Minor visible damage that does not appear urgent.

Medium:
Noticeable damage that requires planned maintenance.

High:
Significant visible damage that requires prompt inspection
or repair.

Uncertain:
The photograph is unclear or insufficient to determine
the severity reliably.

Recommended Maintenance Action:
Suggest a practical maintenance action based only on
the visible evidence.

Important safety instructions:

1. Do not claim that an infrastructure asset is structurally safe.
2. Do not invent measurements, locations or hidden damage.
3. If the photograph is blurry, dark or unclear, say so.
4. Do not confuse shadows, patterns or reflections with damage.
5. Recommend professional inspection when the image alone
   cannot establish the actual condition.
6. Keep the report concise and professional.

Return all five sections, even if some findings are uncertain.
"""


    # --------------------------------------------------
    # OLLAMA REQUEST
    # --------------------------------------------------

    payload = {

        "model": MODEL_NAME,

        "prompt": prompt,

        "images": [
            image_data
        ],

        "stream": False,

        "options": {

            "temperature": 0.1

        }

    }


    request = urllib.request.Request(

        OLLAMA_URL,

        data=json.dumps(payload).encode("utf-8"),

        headers={
            "Content-Type": "application/json"
        },

        method="POST"

    )


    # --------------------------------------------------
    # SEND REQUEST TO LOCAL OLLAMA
    # --------------------------------------------------

    try:

        with urllib.request.urlopen(
            request,
            timeout=300
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )


            description = result.get(
                "response",
                ""
            ).strip()


            if not description:

                raise RuntimeError(
                    "AI returned an empty response."
                )


            return description


    # --------------------------------------------------
    # CONNECTION ERROR
    # --------------------------------------------------

    except urllib.error.URLError as error:

        raise RuntimeError(
            f"Cannot connect to Ollama: {error}"
        ) from error


    # --------------------------------------------------
    # OLLAMA SERVER ERROR
    # --------------------------------------------------

    except urllib.error.HTTPError as error:

        details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        raise RuntimeError(
            f"Ollama error {error.code}: {details}"
        ) from error


    # --------------------------------------------------
    # INVALID RESPONSE
    # --------------------------------------------------

    except json.JSONDecodeError as error:

        raise RuntimeError(
            "Ollama returned an invalid response."
        ) from error