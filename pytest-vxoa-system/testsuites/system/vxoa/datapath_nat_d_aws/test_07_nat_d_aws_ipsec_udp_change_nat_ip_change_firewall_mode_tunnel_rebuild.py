import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_nat_d_aws_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_nat_d_aws,
    pytest.mark.test_07_nat_d_aws_ipsec_udp_change_nat_ip_change_firewall_mode_tunnel_rebuild
]
class Test07NatDAwsIpsecUdpChangeNatIpChangeFirewallModeTunnelRebuild(SystemVxoaNatDAwsTemp, TestCase):
    """
    VXOA-59876: Testcase to create and verify an IPSEC UDP tunnel change nat ip and firewall mode should rebuild tunnels
    Changing the firewall mode from Allow all -> Stateful -> Stateful+NAT -> Harden
    and verify tunnels are rebuilt
    Firewall mode changes + case1
    author: mchavda
    """
    def init(self):
        self.flow_count = 1
        self.flow_index = 0
        self.ol_id = None
        self.security_mode_text = ["Allow All", "Stateful", "Stateful + SNAT", "Harden"]
        self.security_modes = [0, 2, 3, 1] # security-mode 3: 0: Allow All, 2: Stateful, 3: Stateful + SNAT, 1: Harden
        self.firewall_mode = True

    def test_07_nat_d_aws_ipsec_udp_change_nat_ip_change_firewall_mode_tunnel_rebuild(self):
        for firewall_mode in range(4):
            self.startOverlayManager()
            self.enableNATFlagUnderDeployment(self.sps[0], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
            self.enableNATFlagUnderDeployment(self.sps[1], nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
            self.configureLabelUnderDeployment(self.sps[0], label1=self.label1, label2=self.label2, label3=self.label3)
            self.configureLabelUnderDeployment(self.sps[1], label1=self.label1, label2=self.label2, label3=self.label3)
            self.configureFirewallModeUnderDeployment(self.sps[0], f_mode1=self.security_modes[firewall_mode])
            self.configureFirewallModeUnderDeployment(self.sps[1], f_mode1=self.security_modes[firewall_mode])
            self.createBIO()
            self.applyBIO(BIO=self.BIO_name)
            self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
            self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=2)

            self.disassociate_address(0, address=self.sqa3_ecva_wan0)
            self.allocation1, self.association1 = self.allocateAndAssociateElasticIp(0, self.sqa3_wan0,
                                                                                     self.sqa3_ecva_wan0)
            self.step.genInfo(self.allocation1)
            self.step.genInfo(self.association1)
            self.step.genInfo(self.allocation1['PublicIp'])
            self.disassociate_address(1, address=self.sqa3_ecvb_wan0)
            self.allocation2, self.association2 = self.allocateAndAssociateElasticIp(1, self.sqa3_wan0,
                                                                                     self.sqa3_ecvb_wan0)
            self.step.genInfo(self.allocation2)
            self.step.genInfo(self.association2)
            self.step.genInfo(self.allocation2['PublicIp'])
            new_public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0],
                                                           self.allocation1['PublicIp'])
            assert_true(new_public_ip1 == self.allocation1['PublicIp'])
            new_public_ip2 = self.waitForPublicIpDiscovery(self.sps[1], self.wan_interfaces[0],
                                                           self.allocation2['PublicIp'])
            assert_true(new_public_ip2 == self.allocation2['PublicIp'])
            self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
            self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=2)

            self.sendTraffic()
            result = self.verifyFlowDetail(src_ip=self.tg1_eth1_ip, dst_ip=self.tg2_eth1_ip, sp=self.sps[0],
                                           section=self.drive_data['flow_detail'][0],
                                           sub_section=self.drive_data['flow_detail'][1],
                                           flow_field=self.drive_data['flow_detail'][2],
                                           value=self.drive_data['flow_detail'][3])
            assert_true(result)
            self.abortTraffic()
            self.disassociateAndReleaseElasticIp(0, self.association1['AssociationId'],
                                                 self.allocation1['AllocationId'])
            self.associate_address(0, self.sqa3_wan0, address=self.sqa3_ecva_wan0)

            self.disassociateAndReleaseElasticIp(1, self.association2['AssociationId'],
                                                 self.allocation2['AllocationId'])
            self.associate_address(1, self.sqa3_wan0, address=self.sqa3_ecvb_wan0)
            old_public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0],
                                                           self.drive_data['ecva-wan-public-ip'][0])
            assert_true(old_public_ip1 == self.drive_data['ecva-wan-public-ip'][0])
            old_public_ip2 = self.waitForPublicIpDiscovery(self.sps[1], self.wan_interfaces[0],
                                                           self.drive_data['ecvb-wan-public-ip'][0])
            assert_true(old_public_ip2 == self.drive_data['ecvb-wan-public-ip'][0])
            self.verifyTunnelsUpCount(self.sps[0], expected_tunnels=2)
            self.verifyTunnelsUpCount(self.sps[1], expected_tunnels=2)

            self.restoreDeployment()
            self.gmsrest.removeApplyOverlay()
            if self.ol_id:
                # delete overlay
                self.gmsrest.delOverlays(self.ol_id)