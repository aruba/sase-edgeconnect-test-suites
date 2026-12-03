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
    pytest.mark.systemtest_vxoa_admin_distance_common,
    pytest.mark.ospfmetric19Loop,
    pytest.mark.group_47868Group1
]
class Test_ipv4_AD_47868_rmtOSPF_localOSPF_changeSubnetshareMetric_to19(SystemVxoaAdminDistanceOSPF, TestCase):
    """
    VXOA-: 47868
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 and SP2 has overlay. SP1 has the destination route, one is from remote OSPF, the other source is local ospf. Same AD, change SP2 redistribute metric 19.")
        self.step.genInfo(" SP1 remote learn will have smaller metric, will not advertise to remote peer.")
        # self.step.genInfo(" Local AD is 1, remote static is 10. Ping traffic go through Local static.")
        # self.step.genInfo(" . ")
        # self.step.genInfo(" VR2 has both routes type are E1. This test case is checking <redacted-ip> ONLY." )

    def test_ipv4_AD_47868_rmtOSPF_localOSPF_changeSubnetshareMetric_to19(self):
        self.systemVxoaAdminDistanceOSPFTemp()
        self.configOSPF_VR15_ecvb_and_VR15VR8()
        self.configOSPF_VR8VR7()

        # self.check_VR8_VR7_hasThisRoute()

        for x in range(10):
            self.step.genInfo(" ================== Loop number : %s starts ================= " % x)
            self.Check_SP2_has_route()
            self.Check_SP1_has_route()
            # self.Get_SP1_route_source(self.tgb3Eth2_with_zero)

            self.Config_OSPF_SP1_VR8()

            self.SP1_multiSameRoute_OSPF_changeSubnetshareMetric_to19()
            time.sleep(3)
            self.Delete_OSPF_SP1_VR8()
            if self.beyond_821x:
                self.ospfc1 = [
                    'rtmap custom_rtmap_to_subsh 20 set setstr action:deny',
                    'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
                ]
                self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
                self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            else:
                self.ospfc1 = [
                    'system auto-subnet bgp-redistribute disable',
                    'no ospf redistribute bgp',
                    'no bgp redistribute ospf'
                ]
            self.sp1.config_SP_OSPF(self.ospfc1)
            self.sp2.config_SP_OSPF(self.ospfc1)

            self.step.genInfo(" ================= Loop number : %s finishes ================= " % x)

    def tearDown(self):
        # self.__cleanup_Overlay
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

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
