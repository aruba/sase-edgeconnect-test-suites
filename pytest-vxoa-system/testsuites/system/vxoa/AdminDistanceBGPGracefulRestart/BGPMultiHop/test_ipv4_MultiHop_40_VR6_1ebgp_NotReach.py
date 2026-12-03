import lab_credentials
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
    pytest.mark.vr6reach2Two,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.group_40tests
]
class Test_ipv4_Multihop_40_VR6_1ebgp_Reach(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 skips VR2 to have ibgp with VR6, VR6 ebgp with VR4. SP1 has mgmt route to VR6_G5 in order to have ibgp peer up. VR6 has route " + lab_credentials.get('ip_0016') + "/32 from VR4, VR6 redistribute " + lab_credentials.get('ip_0016') + "/32 to SP1.  "))
        self.step.genInfo((" SP1 has static route to reach " + lab_credentials.get('ip_0016') + "/32 next hop. So SP1 has " + lab_credentials.get('ip_0016') + "/32 in subnet table."))

    def test_ipv4_Multihop_40_VR6_Reach(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2_VR4()
        self.VR7_SP1_interf_40()

        self.step.genStep(" Clean up VR6 static routes. ")
        self.VRs_delete_static(0, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(0, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vra2g2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.tga1_eth1_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vr6static, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static2, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static3, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static4, ("255.255.255.255"))
        self.VRs_delete_static(0, self.static1, ("255.255.255.255"))

        self.step.genStep(" Clean up VR2 static routes. ")
        self.VRs_delete_static(1, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(1, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(1, self.vr2static, ("255.255.255.255"))
        self.VRs_delete_static(1, self.vr2static2, ("255.255.255.255"))
        self.VRs_delete_static(1, self.vr7lo0, ("255.255.255.255"))

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        self.config_SP1_mgmtRoute_to_VR6g5()

        self.step.genStep(" VR6 config static route to SP1 lan0. ")
        self.config_VR6_static_to_SP1_Lan0()

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 G5. ")
        self.config_VR6_SP1Lan0_ibgp()

        self.step.genStep(" Config ebgp between VR6 and VR4. ")
        self.config_VR4_ebgp_VR6()

        self.step.genStep(" Config static route in VR4 and redistribute to bgp. ")
        self.VR4_redisStatic_to_VR6()

        self.step.genStep(" Check VR6 has VR4 route. ")
        self.VR6_has_the_route(self.vr4static_32)

        self.step.genStep(" Config SP1 has static route to reach the VR4 route next hop. ")
        self.config_SP1_staticRoute_toReach_rouet_nexthop(self.vra4g5_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has VR4 route. ")
        self.SP1_has_THE_route(self.vr4static_32)

        self.step.genStep(" Delete SP1 static route to reach the VR4 route next hop. ")
        self.ospfc = ['no subnet %s nexthop %s' % (self.vra4g5_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(
            (" Check VR6 has NO VR4 route because SP1 doesn't have static route to reach " + lab_credentials.get('ip_0016') + "/32 nexthop. "))
        self.SP1_has_NO_THE_route(self.vr4static_32)

    def tearDown(self):
        self.cleanup_SP1_bgpConfig()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0014') + ' 255.255.255.255'), 'no interface lo0']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 1000', 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map 1114', 'no ip prefix-list 1114',
                ('no ip route %s 255.255.255.255') % self.vr4static, 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
