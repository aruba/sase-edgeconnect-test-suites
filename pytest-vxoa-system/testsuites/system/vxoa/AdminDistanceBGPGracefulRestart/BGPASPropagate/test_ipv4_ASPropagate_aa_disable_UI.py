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
    pytest.mark.aslocalDisableUI,
    pytest.mark.firstAS,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common
]

class Test_ipv4_ASPropagate_aa_Local_Disable_UI(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" VR5 ebgp SP1. SP1 learns " + lab_credentials.get('ip_0017') + "/32 from VR5. SP1 aS Path Propagate Disabled use UI. Check VR6 ibgp SP1 has " + lab_credentials.get('ip_0017') + " with correct AS.") )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        



        
    def test_ipv4_ASPropagate_Local_Disable_UI(self): 
               
        
        self.NextHopSelf_VR5_ebgp_VR6_ibgp()
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR6 ibgp SP1 Lan2. ")
        self.config_VR6_SP1Lan2_ibgp() 
        
        data1 = {
            "graceful_restart_en": "false",
            "asn": 120,
            "enable": "true",
            "max_restart_time": 120,
            "stale_path_time": 150,
            "rtr_id": (lab_credentials.get('ip_1390')),
            "remote_as_path_advertise": "false"
        }
               
        #val10 = applianceGet(RestURL.BGP_CONFIG, other_app='yes')
        #self.step.genInfo(json.dumps(val10, indent=4))
        
        val2 = appliancePost(RestURL.BGP_CONFIG, data1)
        self.step.genInfo(val2)
        
        val10 = applianceGet(RestURL.BGP_CONFIG)
        self.step.genInfo(json.dumps(val10, indent=4))
        
        if val10["remote_as_path_advertise"] == False:
            self.step.genInfo(" SP1 AS Path Propogate is Enabled. ")
        else:
            self.step.genInfo(" Can not enable SP1 AS Path Propagate. ")
            raise AssertionError(" Can not enable SP1 AS Path Propagate. ")
        
        
        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
        self.VR5_redistribute_to_SP_250()
        
        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP1_has_VR5_route()
        
        
        self.step.genStep((" Check SP1 has AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
        self.check_SP1_has_ASpath()
                
         
        self.step.genStep((" Check VR6 has " + lab_credentials.get('ip_0017') + "/32 with correct AS Path ."))        
        self.check_VR6_recvd_ASPath_1() 
       

      
                
     

    def tearDown(self):
        self.ospfc=['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)  
        
        
        vrc4=['config t', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255'), ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255'), 'no router bgp 250']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
        

        vrc4=['config t', 'no route-map aspath1', 'no route-map new1', 'no router-map new2', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
            
        vrc5=['config t', 'no router bgp 120']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()

