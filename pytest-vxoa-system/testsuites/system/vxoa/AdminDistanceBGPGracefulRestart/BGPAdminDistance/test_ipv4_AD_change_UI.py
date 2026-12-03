import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.ADrest,
    pytest.mark.systemtest_vxoa_admin_distance_common
]
class Test_ipv4_AD_47868_rmtOSPF_localEBGP(SystemVxoaAdminDistanceOSPF, TestCase):
    """
    VXOA-: 47868
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 and SP2 has overlay. SP1 has the destination route, one is from remote OSPF, the other source is local eBGP. Traffic picks the smaller AD.")
        self.step.genInfo(
            " Rmote learned AD is 20 over local ebgp 25, so SP1 best route is the remote learned, and it will not advertise back to where it learns from. ")
        # self.step.genInfo(" Local AD is 1, remote static is 10. Ping traffic go through Local static.")
        # self.step.genInfo(" . ")
        # self.step.genInfo(" VR2 has both routes type are E1. This test case is checking <redacted-ip> ONLY." )

    def test_ipv4_AD_47868_rmtOSPF_localEBGP(self):

        newdata1 = {
            "ebgp": 25,
            "ospf": 30,
            "sub_shared": 15,
            "sub_shared_ospf": 20,
            "ibgp": 12,
            "sub_shared_bgp": 20,
            "local": 1
        }
        # self.flowthings = Flowlib()

        self.step.genStep("Setup AD to be: %s" % newdata1)
        # val1 = self.flowthings.AD_configPage_by_SP(RestURL.ADMIN_DISTANCE, self.sps[1], self.spip2)
        val1 = applianceGetBySp(RestURL.ADMIN_DISTANCE, self.sps[1])
        self.step.genInfo(json.dumps(val1, indent=4))
        val2 = appliancePostBySp(RestURL.ADMIN_DISTANCE, newdata1, self.sps[1])
        # val2 = appliancePost(RestURL.ADMIN_DISTANCE, newdata1, other_app='yes')
        self.step.genInfo(val2)
        # val10 = applianceGet(RestURL.ADMIN_DISTANCE, other_app='yes')
        val10 = applianceGetBySp(RestURL.ADMIN_DISTANCE, self.sps[1])
        self.step.genInfo(json.dumps(val10, indent=4))
        if val10['ospf'] == 30 and val10['sub_shared'] == 15 and val10['ibgp'] == 12:
            self.step.genInfo(" Able to use REST api to change admin distance values. ")
        else:
            self.step.genInfo(" Not able to use REST api to change admin distance values. ")
            raise AssertionError(" Not able to use REST api to change admin distance values. ")

        newdata = {
            "ebgp": 25,
            "ospf": 20,
            "sub_shared": 10,
            "sub_shared_ospf": 20,
            "ibgp": 20,
            "sub_shared_bgp": 20,
            "local": 1
        }
        self.step.genStep("Reset to default AD: %s" % newdata)
        # val20 = appliancePost(RestURL.ADMIN_DISTANCE, newdata1, other_app='yes')
        val20 = appliancePostBySp(RestURL.ADMIN_DISTANCE, newdata, self.sps[1])
        self.step.genInfo(val20)

    def tearDown(self):
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router ospf 1']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router ospf 1', 'no router bgp 1000', 'no router bgp 100']
        for x in vrc5:
            self.vrs[2]['vr_sess'].execute(x)

        vrc6 = ['config t', 'no router ospf 1', 'no route-map for95-20', 'no ip prefix-list for95-20']
        for x in vrc6:
            self.vrs[1]['vr_sess'].execute(x)

        self.ospfc = ['no ospf interface lan2', 'ospf disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.ospfc = [
            'no subnet %s nexthop %s' % (self.vra7g5_with_zero, self.vra7_g2),
            'no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2)
        ]
        self.sp1.config_SP_OSPF(self.ospfc)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
