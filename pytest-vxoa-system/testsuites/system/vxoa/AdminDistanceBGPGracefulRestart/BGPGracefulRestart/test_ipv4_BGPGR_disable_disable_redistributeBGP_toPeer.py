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
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.bgpGR_common,
    pytest.mark.bgpgrDisBGPnoRedis,
    pytest.mark.fromsecondGroup,
    pytest.mark.WAONE
]
class Test_ipv4_BGPGR_disable_disable_redistributeBGP_toPeer(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP2 BGP with Graceful Restart disabled, disable bgp subnet share, check SP1 doesn't have this route any more, but SP2 still has this route.")
        # self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )

        # self.crouter_vrrp_ip = '<redacted-ip>'
        # self.crouter_vrrp_ip_to_tg = '<redacted-ip>'

        self.crouter_vrrp_ip = self.sp2lan0 + '.' + '254'
        self.step.genInfo(self.crouter_vrrp_ip)
        self.crouter_vrrp_ip_to_tg = self.tgb1Eth1 + '.' + '254'
        self.step.genInfo(self.crouter_vrrp_ip_to_tg)

        self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        self.crouterVRRPIP_with_zero = self.crouterVRRPIP_zero + '/24'

        self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        self.crouterVRRPtoTG_with_zero = self.crouterVRRPtoTG_zero + '/24'

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_ipv4_BGPGR_disable_disable_redistributeBGP_toPeer(self):
        # Clean up and config bgp and vrrp
        self.systemVxoaBGPGracefulRestartTemp()

        self.step.genStep(" CLI to disable bgp graceful restart. ")
        self.ospfc = ['no bgp graceful-restart enable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.step.genStep(" Check bgp GR is disabled. ")
        self.sp2.Check_BGP_GracefulRestart_status('No')

        self.step.genStep(" Check SP1 has the destination route from SP2. ")
        self.CHECK_SP1_HAS_Route()

        self.step.genStep(" CLI to disable bgp redistribution to peer. ")
        if self.beyond821:
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.sp2.addRoutemap(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out", prio="10",
                                 src_proto="bgp", action="deny")
        else:
            self.ospfc = ['system auto-subnet bgp-redistribute disable']
            self.sp2.config_SP_OSPF(self.ospfc)

        # Check SP1 doesn't have the route
        self.step.genStep(" Check SP1 doesn't have the route after SP2 disable bgp redistribution to peer. ")
        self.CHECK_SP1_HAS_NOroute_in_TestCase()

        # Check SP2 still has this route     
        self.step.genStep(" Check SP2 still has the route after SP2 disable bgp redistribution to peer.")
        self.check_SP_has_route()

        if self.beyond821:
            self.sp2.delRoutemap(self.spsessions[1])
        else:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
            self.sp2.config_SP_OSPF(self.ospfc)
