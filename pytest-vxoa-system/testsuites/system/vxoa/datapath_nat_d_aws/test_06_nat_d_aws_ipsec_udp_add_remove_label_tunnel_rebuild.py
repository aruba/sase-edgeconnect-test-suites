import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_nat_d_aws_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_nat_d_aws,
    pytest.mark.test_06_nat_d_aws_ipsec_udp_add_remove_label_tunnel_rebuild
]
class Test06NatDAwsIpsecUdpAddRemoveLabelTunnelRebuild(SystemVxoaNatDAwsTemp, TestCase):
    """
    VXOA-59875: Testcase to create and verify an IPSEC UDP tunnel remove and add label should rebuild tunnels
    In setup, with NAT on router, add and remove interface label and verify that the tunnels are up.
    author: mchavda
    """
    def test_06_nat_d_aws_ipsec_udp_add_remove_label_tunnel_rebuild(self):
        self.startOverlayManager()
        self.enableNATFlagUnderDeployment(self.sps[0], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.enableNATFlagUnderDeployment(self.sps[1], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.configureLabelUnderDeployment(self.sps[0], label1=self.label1, label2=self.label2, label3=self.label3)
        self.configureLabelUnderDeployment(self.sps[1], label1=self.label1, label2=self.label2, label3=self.label3)
        self.createBIO()
        self.applyBIO(BIO=self.BIO_name)
        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
        self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=2)

        self.configureLabelUnderDeployment(self.sps[0], label1="", label2="2", label3="3")
        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=1)
        self.sendTraffic()
        result = self.verifyFlowDetail(src_ip=self.tg1_eth1_ip, dst_ip=self.tg2_eth1_ip, sp=self.sps[0],
                                       section=self.drive_data['flow_detail'][0],
                                       sub_section=self.drive_data['flow_detail'][1],
                                       flow_field=self.drive_data['flow_detail'][2],
                                       value=self.drive_data['flow_detail'][3])
        assert_true(result)
        self.configureLabelUnderDeployment(self.sps[0], label1="1", label2="2", label3="3")
        self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
