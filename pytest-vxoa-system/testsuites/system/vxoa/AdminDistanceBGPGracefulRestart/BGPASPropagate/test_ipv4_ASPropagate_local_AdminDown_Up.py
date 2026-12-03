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
    pytest.mark.aslocaladminDownUP1,
    pytest.mark.secondAS,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common
]

class Test_ipv4_ASPropagate_Local_AdminDown_Up(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" Sp1 ebgp VR5 and learns " + lab_credentials.get('ip_0017') + " with some AS. SP1 ibgp VR6. Check VR6 receives " + lab_credentials.get('ip_0017') + " with correct AS. SP1 bgp disable. ") )
        self.step.genInfo((" SP2 and VR6 do not have 1.1.1.5. SP1 bgp enable, SP1 and VR6 has " + lab_credentials.get('ip_0017') + " with correct AS.") )
        



        
    def test_ipv4_ASPropagate_Local_AdminDown_Up(self): 
        self.BuildOverlay()        
        
        self.NextHopSelf_VR5_ebgp_VR6_ibgp()
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp()
        
        self.step.genStep(" Enable SP1 BGP AS Propagate.  ")
        nextstatus = self.get_ASPropagate_status()
        if nextstatus == "Disabled":
            self.ospfc=['bgp as-path-advertise enable']
            self.sp1.config_SP_OSPF(self.ospfc)               
        
            
        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
        self.VR5_redistribute_to_SP_250()


        self.step.genStep(" SP1 enable subnet share. " )
        self.ospfc=['system auto-subnet bgp-redistribute enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        
        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP1_has_VR5_route()
                
        self.step.genStep((" Check SP1 has AS Path with " + lab_credentials.get('ip_0017') + "/32. ")) 
        self.check_SP1_has_ASpath() 
         
         
        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0017') + "/32 with correct AS Path ."))        
        self.check_VR6_recvd_ASPath_1()  
        
       
        self.step.genStep(" Admin Down SP1 BGP. " )
        self.ospfc=['bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)         

        
        self.check_VR6_NOT_recvd_route()
        
        
        self.step.genStep(" Admin Up SP1 BGP. " )
        self.ospfc=['bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)         
        
        
        time.sleep(10)
        
        self.step.genStep(" After admin up, check SP1 bgp established. " )
        self.step.genStep("Verify SP1 Wan2, VRA5 eBGP is established ")     
        bgpup=self.sp1.ChkBGPState(self.vra5_g3)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Wan2 ebgp with VRA5 is UP.')
        else:
            self.step.genInfo('== SP1 Wan2 ebgp with VRA5 is NOT up. ==')
            assert_equal(bgpup, '1')                            
        
        
        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0017') + "/32 with correct AS Path ."))        
        self.check_VR6_recvd_ASPath_1()  
 

        self.step.genStep((" Check SP2 has " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP2_has_VR5_route() 
 
        
        self.step.genStep((" Check SP2 has AS Path with " + lab_credentials.get('ip_0017') + "/32. ")) 
        self.check_SP2_has_ASpath_loop()         
        

        

    def tearDown(self):
        self.delete_Overlay()
        self.ospfc=['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp neighbor %s' % self.vra6_g2, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)  
        
        
        vrc4=['config t', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255'), ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255'), 'no router bgp 250']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
        
            
        vrc5=['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


