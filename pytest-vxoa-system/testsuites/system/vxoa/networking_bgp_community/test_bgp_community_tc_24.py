import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from StcPython import StcPython
import os
import sys

pytestmark = [
    pytest.mark.system_vxoa_bgp_community,
    pytest.mark.Test_BGP_Community_TC_24
]
class Test_BGP_Community_TC_24(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50146: BGP Communities - TC24: Enable subnet share and disable 'Redistribute OSPF routes to SD-WAN fabric'
                and verify OSPF learned routes are not advertised via subnet share.
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 0
        # disable 'Redistribute OSPF routes to SD-WAN fabric'
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['disable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '5:55,6:666,7:7777']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['disable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def additionalTestingAndValidation(self):
        self.step.genStep("Enable subnet share and disable 'Redistribute OSPF routes to SD-WAN Fabric'")
        self.step.genStep("and verify OSPF learned routes are not advertised via subnet share.")

        self.step.genStep("Verify subnet on appliance %s" % self.sp_names[1])
        exp_ospf_sub_cnt = 0
        act_ospf_sub_cnt = 0
        applianceCliToShell(self.spsessions[1])
        cmd_ospf_1 = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1240') + ",LRN_OSPF' | wc -l")
        for num in range(1, 31):
            act_ospf_sub_cnt = self.spsessions[1].execute(cmd_ospf_1)
            if int(exp_ospf_sub_cnt) == int(act_ospf_sub_cnt):
                break
            else:
                time.sleep(45)
        applianceShellToCli(self.spsessions[1])
        self.step.genInfo("Exp subnet shared bgp routes, exp: %s, act: %s" % (exp_ospf_sub_cnt, act_ospf_sub_cnt))
        assert_equal(int(exp_ospf_sub_cnt), int(act_ospf_sub_cnt))

        self.step.genStep("Verify subnet on appliance %s" % self.sp_names[0])
        exp_ospf_sub_cnt = 0
        act_ospf_sub_cnt = 0
        applianceCliToShell(self.spsessions[0])
        cmd_ospf_2 = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1263') + ",LRN_OSPF' | wc -l")
        for num in range(1, 31):
            act_ospf_sub_cnt = self.spsessions[0].execute(cmd_ospf_2)
            if int(exp_ospf_sub_cnt) == int(act_ospf_sub_cnt):
                break
            else:
                time.sleep(45)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("Exp subnet shared bgp routes, exp: %s, act: %s" % (exp_ospf_sub_cnt, act_ospf_sub_cnt))
        assert_equal(int(exp_ospf_sub_cnt), int(act_ospf_sub_cnt))

    def test_BGP_Community_TC_24(self):
        self.systemVxoaBGPCommunityTemp()