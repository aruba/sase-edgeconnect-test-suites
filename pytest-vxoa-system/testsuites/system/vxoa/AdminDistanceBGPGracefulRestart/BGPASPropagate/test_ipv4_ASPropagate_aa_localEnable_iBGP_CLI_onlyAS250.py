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
    pytest.mark.noanyasC,
    pytest.mark.firstAS,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common
]

class Test_ipv4_ASPropagate_aa_localEnable_iBGP_CLI_OnlyAS250(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" SP1 learns " + lab_credentials.get('ip_0017') + " from ebgp VR5 with no other as prepend, no community. SP1 subnet share SP2. Check SP1, SP2 " + lab_credentials.get('ip_0017') + " only AS 250.") )
        self.step.genInfo((" SP2 ibgp VR15. Check VR15 " + lab_credentials.get('ip_0017') + " only AS 250.") )
        



        
    def test_ipv4_ASPropagate_aa_localEnable_iBGP_CLI_OnlyAS250(self): 
        self.BuildOverlay()        
        
        
        self.NextHopSelf_VR5_ebgp_VR6_ibgp()
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp()
        
        
        self.ospfc=['bgp as-path-advertise enable']
        self.sp1.config_SP_OSPF(self.ospfc)            
        
        
        self.step.genStep(" Enable SP2 BGP AS Propagate.  ")
        nextstatus = self.get_ASPropagate_status_SP2()
        if nextstatus == "Disabled":
            self.ospfc=['bgp as-path-advertise enable']
            self.sp2.config_SP_OSPF(self.ospfc)    
            
            
        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
        self.VR5_redistribute_to_SP_250_NoOtherAS()            
            
            
        self.step.genStep(" SP1 enable subnet share. " )
        self.ospfc=['system auto-subnet bgp-redistribute enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        
        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP1_has_VR5_route()
        
        self.step.genStep((" Check SP1 does have AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
        self.check_SP1_has_250_ASpath_loop()        
        
        
        self.step.genStep(" Check SP2 has %s. " % self.static2_32)
        self.SP2_has_VR5_route()
        
        
        self.step.genStep((" Check SP2 does have 250 AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
        self.check_SP2_has_250_ASpath_loop()         
        
             
        self.step.genStep(" Check VR6 has %s with correct AS Path - no AS." % self.static2_32)
        self.check_VR6_recvd_250_ASPath_only()            
            
            
        self.ospfc=['no bgp as-path-advertise enable']
        self.sp1.config_SP_OSPF(self.ospfc)               
            

        self.step.genStep(" Check VR6 has %s with correct AS Path - no AS." % self.static2_32)
        self.check_VR6_recvd_250_ASPath_only()
            

    def tearDown(self):
        self.delete_Overlay()
        self.ospfc=['system auto-subnet bgp-redistribute disable', 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp neighbor %s' % self.vra6_g2, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)  
        
        
        self.ospfc=['system auto-subnet bgp-redistribute disable', 'no bgp as-path-advertise enable', 'no bgp neighbor %s ' % self.vrb15_g2, 'no bgp asn 200']
        self.sp2.config_SP_OSPF(self.ospfc)         
        
        
        self.ospfc=['no bgp neighbor %s' % self.vrb13_g2, 'no bgp neighbor %s ' % self.vrb15_g2, 'no bgp asn 200', 'bgp disable']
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


