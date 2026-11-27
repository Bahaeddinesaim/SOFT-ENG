"""S3 simulé : aucun compte AWS, aucun appel au cloud réel."""

import boto3
import pandas as pd
import pytest
from botocore.exceptions import ClientError
from moto import mock_aws

from src.sales_processing import calculate_order_revenue, summarize_revenue_by_category
from src.storage import export_to_s3, read_from_s3


@mock_aws
def test_s3_roundtrip(sales_data: pd.DataFrame) -> None:
    """Vérifier test s3 roundtrip."""
    client = boto3.client(
        "s3",
        region_name="us-east-1",
        aws_access_key_id="testing",
        aws_secret_access_key="testing",
    )
    client.create_bucket(Bucket="sales-test-bucket")
    summary = summarize_revenue_by_category(calculate_order_revenue(sales_data))
    export_to_s3(summary, client, "sales-test-bucket", "exports/summary.csv")
    result = read_from_s3(client, "sales-test-bucket", "exports/summary.csv")
    pd.testing.assert_frame_equal(result, summary)
    assert result.loc[0, "total_revenue"] == 25.0
    keys = client.list_objects_v2(Bucket="sales-test-bucket")["Contents"]
    assert [item["Key"] for item in keys] == ["exports/summary.csv"]


@mock_aws
def test_s3_missing_object() -> None:
    """Vérifier test s3 missing object."""
    client = boto3.client(
        "s3",
        region_name="us-east-1",
        aws_access_key_id="testing",
        aws_secret_access_key="testing",
    )
    client.create_bucket(Bucket="sales-test-bucket")
    with pytest.raises(ClientError) as error:
        read_from_s3(client, "sales-test-bucket", "missing.csv")
    assert error.value.response["Error"]["Code"] == "NoSuchKey"
