# 📸 Serverless Photo Upload App (AWS Lambda + S3 + API Gateway)

This repository contains a complete, beginner-friendly, step-by-step project to build a serverless photo upload app using AWS.

**What's included**
- `handler.py` — Lambda code (Python 3.12)
- `serverless.yml` — Serverless Framework config
- `requirements.txt` — Python dependencies
- `.gitignore`
- This README with detailed instructions and explanations

---

## 🔎 Project Overview (explained)
The system allows users to upload images through an HTTP endpoint. The flow:

1. User (web client or Postman) sends an HTTP POST to API Gateway with image bytes (base64-encoded).
2. API Gateway forwards the request to AWS Lambda.
3. Lambda decodes the image and uploads it to an S3 bucket inside an `uploads/` prefix.
4. Lambda returns a JSON response including a presigned URL to download the image.

**Why these services?**
- **S3**: durable, scalable object storage for images.
- **Lambda**: serverless compute — no servers to manage.
- **API Gateway**: public HTTP endpoint that triggers Lambda.
- **Serverless Framework** (optional but recommended): simplifies deployment and configuration.

---

## ✅ Before you start (prerequisites)
- An AWS account with permission to create IAM roles, Lambda, API Gateway, and S3.
- AWS CLI installed and configured (`aws configure`).
- Node.js + npm (if using Serverless Framework).
- Serverless Framework installed: `npm install -g serverless`
- Python 3.12 environment (for local tests)

---

## 🛠️ Step-by-step (commands + explanations)

### 1) Create the S3 bucket (AWS Console or CLI)
**Console**
- Go to S3 → Create bucket
- Name: `serverless-photo-upload-vaishnavi` (choose unique name)
- Region: `ap-south-1` (Mumbai) or your preferred region
- Keep *Block public access* ON (recommended)
- Create

**AWS CLI**
```bash
aws s3api create-bucket --bucket serverless-photo-upload-vaishnavi --region ap-south-1 --create-bucket-configuration LocationConstraint=ap-south-1
```

> **Explanation:** Bucket is where images are stored. We keep public access blocked; Lambda will upload objects and we return a presigned URL for temporary access.

---

### 2) Create IAM Role / Policy (for Lambda)
If you use Serverless Framework, it will attach the permissions declared in `serverless.yml`. If you prefer manual, create a role with this policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::serverless-photo-upload-vaishnavi",
        "arn:aws:s3:::serverless-photo-upload-vaishnavi/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    }
  ]
}
```

> **Explanation:** Lambda needs permission to write to the bucket and to write logs to CloudWatch.

---

### 3) Deploy with Serverless Framework (recommended)
1. Install Serverless: `npm install -g serverless`
2. Set environment variable (so `serverless.yml` picks it):
```bash
export BUCKET_NAME=serverless-photo-upload-vaishnavi
```
(On Windows PowerShell: `$env:BUCKET_NAME="serverless-photo-upload-vaishnavi"`)

3. From project root:
```bash
serverless deploy
```

Serverless will package, create IAM role, Lambda, API Gateway and configure permissions based on `serverless.yml`.

> **Explanation:** Serverless automates creating all required resources. If you prefer manual setup, skip this and create API Gateway + Lambda via console.

---

### 4) How the Lambda works (handler.py explained)
- Reads `BUCKET_NAME` from environment variable.
- Expects the HTTP request body to contain base64-encoded image bytes.
- Decodes base64 into raw bytes.
- Generates a UUID filename and uploads to `uploads/<uuid>.jpg`.
- Generates a presigned URL valid for 1 hour and returns it in response.

> **Why base64?** API Gateway often sends binary payloads base64-encoded. This handler is compatible with that pattern.

---

### 5) Test the API (Postman)
**Option A — If API Gateway requires raw binary:**
- Set POST to the API endpoint (from serverless deploy outputs)
- In Body -> raw -> Select "Text" and paste the base64 string of the image
- Add header: `Content-Type: application/octet-stream`
- Send

**Option B — Using binary file upload (Postman 'binary' body)**
- In Postman body tab choose "binary" and select the image file
- Add header: `Content-Type: image/jpeg`
- If API Gateway is configured for binary, it will forward binary data as base64 to Lambda.

---

### 6) View uploaded image
- Open S3 console, go to `serverless-photo-upload-vaishnavi`, then `uploads/` prefix to see objects.
- Use the presigned URL returned by Lambda to view/download.

---

## 🔐 Security notes
- Keep S3 bucket private.
- Use presigned URLs or authenticated APIs rather than making S3 public.
- Limit IAM permissions to only required actions (least privilege).
- If exposing to the public, consider authentication (Cognito, API keys, or JWT).

---

## 📁 GitHub / Local setup (how to push)
```bash
git init
git add .
git commit -m "Initial commit - Serverless Photo Upload App"
# Create repo on GitHub (via website), then:
git remote add origin https://github.com/<your-username>/Serverless-Photo-Upload-App.git
git branch -M main
git push -u origin main
```

---

## 🚀 Extra: Minimal frontend example (HTML + JavaScript)
Use this to upload directly from browser (encodes to base64 and calls API):

```html
<!doctype html>
<html>
<body>
  <h3>Upload image</h3>
  <input id="fileInput" type="file" accept="image/*" />
  <button onclick="upload()">Upload</button>
  <pre id="out"></pre>

  <script>
  async function upload(){
    const file = document.getElementById('fileInput').files[0];
    if(!file) return alert('Choose file');

    const reader = new FileReader();
    reader.onload = async () => {
      const base64 = reader.result.split(',')[1]; // strip data:mime...
      const res = await fetch('<REPLACE_WITH_API_URL>', {
        method: 'POST',
        headers: { 'Content-Type': 'application/octet-stream' },
        body: base64 // send base64 string
      });
      const text = await res.text();
      document.getElementById('out').innerText = text;
    };
    reader.readAsDataURL(file);
  }
  </script>
</body>
</html>
```

Replace `<REPLACE_WITH_API_URL>` with your API endpoint.

---

## 📦 Download (project zip)
The repository files are included in this package. If you cloned or downloaded this repo, you can run the `serverless deploy` steps above.

---

## 🆘 Need help?
I can:
- Create a GitHub-ready ZIP (included here)
- Generate screenshots and a diagram (I can make an SVG architecture diagram)
- Customize IAM policy, CORS, or add DynamoDB logging

