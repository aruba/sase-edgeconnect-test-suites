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
    pytest.mark.multiebgpibgp,
    pytest.mark.TCOne,
    pytest.mark.next_hop_self,
    pytest.mark.bgpnexthopself_common
]

class Test_ipv4_NextHopSelf_Multiebgp_ibgp(SystemVxoaBGPNextHopSelf, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" VR5, VR1, VR4 ebgp SP1. VR5 advertise " + lab_credentials.get('ip_0017') + "/32, VR1 advertise " + lab_credentials.get('ip_0023') + "/32, VR4 advertise " + lab_credentials.get('ip_0013') + "/32. ") )
        self.step.genInfo(" VR2, VR6 ibgp SP1. SP1 nexthop self VR6, so VR6 has all bgp routes nexthop are self.sp1_lan2." )
        self.step.genInfo(" VR2 has all bgp routes nexthop are original. ")
        

        
    def test_ipv4_NextHopSelf_Multiebgp_ibgp(self): 
        
        self.NextHopSelf_VR5_VR1_ebgp_VR6_ibgp()     
        
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_2()  
                
        
        self.step.genStep(" Config ebgp between VR4 and SP1 Lan1. ")
        self.config_VR1_SP1Wan0_ebgp()  
        
        
        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp_2()
        
        
        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0013') + "/32 to SP1. "))
        self.VR5_redistribute_to_SP()        

        self.step.genStep((" VR1 has static " + lab_credentials.get('ip_0023') + "/32 and redistribute " + lab_credentials.get('ip_0013') + "/32 to SP1. "))
        self.VR1_redistribute_to_SP()
               
        
        self.step.genStep(" Check SP1 BGP VR6 Enable nexthop self config. ")
        nextstatus = self.SP1_VR6_nexthopself_status()
        
        if nextstatus == 'Disabled':
            self.ospfc=['bgp neighbor %s next-hop-self enable' % self.vra6_g2]
            self.sp1.config_SP_OSPF(self.ospfc)         
        
        
        
        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP1_has_VR5_route()
 

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0023') + "/32. "))
        self.SP1_has_VR1_route()
 
        time.sleep(5)
             
        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0017') + "/32 from SP1, SP1 from VR5 ."))
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn1 = self.VR6_has_VR4_route_2()  
            self.total = len(self.rtn1)
            for x in range(self.total):
                self.long = len(self.rtn1[int(x)])
                self.step.genInfo("LONG: %s" % self.long)
                if self.long != 0:                     
                    if self.rtn1[int(x)]["Ip"] == self.static2_32:
                        self.step.genInfo(" Found %s in VR6 route table " % self.static2_32)
                        count = 100
                        break
                else:
                    pass
            count = count + 1
            
        if count != 101:
            self.step.genInfo(" VR6 route table does not have %s" % self.static2_32)        
            raise AssertionError(" VR6 route table does not have %s" % self.static2_32)   
        

        
        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0023') + "/32 from SP1, SP1 from VR1 ."))
        count = 0
        while count < 12:
            time.sleep(10)
            self.rtn2 = self.VR6_has_VR4_route_2()  
            self.total2 = len(self.rtn2)
            for x in range(1, self.total2):
                if self.rtn2[int(x)]["Ip"] == self.static3_32:
                    self.step.genInfo(" Found %s in VR6 route table " % self.static3_32)
                    count = 100
                    break
            count = count + 1
            
        if count != 101:
            self.step.genInfo(" VR6 route table does not have %s" % self.static3_32)        
            raise AssertionError(" VR6 route table does not have %s" % self.static3_32)  

            
        
        self.step.genStep((" Get VR6 " + lab_credentials.get('ip_0017') + "/32 next hop ip adress, nexthop should be %s. ") % self.sp1_lan2) 
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)        
            self.nexthop = self.VR6_has_VR5_route_nexthop_ip()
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



        self.step.genStep((" Get VR6 " + lab_credentials.get('ip_0023') + "/32 next hop ip adress, nexthop should be %s. ") % self.sp1_lan2) 
        self.cnt = 0
        while self.cnt < 12:
            time.sleep(10)        
            self.nexthop = self.VR6_has_VR1_route_nexthop_ip()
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
        
        self.ospfc=['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp neighbor %s ' % self.vra1_g3, 'no bgp neighbor %s ' % self.vra4_g2, 'no bgp neighbor %s ' % self.vra2_g2, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)   

       
        vrc4=['config t', 'no router bgp 520', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255')]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
        vrc5=['config t', 'no router bgp 320', ('no ip route ' + lab_credentials.get('ip_0023') + ' 255.255.255.255')]
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        
        vrc5=['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[2]['vr_sess'].execute(x)
        
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


