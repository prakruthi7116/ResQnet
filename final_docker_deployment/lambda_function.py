import json
import boto3
from boto3.dynamodb.conditions import Key
import decimal
import numpy as np

class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, decimal.Decimal):
            return float(o)
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.floating):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return super(DecimalEncoder, self).default(o)

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('sensor_logs')

def get_latest_item_for_sensor(sensor_id):
    response = table.query(
        KeyConditionExpression=Key('sensorId').eq(sensor_id),
        ScanIndexForward=False,
        Limit=1
    )
    return response['Items'][0] if response.get('Items') else None

def rule_based_prediction(sensor_id, data):
    print('RULE-BASED called with sensor:', sensor_id)
    if 'wildfire' in sensor_id.lower():
        temp = float(data.get('temperature', 0))
        wind = float(data.get('wind_speed', 0))
        if temp > 40 or wind > 25:
            return "HIGH IMPACT"
        elif temp > 30:
            return "WARNING"
        else:
            return "NORMAL"
    elif 'flood' in sensor_id.lower():
        rainfall = float(data.get('rainfall_mm', 0))
        river_level = float(data.get('river_level_m', 0))
        if rainfall > 50 or river_level > 5:
            return "SEVERE"
        elif rainfall > 20 or river_level > 2:
            return "WARNING"
        else:
            return "NORMAL"
    elif 'earthquake' in sensor_id.lower():
        magnitude = float(data.get('seismic_intensity_mmf', 0))
        if magnitude > 6:
            return "SEVERE"
        elif magnitude > 3:
            return "WARNING"
        else:
            return "NORMAL"
    else:
        return "NORMAL"

def lambda_handler(event, context):
    sensor_id = event.get('queryStringParameters', {}).get('sensorId')
    cors_headers = {
        'Access-Control-Allow-Origin': 'http://localhost:8000',
        'Access-Control-Allow-Headers': 'content-type,authorization',
        'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
    }

    if not sensor_id:
        print("No sensorId provided")
        return {
            'statusCode': 400,
            'headers': cors_headers,
            'body': json.dumps({'error': 'sensorId query parameter is required.'})
        }

    print(f"Received request for sensor ID: {sensor_id}")
    latest_item = get_latest_item_for_sensor(sensor_id)
    print(f"Latest item: {latest_item}")

    if not latest_item:
        print(f"No data found for sensorId: {sensor_id}")
        return {
            'statusCode': 404,
            'headers': cors_headers,
            'body': json.dumps({'error': f'No data found for sensorId: {sensor_id}.'})
        }

    prediction = rule_based_prediction(sensor_id, latest_item)
    print(f"Prediction for sensorId {sensor_id}: {prediction}")

    response_body = {
        'data': latest_item,
        'prediction': prediction
    }

    return {
        'statusCode': 200,
        'headers': cors_headers,
        'body': json.dumps(response_body, cls=DecimalEncoder)
    }
