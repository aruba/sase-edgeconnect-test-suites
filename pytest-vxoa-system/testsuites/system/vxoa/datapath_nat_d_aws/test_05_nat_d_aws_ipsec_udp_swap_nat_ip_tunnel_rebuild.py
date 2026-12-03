import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_nat_d_aws_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_nat_d_aws,
    pytest.mark.test_05_nat_d_aws_ipsec_udp_swap_nat_ip_tunnel_rebuild
]
class Test05NatDAwsIpsecUdpSwapNatIpTunnelRebuild(SystemVxoaNatDAwsTemp, TestCase):
    """
    VXOA-59874: Testcase to create and verify an IPSEC UDP tunnel swap nat ip should rebuild tunnels
    Translate IP address of interfaces to public IP addresses.
    Verify that the tunnels are up and running.
    Now swap the public IP addresses on router and verify that the tunnels are re-built
    author: mchavda
    """
    def test_05_nat_d_aws_ipsec_udp_swap_nat_ip_tunnel_rebuild(self):
        self.startOverlayManager()
        self.enableNATFlagUnderDeployment(self.sps[0], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.enableNATFlagUnderDeployment(self.sps[1], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.configureLabelUnderDeployment(self.sps[0], label1=self.label1, label2=self.label2, label3=self.label3)
        self.configureLabelUnderDeployment(self.sps[1], label1=self.label1, label2=self.label2, label3=self.label3)
        self.createBIO()
        self.applyBIO(BIO=self.BIO_name)
        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
        self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=2)

        self.disassociate_address(0, address=self.sqa3_ecva_wan0)
        self.disassociate_address(0, address=self.sqa3_ecva_wan3)
        self.associate_address(0, self.sqa3_wan0, address=self.sqa3_ecva_wan3)
        self.associate_address(0, self.sqa3_wan3, address=self.sqa3_ecva_wan0)

        public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0],
                                                       self.drive_data['ecva-wan-public-ip'][1])
        assert_true(public_ip1 == self.drive_data['ecva-wan-public-ip'][1])
        public_ip2 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[1],
                                                       self.drive_data['ecva-wan-public-ip'][0])
        assert_true(public_ip2 == self.drive_data['ecva-wan-public-ip'][0])

        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
        self.sendTraffic()
        result = self.verifyFlowDetail(src_ip=self.tg1_eth1_ip, dst_ip=self.tg2_eth1_ip, sp=self.sps[0],
                                       section=self.drive_data['flow_detail'][0],
                                       sub_section=self.drive_data['flow_detail'][1],
                                       flow_field=self.drive_data['flow_detail'][2],
                                       value=self.drive_data['flow_detail'][3])
        assert_true(result)

        self.disassociate_address(0, address=self.sqa3_ecva_wan3)
        self.disassociate_address(0, address=self.sqa3_ecva_wan0)
        self.associate_address(0, self.sqa3_wan0, address=self.sqa3_ecva_wan0)
        self.associate_address(0, self.sqa3_wan3, address=self.sqa3_ecva_wan3)

        public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0],
                                                   self.drive_data['ecva-wan-public-ip'][0])
        assert_true(public_ip1 == self.drive_data['ecva-wan-public-ip'][0])
        public_ip2 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[1],
                                                   self.drive_data['ecva-wan-public-ip'][1])
        assert_true(public_ip2 == self.drive_data['ecva-wan-public-ip'][1])

        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
