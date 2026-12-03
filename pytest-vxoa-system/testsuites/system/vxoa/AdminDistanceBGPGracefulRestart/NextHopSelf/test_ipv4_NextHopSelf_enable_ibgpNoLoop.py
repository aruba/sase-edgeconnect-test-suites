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
    pytest.mark.ibgpNoLoop,
    pytest.mark.TCOne,
    pytest.mark.next_hop_self,
    pytest.mark.bgpnexthopself_common
]

class Test_ipv4_NextHopSelf_enable_ibgpNoLoop(SystemVxoaBGPNextHopSelf, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" VR4 ebgp SP1, SP1 learns " + lab_credentials.get('ip_0013') + "/32 from VR4. VR6 ibgp SP1, SP1 nexthop self is disabled, so VR6 " + lab_credentials.get('ip_0013') + "/32 nexthop is self.vra4_g2.") )
        self.step.genInfo(" VR2 and VR6 are connect, there is no looping between VR2 and VR6." )
        



        
    def test_ipv4_NextHopSelf_enable_ibgpNoLoop(self): 
        self.SP1_configStaticRoute_to_tga1Eth1()
        
        
        self.NextHopSelf_VR5_ebgp_VR6_VR2_ibgp()     
       
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp()  
        
        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp()
        
        
        self.step.genStep(" Config VR2 ibgp SP1 Lan0. ")
        self.config_VR2_SP1Lan0_ibgp()        
                
 
        self.step.genStep(" VR2 redistribute a route to SP1")  
        self.VR2_redistribute_to_SP1()
        
        
        self.step.genStep(" SP1 has VR2 route. ")
        self.SP1_has_VR2_route() 
  
        
        self.step.genStep(" Check SP1 BGP VR6 nexthop self Enable config. ")
        nextstatus = self.SP1_VR6_nexthopself_status()
        if nextstatus == "Disabled":
            self.ospfc=['bgp neighbor %s next-hop-self enable' % self.vra6_g2]
            self.sp1.config_SP_OSPF(self.ospfc)               
        

        
        self.step.genStep(" Check SP1 iBGP VR2 nexthop self Disable config. ")
        nextstatus = self.SP1_VR2_nexthopself_status()
        if nextstatus == "Disabled":
            self.ospfc=['bgp neighbor %s next-hop-self enable' % self.vra2_g2]
            self.sp1.config_SP_OSPF(self.ospfc)               
        
        
        
        self.step.genStep(" Check VR6 has no %s from SP1. SP1 is not advertising %s to other ibgp. " % (self.vr2_route, self.vr2_route))
        self.check_VR6_NOT_recvd_route()
        
        



       
       
    def tearDown(self):
        
        self.ospfc=['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)   
        
        self.ospfc=['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra4_g2, 'no bgp neighbor %s ' % self.vra2_g2, 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)   

       
        vrc4=['config t', 'no router bgp 250', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255')]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
        vrc5=['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
            

        vrc5=['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[2]['vr_sess'].execute(x)
            

        vrc5=['config t', ('no ip route %s 255.255.255.255 %s ') % (self.vr2_route, self.tga1_eth1), 'exit']
        for x in vrc5:
            self.vrs[2]['vr_sess'].execute(x)

            
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


