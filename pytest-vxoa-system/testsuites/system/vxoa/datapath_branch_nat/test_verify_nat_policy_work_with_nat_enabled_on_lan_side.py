import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_verify_nat_policy_work_with_nat_enabled_on_lan_side
]
class TestEnablePortForwardingWithSnatAndConfigureLanSNAT(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53392:Verify that NAT policies work with NAT enabled on LAN side
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_verify_nat_policy_work_with_nat_enabled_on_lan_side(self):
        self.systemVxoaBranchNatTemp()

    def configureNAT(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        for i, modeIf in enumerate(self.b_deployment['modeIfs']):
            if modeIf['ifName'] == 'wan0':
                self.b_deployment['modeIfs'][i]['applianceIPs'][0]["behindNAT"] = 'auto'

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, self.b_deployment)
        time.sleep(10)

    def configureProtocals(self):
        self.configureNAT()

    def after(self):
        for i, modeIf in enumerate(self.b_deployment['modeIfs']):
            if modeIf['ifName'] == 'wan0':
                self.b_deployment['modeIfs'][i]['applianceIPs'][0]["behindNAT"] = 'none'

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, self.b_deployment)
        time.sleep(10)




