import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_zone_based_firewall_with_default_zone_not_assign_zone_in_deployment_bio
]
class TestZoneBasedFirewallWithDefaultZoneNotAssignZoneInDeploymentBIO(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53370: Create a drop rule for natted IPs under Zone based firewall with default zone and do not assign any zones in deployment or BIO.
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
        self.overlay_zone_id = "0"

    def test_zone_based_firewall_with_default_zone_not_assign_zone_in_deployment_bio(self):
        self.systemVxoaBranchNatZoneBasedFirewallTemp()

    def after(self):
        self.delFirewallZones()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.spsessions[0].execute("no sec-map 0_0 10")
        self.spsessions[0].execute("no sec-map 0_0")

    def configNATPool(self, sp):
        pass

    def configureSecurityPolicy(self):
        self.step.genStep("Configure security policy")
        # default to default
        self.spsessions[0].execute("sec-map 0_0 10 match matchstr either_ip:%s" % self.trans_src)
        self.spsessions[0].execute("sec-map 0_0 10 set action:deny")
        self.spsessions[0].execute("sec-map 0_0 10 misc rule:enable,logging:disable,logging_priority:0")
