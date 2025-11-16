import os
import boto3
import base64
import uuid
import logging

s3 = boto3.client('s3')
logger = logging.getLogger()
logger.setLevel(logging.INFO)

BUCKET = os.environ.get('BUCKET_NAME', 'serverless-photo-upload-vaishnavi')

def lambda_handler(event, context):
    '''
    Expects event["body"] to be base64-encoded image bytes (as API Gateway with binary support sends).
    Or if using direct Lambda test, body can be plain base64 string.
    Returns JSON with the S3 object key and URL (if bucket public or presigned URL used).
    '''
    try:
        # If request via API Gateway with isBase64Encoded flag, use it; otherwise assume body is raw base64
        body = event.get('body', '')
        is_base64 = event.get('isBase64Encoded', True)

        if not body:
            return {
                "statusCode": 400,
                "body": "No body found. Please send a base64-encoded image in the request body."
            }

        image_bytes = base64.b64decode(body) if is_base64 else body.encode('utf-8')

        # Generate unique filename
        file_ext = 'jpg'
        filename = f"{uuid.uuid4()}.{file_ext}"
        key = f"uploads/{filename}"

        # Upload to S3
        s3.put_object(
            Bucket=BUCKET,
            Key=key,
            Body=image_bytes,
            ContentType='image/jpeg'
        )

        # Optionally create a presigned URL (valid for 1 hour)
        presigned = s3.generate_presigned_url(
            ClientMethod='get_object',
            Params={'Bucket': BUCKET, 'Key': key},
            ExpiresIn=3600
        )

        return {
            "statusCode": 200,
            "body": f"{{\"message\": \"Upload successful\", \"key\": \"{key}\", \"url\": \"{presigned}\"}}"
        }

    except Exception as e:
        logger.exception('Upload error')
        return {
            "statusCode": 500,
            "body": f"Error: {str(e)}"
        }
