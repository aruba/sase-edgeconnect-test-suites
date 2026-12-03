import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from StcPython import StcPython
import os
import sys

pytestmark = [
    pytest.mark.system_vxoa_bgp_community,
    pytest.mark.Test_BGP_Community_TC_28
]
class Test_BGP_Community_TC_28(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50151: BGP Communities - TC28: Disable subnet share, verify appliance do not advertise any route to SP peers.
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

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def __expectedSubnetSharedOnSP(self, sp=0, expected_subnet_shared=0):
        self.step.genStep("Verify subnet shared on appliance %s" % self.sp_names[sp])
        act_subnet_shared = 2
        applianceCliToShell(self.spsessions[sp])
        for num in range(1, 31):
            ret_ss = self.spsessions[sp].execute("sc sh subnet learned | grep 'LRN_SPS' | wc -l")
            if (int(ret_ss) == 0 and expected_subnet_shared == 0) or (int(ret_ss) > 0 and expected_subnet_shared == 1):
                act_subnet_shared = expected_subnet_shared
                break
            else:
                time.sleep(45)
        applianceShellToCli(self.spsessions[sp])
        self.step.genInfo("Exp subnet shared, exp: %s, act: %s" % (expected_subnet_shared, act_subnet_shared))
        assert_equal(int(expected_subnet_shared), int(act_subnet_shared))

    def additionalTestingAndValidation(self):
        # before
        self.__expectedSubnetSharedOnSP(0, 1)
        self.__expectedSubnetSharedOnSP(1, 1)

        self.step.genStep("Disable subnet share, verify appliance do not advertise any route to SP peers.")
        for num, sess in enumerate(self.spsessions):
            sess.execute('system auto-subnet disable')
            sess.execute('wr m')
        self.step.genStep("Sleep 15 secons")
        time.sleep(15)
        self.__expectedSubnetSharedOnSP(0, 0)
        self.__expectedSubnetSharedOnSP(1, 0)

        self.step.genStep("Enable subnet share, verify appliance do advertise route to SP peers.")
        for num, sess in enumerate(self.spsessions):
            sess.execute('system auto-subnet enable')
            sess.execute('wr m')
        self.step.genStep("Sleep 15 secons")
        time.sleep(15)
        self.__expectedSubnetSharedOnSP(0, 1)
        self.__expectedSubnetSharedOnSP(1, 1)

    def after(self):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable subnet sharing on appliance %s" % self.sp_names[num])
            sess.execute('system auto-subnet enable')
            sess.execute('wr m')

    def test_BGP_Community_TC_28(self):
        self.systemVxoaBGPCommunityTemp()
