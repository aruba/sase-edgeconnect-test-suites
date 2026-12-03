import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_zone_based_firewall_with_default_zone_assign_zone_in_deployment_bio_nat_pool
]
class TestZoneBasedFirewallWithDefaultZoneAssignZoneInDeploymentBIONATPool(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53374: Create a rule with natted IP pool and verify that it works
    author: Roxanne

    """
    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        self.use_nat_pool = True

        self.zones = ['Business']
        self.business = "Business"
        self.zbf_zone_id = "0"
        self.overlay_zone_id = "1"

    def test_zone_based_firewall_with_default_zone_assign_zone_in_deployment_bio_nat_pool(self):
        self.configNewFirewallZoning(enable=False)
        self.systemVxoaBranchNatZoneBasedFirewallTemp()

    def after(self):
        self.delFirewallZones()
        self.overlay_zone_id = "0"
        self.setInterfaceZone()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def configureSecurityPolicy(self):
        self.step.genStep("Configure security policy")
        # default to business
        self.spsessions[0].execute("sec-map 0_1 10 match matchstr either_ip:%s" % self.pool_subnet)
        self.spsessions[0].execute("sec-map 0_1 10 set action:deny")
        self.spsessions[0].execute("sec-map 0_1 10 misc rule:enable,logging:disable,logging_priority:0")
