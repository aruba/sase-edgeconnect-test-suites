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
    pytest.mark.Test_BGP_Community_TC_20
]
class Test_BGP_Community_TC_20(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50142: BGP Communities - TC20: Enable subnet share and disable 'Automatically advertise local WAN subnets'
                and verify appliance does not advertises local & wan subnet to remote peers.
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 0
        # sqabgp3-ecva:
        # enable 'Automatically advertise local LAN subnets'
        # disable 'Automatically advertise local WAN subnets'
        # sqabgp3-ecvc:
        # disable 'Automatically advertise local LAN subnets'
        # enable 'Automatically advertise local WAN subnets'
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'disable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '5:55,6:666,7:7777']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'disable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def additionalTestingAndValidation(self):
        self.step.genStep("Enable subnet share and disable 'Automatically advertise local WAN subnets'")
        self.step.genStep("Verify appliance does not advertises local & wan subnet to remote peers.")

        self.step.genStep("Verify subnet on appliance %s" % self.sp_names[1])
        exp_lan_sub_cnt = 1
        act_lan_sub_cnt = 0
        exp_wan_sub_cnt = 0
        act_wan_sub_cnt = 0
        applianceCliToShell(self.spsessions[1])
        cmd_lan_1 = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1240') + "' | grep '" + lab_credentials.get('ip_1242') + "/24' | wc -l")
        for num in range(1, 31):
            act_lan_sub_cnt = self.spsessions[1].execute(cmd_lan_1)
            if int(act_lan_sub_cnt) == int(exp_lan_sub_cnt):
                break
            else:
                time.sleep(45)
        cmd_wan_1 = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1240') + "' | grep '" + lab_credentials.get('ip_1239') + "/24' | wc -l")
        for num in range(1, 31):
            act_wan_sub_cnt = self.spsessions[1].execute(cmd_wan_1)
            if int(act_wan_sub_cnt) == int(exp_wan_sub_cnt):
                break
            else:
                time.sleep(45)
        applianceShellToCli(self.spsessions[1])
        self.step.genInfo("Exp subnet shared, lan: %s, wan: %s" % (exp_lan_sub_cnt, exp_wan_sub_cnt))
        self.step.genInfo("Act subnet shared, lan: %s, wan: %s" % (act_lan_sub_cnt, act_wan_sub_cnt))
        assert_equal(int(act_lan_sub_cnt), int(act_lan_sub_cnt))
        assert_equal(int(act_wan_sub_cnt), int(act_wan_sub_cnt))

        self.step.genStep("Verify subnet on appliance %s" % self.sp_names[0])
        exp_lan_sub_cnt = 0
        act_lan_sub_cnt = 0
        exp_wan_sub_cnt = 1
        act_wan_sub_cnt = 0
        applianceCliToShell(self.spsessions[0])
        cmd_lan_2 = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1263') + "' | grep '" + lab_credentials.get('ip_1265') + "/24' | wc -l")
        for num in range(1, 31):
            act_lan_sub_cnt = self.spsessions[0].execute(cmd_lan_2)
            if int(act_lan_sub_cnt) == int(exp_lan_sub_cnt):
                break
            else:
                time.sleep(45)
        cmd_wan_2 = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1263') + "' | grep '" + lab_credentials.get('ip_1262') + "/24' | wc -l")
        for num in range(1, 31):
            act_wan_sub_cnt = self.spsessions[0].execute(cmd_wan_2)
            if int(act_wan_sub_cnt) == int(exp_wan_sub_cnt):
                break
            else:
                time.sleep(15)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("Exp subnet shared, lan: %s, wan: %s" % (exp_lan_sub_cnt, exp_wan_sub_cnt))
        self.step.genInfo("Act subnet shared, lan: %s, wan: %s" % (act_lan_sub_cnt, act_wan_sub_cnt))
        assert_equal(int(act_lan_sub_cnt), int(act_lan_sub_cnt))
        assert_equal(int(act_wan_sub_cnt), int(act_wan_sub_cnt))

    def test_BGP_Community_TC_20(self):
        self.systemVxoaBGPCommunityTemp()