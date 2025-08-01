import boto3
from moto import mock_aws

with mock_aws():
    rds_client = boto3.client('rds', region_name='us-west-2')
    ec2_client = boto3.client('ec2', region_name='us-west-2')

    # Create a cluster
    cluster = rds_client.create_db_cluster(
        DBClusterIdentifier='test-cluster',
        DatabaseName='test-db',
        Engine='aurora-postgresql',
        MasterUsername='admin',
        MasterUserPassword='password',
        Port=5432,
        ScalingConfiguration={
            'MinCapacity': 2,
            'MaxCapacity': 3
        }
    )

    instance = rds_client.create_db_instance(
        DBInstanceIdentifier='test-instance',
        DBClusterIdentifier='test-cluster',
        AllocatedStorage=10,
        DBInstanceClass='db.t3.medium',
        Engine='aurora-postgresql',
        MasterUsername='admin',
        MasterUserPassword='password',
        Port=5432
    )

    # Create a security group
    vpc = ec2_client.describe_vpcs()
    vpc_id = vpc['Vpcs'][0]['VpcId']

    security_group = ec2_client.create_security_group(
        GroupName='test-sg',
        Description='Test security group for RDS cluster',
        VpcId=vpc_id
    )

    # Attach the security group to the cluster
    rds_client.modify_db_cluster(
        DBClusterIdentifier='test-cluster',
        VpcSecurityGroupIds=[security_group['GroupId']],
        ApplyImmediately=True
    )

    # Demonstrate the security group is not displayed in the cluster
    cluster_info = rds_client.describe_db_clusters(DBClusterIdentifier='test-cluster')
    print("Cluster Security Groups:", cluster_info['DBClusters'][0]['VpcSecurityGroups'])

    assert len(cluster_info['DBClusters'][0]['VpcSecurityGroups']) == 1