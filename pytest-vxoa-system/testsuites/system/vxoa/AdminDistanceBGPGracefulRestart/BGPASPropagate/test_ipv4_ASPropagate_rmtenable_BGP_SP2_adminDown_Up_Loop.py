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
    pytest.mark.asAdmindownSP2UPLoop,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common,
    pytest.mark.thirdAS
]

class Test_ipv4_ASPropagate_enable_BGP_SP2_adminDown_Up_Loop(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" Loop. VR5 ebgp SP1 and redistribute " + lab_credentials.get('ip_0017') + "/32 with AS Path prepend. VR15 ibgp SP2, SP2 AS PAth propagate enable, check VR15 has proper AS path..") )
        self.step.genInfo(" Admin down SP2 bgp. SP2 and VR15 do not have 1.1.1.5. Admin up SP2 bgp. SP2 and VR15 have 1.1.1.5." )



        
    def test_ipv4_ASPropagate_enable_BGP_SP2_adminDown_Up_Loop(self): 
        self.BuildOverlay()       
        self.NextHopSelf_VR5_ebgp_VR15_ibgp()
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  

        self.step.genStep(" SP1 enable bgp auto subnet share. ")
        self.out1 = self.spsessions[0].execute('system auto-subnet bgp-redistribute enable')
        
        self.step.genStep(" Config VR15 ibgp SP2 Lan2. ")
        self.config_VR15_SP2Lan2_ibgp()
        
        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
        self.VR5_redistribute_to_SP_250()        
        
        
        for self.x in range(3):
            self.step.genInfo(" ********************************** Loop Number : %s starts ***********************************" % self.x)
            self.ospfc=['bgp as-path-advertise enable']
            self.sp2.config_SP_OSPF(self.ospfc)               
        

            self.ospfc=['system auto-subnet bgp-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)  
                
 
            self.step.genStep(" SP1 enable subnet share. " )
            self.out1 = self.spsessions[0].execute('system auto-subnet bgp-redistribute enable')
            self.ospfc=['system auto-subnet bgp-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)

        
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP1_has_VR5_route()
                
            self.step.genStep((" Check SP1 has AS Path with " + lab_credentials.get('ip_0017') + "/32. ")) 
            self.check_SP1_has_ASpath_loop() 
         
      
            self.step.genStep((" Check SP2 has " + lab_credentials.get('ip_0017') + "/32 with correct AS Path ."))        
            self.SP2_has_VR5_route() 
        
        
            self.step.genStep((" Check SP2 does have AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_SP2_has_ASpath_loop()         
       
       
            self.step.genStep(" Check VR15 has %s with correct AS Path." % self.static2_32)
            self.check_VR15_recvd_ASPath()             
              
       
            self.step.genStep(" Admin down SP2 BGP. " )
            self.ospfc=['bgp disable']
            self.sp2.config_SP_OSPF(self.ospfc)  
        
        
            self.step.genStep((" SP2 does have " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP2_has_VR5_route()
        
        
            self.step.genStep((" VR15 does not have " + lab_credentials.get('ip_0017') + "/32 any more. "))
            self.check_VR15_NOT_recvd_route()
        
        
            self.step.genStep(" Admin up SP2 BGP. " )
            self.ospfc=['bgp enable']
            self.sp2.config_SP_OSPF(self.ospfc)   

            time.sleep(10)

            self.step.genStep("Verify SP2 Lan2, VRB15 iBGP is established ")     
            bgpup=self.sp2.ChkBGPState(self.vrb15_g2)
            if bgpup == 1:
                self.step.genInfo(' == SP2 Lan2 ibgp with VRB15 is UP.')
            else:
                self.step.genInfo('== SP2 Lan2 ibgp with VRB15 is NOT up. ==')
                assert_equal(bgpup, '1')                     


            self.step.genStep((" Check SP2 does have AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_SP2_has_ASpath_loop()         
       
       
            self.step.genStep(" Check VR15 has %s with correct AS Path." % self.static2_32)
            self.check_VR15_recvd_ASPath()       
            
            self.step.genInfo(" ********************************** Loop Number : %s ends ***********************************" % self.x)

    def tearDown(self):
        self.delete_Overlay()
        self.ospfc=['system auto-subnet bgp-redistribute disable', 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)  
        
        
        self.ospfc=['system auto-subnet bgp-redistribute disable', 'no bgp as-path-advertise enable', 'no bgp neighbor %s ' % self.vrb15_g2, 'no bgp asn 200', 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)         
        
               
        vrc4=['config t', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255'), ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255'), 'no router bgp 250']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
        
        vrc4=['config t', 'no router bgp 200', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255'), ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255')]
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)
            
                
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


