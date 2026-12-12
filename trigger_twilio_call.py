import argparse
import os
import sys

from twilio.base.exceptions import TwilioRestException
from twilio.rest import Client

try:  # load TWILIO_* settings from .env (kept out of git)
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Trigger an outbound Twilio call")
    parser.add_argument("--to", default=os.getenv("TWILIO_TO_NUMBER"), help="Destination phone number")
    parser.add_argument("--from-number", default=os.getenv("TWILIO_FROM_NUMBER"), help="Twilio phone number")
    parser.add_argument(
        "--url",
        default="https://api.lyzr.ai/v1/telephony/webhook/69bd8180acdaaa90b7005719",
        help="Webhook URL for TwiML/call instructions",
    )
    return parser.parse_args()


def get_client() -> Client:
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")

    if not account_sid or not auth_token:
        raise ValueError("TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN are required")

    return Client(account_sid, auth_token)


def main() -> int:
    args = parse_args()

    try:
        client = get_client()
        call = client.calls.create(
            to=args.to,
            from_=args.from_number,
            url=args.url,
        )
        print(f"Call SID: {call.sid}")
        return 0
    except TwilioRestException as exc:
        print(f"Twilio error {exc.code}: {exc.msg}")
        return 1
    except Exception as exc:  # pragma: no cover
        print(f"Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
