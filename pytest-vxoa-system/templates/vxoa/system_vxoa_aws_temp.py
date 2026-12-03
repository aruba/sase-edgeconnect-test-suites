from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import boto3

class SystemVxoaAwsTemp():
    """
    Implemented AWS specific methods which can be imported in any other temp file and us it
    author: mchavda
    """
    def get_addresses(self, appliance):
        """
        Get info of all elastic ips in current appliance region

        appliance: index number of self.sp_name
        Type: int
        """
        res = self.ec2clients[appliance].describe_addresses()
        return res

    def get_address(self, appliance, address):
        """
        Get info of specific elastic ip in current appliance region

        appliance: index number of self.sp_name
        Type: int
        address: Tag of the elastic ip address
        Type: string
        """
        res = self.get_addresses(appliance)
        for address_info in res['Addresses']:
            if address_info.get('Tags'):
                for tag in address_info['Tags']:
                    if tag['Value'] == address:
                        return address_info
        return None

    def get_network_interfaces(self, appliance):
        """
        Get info of all interfaces in current appliance region

        appliance: index number of self.sp_name
        Type: int
        """
        return self.ec2clients[appliance].describe_network_interfaces()

    def get_network_interface(self, appliance, interface_name):
        """
        Get info of specific interface in current appliance region

        appliance: index number of self.sp_name
        Type: int
        interface name: name of the interface address
        Type: string
        """
        res = self.get_network_interfaces(appliance)
        for i in res['NetworkInterfaces']:
            for j in i['TagSet']:
                if j['Value'] == interface_name:
                    return i
        return None

    def disassociate_address(self, appliance, association_id=None, address=None):
        if association_id is None and address is None:
            self.step.genInfo("association id or address is mandatory")
        else:
            if association_id is None:
                association_id = self.get_address(appliance, address)['AssociationId']
            res = self.ec2clients[appliance].disassociate_address(AssociationId=association_id)
            return res

    def associate_address(self, appliance, interface_name, allocation_id=None, address=None,
                          allow_reassociation=False):
        if allocation_id is None and address is None:
            self.step.genInfo("association id or address is mandatory")
        else:
            interface = self.get_network_interface(appliance, interface_name)
            if allocation_id is None:
                allocation_id = self.get_address(appliance, address)['AllocationId']
            return self.ec2clients[appliance].associate_address(
                NetworkInterfaceId=interface['NetworkInterfaceId'],
                AllocationId=allocation_id,
                AllowReassociation=allow_reassociation)

    def allocate_address(self, appliance, domain='vpc'):
        allocation = self.ec2clients[appliance].allocate_address(Domain=domain)
        #response = ec2.associate_address(AllocationId=allocation['AllocationId'], InstanceId='INSTANCE_ID')
        return allocation

    def release_address(self, appliance, allocation_id):
        response = self.ec2clients[appliance].release_address(AllocationId=allocation_id)

    def allocateAndAssociateElasticIp(self, appliance, interface_name, address):
        allocation = self.allocate_address(appliance)
        self.step.genInfo(allocation['PublicIp'])
        association = self.associate_address(appliance, interface_name, allocation['AllocationId'])
        return allocation, association

    def disassociateAndReleaseElasticIp(self, appliance, association_id, allocation_id):
        self.disassociate_address(appliance, association_id)
        self.release_address(appliance, allocation_id)

    def create_transit_gateway(self, ec2_client, name, amazon_side_asn, auto_accept_shared_attachment='disable',
                               default_route_table_association='enable', default_route_table_propagation='enable',
                               vpn_ecmp_support='enable', dns_support='enable', multicast_support='disable',
                               transit_gateway_cidr_blocks=[], resource_type='transit-gateway', owner="automation",
                               department='india_sqa', dry_run=False):
        description = 'For hands on activity by mchavda'
        options = {
            'AmazonSideAsn': int(amazon_side_asn),
            'AutoAcceptSharedAttachments': auto_accept_shared_attachment,
            'DefaultRouteTableAssociation': default_route_table_association,
            'DefaultRouteTablePropagation': default_route_table_propagation,
            'VpnEcmpSupport': vpn_ecmp_support,
            'DnsSupport': dns_support,
            'MulticastSupport': multicast_support,
            'TransitGatewayCidrBlocks': transit_gateway_cidr_blocks
        }
        tag_specifications = [
            {
                'ResourceType': resource_type,
                'Tags': [
                    {
                        'Key': 'Name',
                        'Value': name
                    },
                    {
                        'Key': 'Owner',
                        'Value': owner
                    },
                    {
                        'Key': 'Department',
                        'Value': department
                    }
                ]
            },
        ]
        dry_run_flag = dry_run
        response = ec2_client.create_transit_gateway(Description=description, Options=options,
                                                     TagSpecifications=tag_specifications, DryRun=dry_run_flag)
        self.step.genInfo(response)
        return response

    def delete_transit_gateway(self, ec2_client, name, dry_run=False):
        self.step.genStep("Delete {} transit gateway".format(name))
        tgw_details = self.get_transit_gateway(self.ec2client_ap_south, name)
        if tgw_details:
            response = ec2_client.delete_transit_gateway(TransitGatewayId=tgw_details['TransitGatewayId'], DryRun=dry_run)
            self.step.genInfo(response)
        else:
            assert_true(False, "TGW {} not found".format(name))

    def get_transit_gateways(self, ec2_client):
        return ec2_client.describe_transit_gateways()

    def get_transit_gateway(self, ec2_client, tgw_name):
        res = self.get_transit_gateways(ec2_client)
        for i in res['TransitGateways']:
            for j in i['Tags']:
                if j['Value'] == tgw_name:
                    return i
        return False
