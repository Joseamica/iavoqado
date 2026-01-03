import { S3Client, PutObjectCommand, GetObjectCommand } from "@aws-sdk/client-s3";

let s3Client: S3Client | null = null;

function getS3Client(): S3Client {
  if (!s3Client) {
    const accountId = process.env.R2_ACCOUNT_ID;
    const accessKeyId = process.env.R2_ACCESS_KEY_ID;
    const secretAccessKey = process.env.R2_SECRET_ACCESS_KEY;

    if (!accountId || !accessKeyId || !secretAccessKey) {
      throw new Error("R2 credentials not configured");
    }

    s3Client = new S3Client({
      region: "auto",
      endpoint: `https://${accountId}.r2.cloudflarestorage.com`,
      credentials: {
        accessKeyId,
        secretAccessKey,
      },
    });
  }

  return s3Client;
}

export async function uploadToR2(path: string, file: File): Promise<string> {
  const client = getS3Client();
  const bucket = process.env.R2_BUCKET_NAME || "iavoqado-files";

  const arrayBuffer = await file.arrayBuffer();
  const buffer = Buffer.from(arrayBuffer);

  await client.send(
    new PutObjectCommand({
      Bucket: bucket,
      Key: path,
      Body: buffer,
      ContentType: file.type || "application/octet-stream",
    })
  );

  return path;
}

export async function getFromR2(path: string): Promise<Buffer> {
  const client = getS3Client();
  const bucket = process.env.R2_BUCKET_NAME || "iavoqado-files";

  const response = await client.send(
    new GetObjectCommand({
      Bucket: bucket,
      Key: path,
    })
  );

  const stream = response.Body as ReadableStream;
  const chunks: Uint8Array[] = [];
  const reader = stream.getReader();

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value);
  }

  return Buffer.concat(chunks);
}

export function getPublicUrl(path: string): string {
  const accountId = process.env.R2_ACCOUNT_ID;
  const bucket = process.env.R2_BUCKET_NAME || "iavoqado-files";
  // R2 public URL format (requires public bucket or custom domain)
  return `https://${bucket}.${accountId}.r2.cloudflarestorage.com/${path}`;
}
