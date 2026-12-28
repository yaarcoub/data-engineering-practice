import boto3
import gzip
import io


def main():
    s3 = boto3.client('s3')
    bucket_name = 'commoncrawl'
    s3_key = 'crawl-data/CC-MAIN-2022-05/wet.paths.gz'
    response = s3.get_object(
        Bucket=bucket_name,
        Key=s3_key
    )
    content = response['Body'].read()
    with gzip.open(io.BytesIO(content), 'rt', encoding='utf-8') as file:
        first_line = next(file)
        
        response = s3.get_object(
            Bucket=bucket_name,
            Key=first_line.strip()
        )
        content = response['Body'].read()
        with gzip.open(io.BytesIO(content), 'rt', encoding='utf-8') as file2:
            for line in file2:
                print(line.strip())





if __name__ == "__main__":
    main()
