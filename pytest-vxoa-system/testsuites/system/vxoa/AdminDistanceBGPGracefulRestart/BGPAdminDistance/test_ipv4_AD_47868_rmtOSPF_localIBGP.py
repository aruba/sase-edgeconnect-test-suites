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
    pytest.mark.localibgp1,
    pytest.mark.localibgpGroup,
    pytest.mark.group_47868Group1
]
class Test_ipv4_AD_47868_rmtOSPF_localIBGP_chgSubnetShareMetric_to10(SystemVxoaAdminDistanceOSPF, TestCase):
    """
    VXOA-: 47868
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 and SP2 has overlay. SP1 has the destination route, one is from remote OSPF, the other source is local iBGP. Traffic picks the smaller AD. Same Ad, pick the smaller metric.")
        # self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        # self.step.genInfo(" Local AD is 1, remote static is 10. Ping traffic go through Local static.")
        # self.step.genInfo(" . ")
        # self.step.genInfo(" VR2 has both routes type are E1. This test case is checking <redacted-ip> ONLY." )

    def test_ipv4_AD_47868_rmtOSPF_localIBGP_chgSubnetShareMetric_to10(self):
        self.systemVxoaAdminDistanceOSPFTemp()
        self.configOSPF_VR15_ecvb_and_VR15VR8()
        self.configOSPF_VR8VR7()
        self.check_VR8_VR7_hasThisRoute()

        self.Check_SP2_has_route()
        self.Check_SP1_has_route()
        self.Get_SP1_route_source(self.tgb3Eth2_with_zero)
        self.Config_iBGP_VR7_SP1()
        self.SP1_multiSameRoute_iBGP_changeSubnetshareMetric_to10()

        self.Delete_iBGP_VR7_SP1()
