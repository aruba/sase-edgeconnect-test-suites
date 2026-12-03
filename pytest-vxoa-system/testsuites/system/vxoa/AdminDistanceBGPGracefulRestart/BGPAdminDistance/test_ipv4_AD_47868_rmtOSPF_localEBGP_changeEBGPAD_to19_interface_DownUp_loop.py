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
    pytest.mark.localebgpInterfdownLoop,
    pytest.mark.group_47868Group1,
    pytest.mark.localebgpGp
]
class Test_ipv4_AD_47868_rmtOSPF_localEBGP_changeEBGPAD_to19_interface_DownUp_loop(SystemVxoaAdminDistanceOSPF,
                                                                                   TestCase):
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
            " SP1 shut interface, no shut interface, 2 times. If too many times, the VR ssh session is terminating.")
        # self.step.genInfo(" Local AD is 1, remote static is 10. Ping traffic go through Local static.")
        # self.step.genInfo(" . ")
        # self.step.genInfo(" VR2 has both routes type are E1. This test case is checking <redacted-ip> ONLY." )

    def test_ipv4_AD_47868_rmtOSPF_localEBGP_changeEBGPAD_to19_interface_DownUp_loop(self):
        self.systemVxoaAdminDistanceOSPFTemp()
        self.configOSPF_VR15_ecvb_and_VR15VR8()
        self.configOSPF_VR8VR7()
        self.check_VR8_VR7_hasThisRoute()

        self.Check_SP2_has_route()
        self.Check_SP1_has_route()
        self.Get_SP1_route_source(self.tgb3Eth2_with_zero)
        self.Config_EBGP_VR7_SP1()
        self.SP1_multiSameRoute_EBGP_changeEBGPAD_to19()

        for x in range(2):
            self.sp1.AdminUpWan(['lan2'])
            self.step.genInfo(" ====== Loop number: %s starts ======" % x)
            self.step.genStep(" SP1 lan2 shutdown. ")
            self.ospfc1 = ['interface lan2 shutdown']
            self.sp1.config_SP_OSPF(self.ospfc1)
            time.sleep(10)
            self.SP2_hasNORoute_from_SP1()

            self.step.genStep(" No SP1 lan2 shutdown. ")
            self.ospfc1 = ['no interface lan2 shutdown']
            self.sp1.config_SP_OSPF(self.ospfc1)
            time.sleep(10)
            self.sp1.AdminUpWan(['lan2'])

            self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                          "bgp router-id %s" % self.sprouterid,
                          'bgp neighbor %s remote-as 1000 %s' % (self.vra7_g2, self.peer_type_keyword), 'bgp enable']
            self.sp1.config_SP_OSPF(self.ospfc)
            self.sp1.configRouteMapOnSP(self.vra7_g2, 0)

            self.step.genStep("Verify SP1, VR7 eBGP is established ")
            bgpup = self.sp1.verifyBGPPeerState(self.vra7_g2)
            if bgpup == 1:
                self.step.genInfo(' == SP1 ebgp with VR7 is UP.')
            else:
                self.step.genInfo('== SP1 ebgp with VR7 is NOT up. ==')
                assert_equal(bgpup, '1')

            self.SP2_hasRoute_from_SP1()
            self.step.genInfo(" ====== Loop number: %s finishes ======" % x)

        self.Delete_EBGP_VR7_SP1()

    def tearDown(self):

        self.ospfc = ['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        # vrc4=['config t', 'no router bgp 1000', 'exit']
        # vrc5=['config t', 'no router bgp 1000']
        # for x in vrc5:
        # self.vrs[2]['vr_sess'].execute(x)

        self.ospfc = ['ospf disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.ospfc = [
            'no subnet %s nexthop %s' % (self.vra7g5_with_zero, self.vra7_g2),
            'no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2)
        ]
        self.sp1.config_SP_OSPF(self.ospfc)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
