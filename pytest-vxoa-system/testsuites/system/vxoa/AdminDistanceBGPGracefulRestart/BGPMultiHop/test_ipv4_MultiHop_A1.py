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
    pytest.mark.test_ipv4_Multihop_30_VR6_redisStatic_Reach,
    pytest.mark.skip()
]
class Test_ipv4_Multihop_30_VR6_redisStatic_Reach(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 skips VR2 to have ibgp with VR6, VR6 redistribute " + lab_credentials.get('ip_0018') + "/32 to SP1. SP1 has mgmt route to VR6_G5 in order to have ibgp peer up. VR6 has static route to reach SP1_lan0.  "))
        self.step.genInfo(
            (" SP1 has static route to " + lab_credentials.get('ip_0018') + "/32 next hop. SP1 has VR6 routes in subnet table because it has static route to reach " + lab_credentials.get('ip_0018') + "/32 next hop."))

    def test_ipv4_Multihop_30_VR6_redisStatic_Reach(self):

        # self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        # self.cleanup_SP1_bgpConfig()
        # self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2()
        '''        
        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        self.config_SP1_mgmtRoute_to_VR6g5()
        
        self.step.genStep(" VR6 config static route to SP1 lan0. ")
        self.config_VR6_static_to_SP1_Lan0()
       
        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 G5. " )
        self.config_VR6_SP1Lan0_ibgp()
        
        self.step.genStep(" Config static route in VR6 and redistribute to bgp. ")
        self.VR6_redisStatic_to_SP1()
        '''

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop. ")
        self.config_SP1_staticRoute_toReach_rouet_nexthop(self.tga3Eth1_with_32, self.vra2_g2)

        '''
        self.step.genStep(" Check SP1 has VR6 route. ")
        self.SP1_has_THE_route(self.vr6static_32)
        

        self.step.genStep(" Check SP1 has <redacted-ip>/32 and status is UP. ")
        self.Remote_route_UP_in_SP1(self.vr6static_32)
        
        self.step.genStep(" Check SP1 <redacted-ip>/32 has correct next hop resolved. ")
        self.Remote_route_nextHop_status_in_SP1(self.vr6static_32, self.vra2_g2)        
        '''

    def AAtearDown(self):
        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.cleanup_SP1_static_routes()

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0018') + ' 255.255.255.255'), 'no interface lo0',
                'no route-map 1116', 'no ip prefix-list 1116', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.0 %s') % (self.lan0_zero, self.vra2_g4), 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
