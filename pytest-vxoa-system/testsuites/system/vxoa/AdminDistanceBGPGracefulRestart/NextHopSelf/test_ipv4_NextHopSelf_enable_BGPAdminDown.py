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
    pytest.mark.nexthopAdmin,
    pytest.mark.TCOne,
    pytest.mark.next_hop_self,
    pytest.mark.bgpnexthopself_common
]

class Test_ipv4_NextHopSelf_enable_BGPAdminDown(SystemVxoaBGPNextHopSelf, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" VR4 ebgp SP1, SP1 learns " + lab_credentials.get('ip_0013') + "/32 from VR4. VR6 ibgp SP1, SP1 nexthop self is disabled, so VR6 " + lab_credentials.get('ip_0013') + "/32 nexthop is self.vra4_g2.") )
        self.step.genInfo(" Admin down bgp , admin up bgp, next hop self config is still there." )
        



        
    def test_ipv4_NextHopSelf_enable_BGPAdminDown(self): 
        
        self.NextHopSelf_VR4_ebgp_VR6_VR7_ibgp()     
        
        self.step.genStep(" Config ebgp between VR4 and SP1 Lan1. ")
        self.config_VR4_SP1Lan1_ebgp()  
        
        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp()
        
        self.step.genStep(" Check SP1 BGP VR6 nexthop self Enable config. ")
        nextstatus = self.SP1_VR6_nexthopself_status()
        if nextstatus == "Disabled":
            self.ospfc=['bgp neighbor %s next-hop-self enable' % self.vra6_g2]
            self.sp1.config_SP_OSPF(self.ospfc)               
        
        self.step.genStep((" VR4 has static " + lab_credentials.get('ip_0013') + "/32 and redistribute " + lab_credentials.get('ip_0013') + "/32 to SP1. "))
        self.VR4_redistribute_to_SP()
 
        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0013') + "/32. "))
        self.SP1_has_VR4_route()
 
        
        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0013') + "/32 from SP1, SP1 from VR4 ."))
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn1 = self.VR6_has_VR4_route()  
            self.total = len(self.rtn1)
            for x in range(self.total):
                self.long = len(self.rtn1[int(x)])
                self.step.genInfo("LONG: %s" % self.long)
                if self.long != 0:                                 
                    if self.rtn1[int(x)]["Ip"] == self.static1_32:
                        self.step.genInfo(" Found %s in VR6 route table " % self.static1_32)
                        count = 100
                        break
                else:
                    pass
            count = count + 1
            
        if count != 101:
            self.step.genInfo(" VR6 route table does not have %s" % self.static1_32)        
            raise AssertionError(" VR6 route table does not have %s" % self.static1_32)     
        
        self.step.genStep((" Get VR6 " + lab_credentials.get('ip_0013') + "/32 next hop ip adress . ")) 
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)
            self.nexthop = self.VR6_has_VR4_route_nexthop_ip()
            if self.nexthop != self.sp1_lan2:
                self.cnt = self.cnt+1
            else:
                self.cnt = 100
                  
        self.step.genInfo(" =================================== ")        
        self.step.genInfo("self.sp1_lan2 : %s " % self.sp1_lan2)   
        self.step.genInfo("self.nexthop : %s " % self.nexthop)        
        if self.nexthop == self.sp1_lan2:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0013') + " nexthop is %s correct.") % self.sp1_lan2 )
        else:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0013') + " nexthop should be %s ") % self.sp1_lan2 )   
            raise AssertionError((" nexthop self is Disabled, " + lab_credentials.get('ip_0013') + " nexthop should be %s ") % self.sp1_lan2 )            
        

        self.step.genStep(" SP1 bgp admin down on VR6. ") 
        self.ospfc1=['bgp neighbor %s disable' % self.vra6_g2 ]
        self.sp1.config_SP_OSPF(self.ospfc1)          
        time.sleep(3)
        
        
        self.step.genStep(" SP1 bgp admin up on VR6. ") 
        self.ospfc1=['bgp neighbor %s enable' % self.vra6_g2 ]
        self.sp1.config_SP_OSPF(self.ospfc1)          
        time.sleep(4)


        nextstatus = self.SP1_VR6_nexthopself_status()
        if nextstatus == "Disabled":
            self.ospfc=['bgp neighbor %s next-hop-self enable' % self.vra6_g2]
            self.sp1.config_SP_OSPF(self.ospfc)             
        
       
        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0013') + "/32 from SP1, SP1 from VR4 ."))
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn1 = self.VR6_has_VR4_route()  
            self.total = len(self.rtn1)
            for x in range(self.total):
                self.long = len(self.rtn1[int(x)])
                self.step.genInfo("LONG: %s" % self.long)
                if self.long != 0:                                 
                    if self.rtn1[int(x)]["Ip"] == self.static1_32:
                        self.step.genInfo(" Found %s in VR6 route table " % self.static1_32)
                        count = 100
                        break
                else:
                    pass
            count = count + 1
            
        if count != 101:
            self.step.genInfo(" VR6 route table does not have %s" % self.static1_32)        
            raise AssertionError(" VR6 route table does not have %s" % self.static1_32)     
        
        self.step.genStep((" Get VR6 " + lab_credentials.get('ip_0013') + "/32 next hop ip adress . ")) 
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)
            self.nexthop = self.VR6_has_VR4_route_nexthop_ip()
            if self.nexthop != self.sp1_lan2:
                self.cnt = self.cnt+1
            else:
                self.cnt = 100
                  
        self.step.genInfo(" =================================== ")        
        self.step.genInfo("self.sp1_lan2 : %s " % self.sp1_lan2)   
        self.step.genInfo("self.nexthop : %s " % self.nexthop)        
        if self.nexthop == self.sp1_lan2:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0013') + " nexthop is %s correct.") % self.sp1_lan2 )
        else:
            self.step.genInfo((" nexthop self is Disabled, " + lab_credentials.get('ip_0013') + " nexthop should be %s ") % self.sp1_lan2 )   
            raise AssertionError((" nexthop self is Disabled, " + lab_credentials.get('ip_0013') + " nexthop should be %s ") % self.sp1_lan2 )     


       

    def tearDown(self):
        
        self.ospfc=['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra4_g2, 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp neighbor %s' % self.vra2_g2, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)   

       
        vrc4=['config t', 'no router bgp 250', ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255')]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
        vrc5=['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


