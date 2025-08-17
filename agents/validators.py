# Define required fields for each module
EC2_REQUIRED = [
    "ami_id",
    "instance_type",
    "subnet_id",
    "security_group_ids",
    "key_name",
    "instance_name",
    "tags",
    "region"
]
S3_REQUIRED = [
    "bucket_name",
    "versioning",
    "force_destroy",
    "block_public_access",
    "tags",
    "region"
]

def validate(module: str, vars: dict):
    if module == "ec2":
        missing = [k for k in EC2_REQUIRED if k not in vars]
    elif module == "s3":
        missing = [k for k in S3_REQUIRED if k not in vars]
    else:
        raise ValueError(f"Unknown module: {module}")
    return missing
