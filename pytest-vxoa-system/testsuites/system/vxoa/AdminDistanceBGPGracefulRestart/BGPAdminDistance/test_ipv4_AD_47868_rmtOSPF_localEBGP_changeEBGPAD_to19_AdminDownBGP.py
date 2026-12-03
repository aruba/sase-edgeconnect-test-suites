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
    pytest.mark.localebgpAdminDownBGP,
    pytest.mark.group_47868Group1,
    pytest.mark.localebgpGp
]
class Test_ipv4_AD_47868_rmtOSPF_localEBGP_changeEBGPAD_to19_AdminDownBGP(SystemVxoaAdminDistanceOSPF,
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
        self.step.genInfo(" Change ebgp AD to 19. SP1 best route is local ebgp, will advertise it out to remote SP.")
        self.step.genInfo(" SP1 ebgp admin down, SP1 withdraw the route from SP2.")
        # self.step.genInfo(" . ")
        # self.step.genInfo(" VR2 has both routes type are E1. This test case is checking <redacted-ip> ONLY." )

    def test_ipv4_AD_47868_rmtOSPF_localEBGP_changeEBGPAD_to19_AdminDownBGP(self):
        self.systemVxoaAdminDistanceOSPFTemp()
        self.configOSPF_VR15_ecvb_and_VR15VR8()
        self.configOSPF_VR8VR7()
        self.check_VR8_VR7_hasThisRoute()

        self.Check_SP2_has_route()
        self.Check_SP1_has_route()
        self.Get_SP1_route_source(self.tgb3Eth2_with_zero)
        self.Config_EBGP_VR7_SP1()
        self.SP1_multiSameRoute_EBGP_changeEBGPAD_to19()

        self.step.genStep(" In SP1, admin down bgp peer. ")
        self.SP2_hasNORoute_from_SP1()
        self.ospfc1 = ['bgp neighbor %s disable' % self.vra7_g2]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.SP2_hasNORoute_from_SP1()

        self.Delete_EBGP_VR7_SP1()
