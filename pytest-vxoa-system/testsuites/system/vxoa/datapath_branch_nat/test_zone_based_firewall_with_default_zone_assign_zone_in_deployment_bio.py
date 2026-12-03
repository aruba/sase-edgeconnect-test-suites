import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_zone_based_firewall_with_default_zone_assign_zone_in_deployment_bio
]
class TestZoneBasedFirewallWithDefaultZoneAssignZoneInDeploymentBIO(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53372: Create a drop rule for natted IPs under Zone based firewall with default zone and assign zones in deployment and BIO.
    Verify that the traffic is dropped
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

        self.zones = ['Business']
        self.business = "Business"
        self.zbf_zone_id = "0"
        self.overlay_zone_id = "1"

    def test_zone_based_firewall_with_default_zone_assign_zone_in_deployment_bio(self):
        self.configNewFirewallZoning(enable=False)
        self.systemVxoaBranchNatZoneBasedFirewallTemp()

    def after(self):
        self.delFirewallZones()
        self.overlay_zone_id = "0"
        self.setInterfaceZone()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def configNATPool(self, sp):
        pass

    def configureSecurityPolicy(self):
        self.step.genStep("Configure security policy")
        # default to business
        self.spsessions[0].execute("sec-map 0_1 10 match matchstr either_ip:%s" % self.trans_src)
        self.spsessions[0].execute("sec-map 0_1 10 set action:deny")
        self.spsessions[0].execute("sec-map 0_1 10 misc rule:enable,logging:disable,logging_priority:0")