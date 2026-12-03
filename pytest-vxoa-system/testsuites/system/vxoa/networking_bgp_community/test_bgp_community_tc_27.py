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
    pytest.mark.Test_BGP_Community_TC_27
]
class Test_BGP_Community_TC_27(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50150: BGP Communities - TC27: Configure local Static route and disable 'Advertise to Ecorg peers'
                and verify appliance does not advertise this local route to SP peers.
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 0
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '5:55,6:666,7:7777']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }
        self.new_static_route = (lab_credentials.get('ip_2426') + '/32')

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def additionalTestingAndValidation(self):
        self.step.genStep("Configure local Static route and disable 'Advertise to Ecorg peers'")

        self.step.genStep("Add a static route [%s] on appliance %s" % (self.new_static_route, self.sp_names[0]))
        self.spsessions[0].execute('no subnet %s' % self.new_static_route)
        time.sleep(2)
        if self.is_821x:
            sub_cmd = [
                'subnet %s' % self.new_static_route,
                'rtmap custom_rtmap_to_subsh 1 comment ""',
                'rtmap custom_rtmap_to_subsh 1 enable',
                'rtmap custom_rtmap_to_subsh 1 match matchstr prefix:%s,src_proto:local' % self.new_static_route,
                'rtmap custom_rtmap_to_subsh 1 set setstr action:deny'
            ]
            list(map(lambda x: self.spsessions[0].execute(x, timeout=60), sub_cmd))
        else:
            self.spsessions[0].execute('subnet %s advertize disable' % self.new_static_route)
        self.spsessions[0].execute('wr m')

        self.step.genStep("Sleep 30 secons")
        time.sleep(30)

        self.step.genStep("Verify subnet on appliance %s" % self.sp_names[0])
        exp_static_adv = []
        exp_static_cnt = 1
        act_static_cnt = 0
        applianceCliToShell(self.spsessions[0])
        cmd_static = "sc sh subnet configured | grep '%s'" % self.new_static_route
        for num in range(1, 31):
            ret_static = self.spsessions[0].execute(cmd_static)
            rows = ret_static.strip().splitlines()
            if len(rows) >= int(exp_static_cnt):
                act_static_cnt = 1
                exp_static_adv = rows[0].strip().split()
                self.step.genInfo("exp_static_adv: %s" % exp_static_adv)
                break
            else:
                time.sleep(45)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("Exp static routes, exp: %s, act: %s" % (exp_static_cnt, act_static_cnt))
        assert_equal(int(act_static_cnt), int(exp_static_cnt))
        assert_true('ADV' not in exp_static_adv)

        self.step.genStep("and verify appliance does not advertise this local route to SP peers.")

        self.step.genStep("Verify subnet on appliance %s" % self.sp_names[1])
        exp_static_cnt = 0
        act_static_cnt = 0
        applianceCliToShell(self.spsessions[1])
        cmd_static = ("sc sh subnet learned | grep 'LRN_SPS," + lab_credentials.get('ip_1240') + "' | grep '%s' | wc -l") % self.new_static_route
        for num in range(1, 31):
            act_static_cnt = self.spsessions[1].execute(cmd_static)
            if int(act_static_cnt) == int(exp_static_cnt):
                break
            else:
                time.sleep(45)
        applianceShellToCli(self.spsessions[1])
        self.step.genInfo("Exp static routes, exp: %s, act: %s" % (exp_static_cnt, act_static_cnt))
        assert_equal(int(act_static_cnt), int(exp_static_cnt))

    def after(self):
        self.step.genStep("Remove the static route [%s] from appliance %s" % (self.new_static_route, self.sp_names[0]))
        self.spsessions[0].execute('no subnet %s' % self.new_static_route)
        time.sleep(2)
        if self.is_821x:
            self.spsessions[0].execute('no rtmap custom_rtmap_to_subsh 1', timeout=60)
        self.spsessions[0].execute('wr m')

    def test_BGP_Community_TC_27(self):
        self.systemVxoaBGPCommunityTemp()