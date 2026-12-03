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
    pytest.mark.rmtlocalhasnoOne,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common,
    pytest.mark.forthAS,
    pytest.mark.Test_ipv4_ASPropagate_RmtLocal_hasASPath_noASPath_checkLocal_Loop
]

class Test_ipv4_ASPropagate_RmtLocal_hasASPath_noASPath_checkLocal_Loop(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" Loop. SP1 learns " + lab_credentials.get('ip_0017') + " from ebgp VR5 with some AS Path. SP1 subnet share with SP2. SP2 has " + lab_credentials.get('ip_0017') + " with some AS PAth.") )
        self.step.genInfo((" SP2 ibgp with VR6. VR6 " + lab_credentials.get('ip_0017') + " has correct as path. Change VR5 with no other as prepend and no community. SP1, SP2, VR6 have correct update.") )
        
        



        
    def test_ipv4_ASPropagate_RmtLocal_hasASPath_noASPath_checkLocal_Loop(self): 
        self.NextHopSelf_VR5_ebgp_VR6_ibgp()
        
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp()
        
        for cnt in range(3):
            self.step.genInfo(" ****************************** Loop Number: %s starts ******************************** " % cnt)
            self.step.genStep(" Enable SP1 BGP AS Propagate.  ")
            self.ospfc=['bgp as-path-advertise enable']
            self.sp1.config_SP_OSPF(self.ospfc)   

                       
            self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
            self.VR5_redistribute_to_SP_250()
        
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP1_has_VR5_route()
        
        
            self.step.genStep((" Check SP1 does have AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_SP1_has_ASpath_loop()
                
         
            self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0017') + "/32 with correct AS Path ."))        
            self.check_VR6_recvd_ASPath_1()  
        
        
            self.step.genStep(" Delete VR5 redistribute with AS Path. " )
            self.vrc1=['config t', 'router bgp 250', 'no redistribute static', 'no neighbor %s route-map aspath1 out' % self.sp1_wan2, 'redistribute static']
            for x in self.vrc1:
                self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)     

            time.sleep(20)
            self.step.genStep(" Check SP1 has route from VR5.")
            self.SP1_has_VR5_route()      
        
        
            self.step.genStep(" Check SP1 has route from VR5 with no AS Path.")
            self.check_SP1_has_NO_ASpath_loop()
        
            self.step.genStep(" Check VR6 has route with no AS PATh 1,2,3,4,5. ")
            self.check_VR6_NOT_recvd_ASPath()
        
            self.step.genStep(" Check VR6 has route with AS path 250 only. ")
            self.check_VR6_has_250_ASPath()
            
            self.step.genInfo(" ****************************** Loop Number: %s ends ******************************** " % cnt)

            

        


    def tearDown(self):
        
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


