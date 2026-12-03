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
    pytest.mark.noASStillCommloop,
    pytest.mark.firstAS,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common
]

class Test_ipv4_ASPropagate_iBGP_noAS_stillCommunity_subnetShare_Loop(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" Loop. SP2 as path propagate is enabled. VR5 redistribute " + lab_credentials.get('ip_0017') + " with as path prepend and community to SP1. SP1 subshare to SP2. SP2 ibgp with VR15.") )
        self.step.genInfo((" Check VR15 has " + lab_credentials.get('ip_0017') + " with as path and community. Change VR5 only has community, no as path prepend. Check SP1, SP2 has correct AS and community.") )
        self.step.genInfo((" Check VR15 " + lab_credentials.get('ip_0017') + " has community only, no as path prepend."))



        
    def test_ipv4_ASPropagate_iBGP_noAS_stillCommunity_subnetShare_Loop(self): 
        self.BuildOverlay()       
        self.NextHopSelf_VR5_ebgp_VR15_ibgp()
        
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR15 ibgp SP2 Lan2. ")
        self.config_VR15_SP2Lan2_ibgp()
        
        
        for self.x in range(2):
            self.step.genInfo(" ********************************** Loop Number : %s starts ***********************************" % self.x)
            self.step.genStep(" ENABLE SP2 BGP AS Propagate.  ")
            nextstatus = self.get_ASPropagate_status_SP2()            
            if nextstatus == "Disabled":
                self.ospfc=['bgp as-path-advertise enable']
                self.sp2.config_SP_OSPF(self.ospfc)   


            self.ospfc=['bgp as-path-advertise enable']
            self.sp1.config_SP_OSPF(self.ospfc)                  
                
                               
            self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
            self.VR5_redistribute_10ASPath_10Community_to_SP_250()          
            
            
            self.step.genStep(" SP1 enable subnet share. " )
            self.ospfc=['system auto-subnet bgp-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)

        
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP1_has_VR5_route()
        
        
            self.step.genStep((" Check SP1 does have AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_SP1_has_10_ASpath_loop()
        
        
            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + "/32 has 10 community."))
            self.check_SP1_has_10_community_loop()       


            self.step.genStep(" Check SP2 has %s. " % self.static2_32)
            self.SP2_has_VR5_route()

        
            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + "/32 has 10 AS Path. "))
            self.check_SP2_has_10_ASpath_loop()
        
        
            self.step.genStep((" Check SP2 " + lab_credentials.get('ip_0017') + "/32 has 10 community."))
            self.check_SP2_has_10_community_loop()

        
            self.step.genStep(" Check VR15 has AS path because SP2 as path propagate enabled.")
            self.check_VR15_recvd_10_ASPath()
        
        
        
            self.step.genStep((" Check VR15 does have 10 community with " + lab_credentials.get('ip_0017') + "/32. "))
            self.check_VR15_recvd_10_community()
        
        
        
            ##########################################################################
            self.step.genStep(" Change VR5 Not have ASPAth prepend, only has community with bgp routes. ")
            self.change_VR5_noAS_onlyCommunity()
        
        
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP1_has_VR5_route()        
        
            time.sleep(30)
            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32 with no AS PAth.  "))
            self.check_SP1_has_NO_ASpath_loop()
        
           
            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + "/32 has 10 community."))
            self.check_SP1_has_10_community_loop()        
       
        
            self.step.genStep((" Check SP2 has " + lab_credentials.get('ip_0017') + "/32. "))
            self.SP2_has_VR5_route()             
        
               
            self.step.genStep(" Check SP2 has 250 in AS PAth only.")
            self.check_SP2_has_250_ASpath_loop()


            self.step.genStep((" Check SP2 " + lab_credentials.get('ip_0017') + "/32 has 10 community."))
            self.check_SP2_has_10_community_loop
       

            self.step.genStep((" Check VR15 " + lab_credentials.get('ip_0017') + "/32 has no AS PAth. "))
            self.check_VR15_NOT_recvd_ASPath()
        
        
            self.step.genStep((" Check VR15 " + lab_credentials.get('ip_0017') + "/32 has no AS 200. "))
            self.check_VR15_has_No_200_ASPath()
       
        
            self.step.genStep((" Check VR15 " + lab_credentials.get('ip_0017') + "/32 has 10 community."))
            self.check_VR15_recvd_10_community
               
     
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


