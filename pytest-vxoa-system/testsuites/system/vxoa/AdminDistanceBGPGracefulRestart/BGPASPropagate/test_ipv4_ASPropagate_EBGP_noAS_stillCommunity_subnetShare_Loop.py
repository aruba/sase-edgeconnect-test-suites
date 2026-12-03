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
    pytest.mark.ebgpnoASSCommloop,
    pytest.mark.firstAS,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common
]

class Test_ipv4_ASPropagate_EBGP_noAS_stillCommunity_subnetShare_Loop(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" Loop. VR5 ebgp SP1, SP1 has " + lab_credentials.get('ip_0017') + " with as path prepend and community. SP2 EBGP VR13, SP2 as path propagate Enabled. VR13 has proper as path and community.") )
        self.step.genInfo((" Change VR5 " + lab_credentials.get('ip_0017') + " to only community no as path. Check VR13 " + lab_credentials.get('ip_0017') + " has community, only 200 250 as path. Check SP1, SP2 has correct AS and community.") )



        
    def test_ipv4_ASPropagate_EBGP_noAS_stillCommunity_subnetShare_Loop(self): 
        self.BuildOverlay()   

        self.NextHopSelf_VR5_ebgp_VR13_ebgp()
        
                
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR13 ibgp SP2 Lan1. ")
        self.config_VR13_SP2Lan1_ebgp()
        
        for self.x in range(2):
            self.step.genInfo(" ********************************** Loop Number : %s starts ***********************************" % self.x)
            self.step.genStep(" Enable SP2 BGP AS Propagate.  ")
            nextstatus = self.get_ASPropagate_status_SP2()
            if nextstatus == "Disabled":
                self.ospfc=['bgp as-path-advertise enable']
                self.sp2.config_SP_OSPF(self.ospfc)    
            
            
            self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
            self.VR5_redistribute_moreAndcommunity_to_SP_250()          


            self.step.genStep(" SP1 enable subnet share. " )
            self.ospfc=['system auto-subnet bgp-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)            
            
        
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP1_has_VR5_route()
        
        
            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + "/32 has 6 AS Path. "))
            self.check_SP1_has_six_ASpath_loop()
        
        
            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + "/32 has 6 community."))
            self.check_SP1_has_six_community_loop()
        

            self.step.genStep(" Check SP2 has %s. " % self.static2_32)
            self.SP2_has_VR5_route()

        
            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + "/32 has 6 AS Path. "))
            self.check_SP2_has_six_ASpath_loop()
        
        
            self.step.genStep((" Check SP2 " + lab_credentials.get('ip_0017') + "/32 has 6 community."))
            self.check_SP2_has_six_community_loop()  
        
        
            self.step.genStep((" Check VR13 does have 6 AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_VR13_recvd_six_ASPath()
        
        
            self.step.genStep((" Check VR13 does have 6 community with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_VR13_recvd_six_community()    



            ########################################################################################
            self.step.genInfo((" Delete VR5 AS PAth prepend, VR5 only redistribute community with " + lab_credentials.get('ip_0017') + "/32. "))
            self.change_VR5_noAS_onlyCommunity_forVR13()
        
        
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP1_has_VR5_route()        
        
            time.sleep(20)
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32 with only 250 in AS Path.  "))
            self.check_SP1_has_250_ASpath_loop()      
        

            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + "/32 has 6 community."))
            self.check_SP1_has_six_community_loop()


            self.step.genStep(" Check SP2 has %s. " % self.static2_32)
            self.SP2_has_VR5_route()

       
            self.step.genStep((" Check SP2 " + lab_credentials.get('ip_0017') + "/32 has 250 only in AS Path. "))
            self.check_SP2_has_250_ASpath_loop()
 

        
            self.step.genStep((" Check SP2 " + lab_credentials.get('ip_0017') + "/32 has 6 community."))
            self.check_SP2_has_six_community_loop()  
        
        
            self.step.genStep(" VR13 has 200 250 AS Path Prepend only. ")
            self.check_VR13_only_has_200_250_ASPath()

        
            self.step.genStep((" Check VR13 does have 6 community with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_VR13_recvd_six_community()      
                
                
            self.step.genInfo(" ********************************** Loop Number : %s ends ***********************************" % self.x)




    def tearDown(self):
        self.delete_Overlay()
        self.ospfc=['system auto-subnet bgp-redistribute disable', 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)  
        
        
        self.ospfc=['system auto-subnet bgp-redistribute disable', 'no bgp as-path-advertise enable', 'no bgp neighbor %s ' % self.vrb13_g2, 'no bgp asn 200', 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)         
        
               
        vrc4=['config t', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255'), ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255'), 'no router bgp 250', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
            
        vrc4=['config t', 'no route-map aspath1', 'no route-map new2', 'no route-map new3', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
        
        vrc4=['config t', 'no router bgp 200', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255'), ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255')]
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)
            
                
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


