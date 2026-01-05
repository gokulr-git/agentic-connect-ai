import json
import boto3
import datetime

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = "agentic-conversations"

def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))

        channel = body.get("channel", "unknown")
        user_id = body.get("user_id", "anonymous")
        message = body.get("message", "")

        if not message:
            return respond(400, {"error": "message required"})

        intent = detect_intent(message)
        agent = route_agent(intent)

        response_text = f"[{agent}] processing message"

        store_memory(user_id, channel, message, intent, agent)

        return respond(200, {
            "channel": channel,
            "user_id": user_id,
            "intent": intent,
            "agent": agent,
            "response": response_text
        })

    except Exception as e:
        print("ERROR:", e)
        return respond(500, {"error": "internal server error"})


def detect_intent(message):
    m = message.lower()
    if "order" in m:
        return "OrderStatus"
    if "refund" in m:
        return "Refund"
    return "General"


def route_agent(intent):
    if intent == "OrderStatus":
        return "OrderAgent"
    if intent == "Refund":
        return "PolicyAgent"
    return "SupportAgent"


def store_memory(user_id, channel, message, intent, agent):
    table = dynamodb.Table(TABLE_NAME)
    table.put_item(
        Item={
            "user_id": user_id,
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "channel": channel,
            "message": message,
            "intent": intent,
            "agent": agent
        }
    )


def respond(code, body):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }