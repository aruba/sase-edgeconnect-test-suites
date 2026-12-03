import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_nat_d_aws_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_nat_d_aws,
    pytest.mark.test_02_nat_d_aws_ipsec_udp_change_nat_ip_tunnel_rebuild_cross_connnect
]
class Test02NatDAwsIpsecUdpChangeNatIpTunnelRebuildCrossConnnect(SystemVxoaNatDAwsTemp, TestCase):
    """
    VXOA-59871: Testcase to create and verify an IPSEC UDP tunnel between two appliances sitting behind NAT devices. Add Cross connect.
    Verify that the tunnels are up and running.
    Change the NAT IP of one side on NAT device and verify that the tunnels are rebuilt.
    cross connect + case1
    author: mchavda
    """
    def init(self):
        self.flow_count = 1
        self.flow_index = 0
        self.ol_id = None
        self.cross = True

    def test_02_nat_d_aws_ipsec_udp_change_nat_ip_tunnel_rebuild_cross_connnect(self):
        self.startOverlayManager()
        self.enableNATFlagUnderDeployment(self.sps[0], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.enableNATFlagUnderDeployment(self.sps[1], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.configureLabelUnderDeployment(self.sps[0], label1=self.label1, label2=self.label2, label3=self.label3)
        self.configureLabelUnderDeployment(self.sps[1], label1=self.label1, label2=self.label2, label3=self.label3)
        self.createBIO()
        self.applyBIO(BIO=self.BIO_name)
        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=4)
        self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=4)

        self.disassociate_address(0, address=self.sqa3_ecva_wan0)
        self.allocation1, self.association1 = self.allocateAndAssociateElasticIp(0, self.sqa3_wan0, self.sqa3_ecva_wan0)
        self.step.genInfo(self.allocation1)
        self.step.genInfo(self.association1)
        self.step.genInfo(self.allocation1['PublicIp'])
        new_public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0], self.allocation1['PublicIp'])
        assert_true(new_public_ip1 == self.allocation1['PublicIp'])
        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=4)
        self.sendTraffic()
        result = self.verifyFlowDetail(src_ip=self.tg1_eth1_ip, dst_ip=self.tg2_eth1_ip, sp=self.sps[0],
                                       section=self.drive_data['flow_detail'][0],
                                       sub_section=self.drive_data['flow_detail'][1],
                                       flow_field=self.drive_data['flow_detail'][2],
                                       value=self.drive_data['flow_detail'][3])
        assert_true(result)
        self.disassociateAndReleaseElasticIp(0, self.association1['AssociationId'], self.allocation1['AllocationId'])
        self.associate_address(0, self.sqa3_wan0, address=self.sqa3_ecva_wan0)
        old_public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0],
                                                       self.drive_data['ecva-wan-public-ip'][0])
        assert_true(old_public_ip1 == self.drive_data['ecva-wan-public-ip'][0])
        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=4)

        self.disassociate_address(1, address=self.sqa3_ecvb_wan0)
        self.allocation2, self.association2 = self.allocateAndAssociateElasticIp(1, self.sqa3_wan0, self.sqa3_ecvb_wan0)
        self.step.genInfo(self.allocation2)
        self.step.genInfo(self.association2)
        self.step.genInfo(self.allocation2['PublicIp'])
        new_public_ip2 = self.waitForPublicIpDiscovery(self.sps[1], self.wan_interfaces[0],
                                                       self.allocation2['PublicIp'])
        assert_true(new_public_ip2 == self.allocation2['PublicIp'])

        self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=4)
        result = self.verifyFlowDetail(src_ip=self.tg1_eth1_ip, dst_ip=self.tg2_eth1_ip, sp=self.sps[0],
                                       section=self.drive_data['flow_detail'][0],
                                       sub_section=self.drive_data['flow_detail'][1],
                                       flow_field=self.drive_data['flow_detail'][2],
                                       value=self.drive_data['flow_detail'][3])
        assert_true(result)

        self.disassociateAndReleaseElasticIp(1, self.association2['AssociationId'], self.allocation2['AllocationId'])
        self.associate_address(1, self.sqa3_wan0, address=self.sqa3_ecvb_wan0)
        old_public_ip1 = self.waitForPublicIpDiscovery(self.sps[1], self.wan_interfaces[0],
                                                       self.drive_data['ecvb-wan-public-ip'][0])
        assert_true(old_public_ip1 == self.drive_data['ecvb-wan-public-ip'][0])
        self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=4)
