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
    pytest.mark.willpickshortest,
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common,
    pytest.mark.one1
]

class Test_ipv4_ASPropagate_pick_shortest(SystemVxoaBGPASPropagate, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" VR4 ebgp SP1, SP1 learns " + lab_credentials.get('ip_0013') + "/32 from VR4. VR6 ibgp SP1, SP1 nexthop self is disabled, so VR6 " + lab_credentials.get('ip_0013') + "/32 nexthop is self.vra4_g2.") )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        



        
    def test_ipv4_ASPropagate_pick_shortest(self): 
        
        self.BuildOverlay()        
        self.NextHopSelf_VR5_ebgp_VR15_VR8_ebgp()
        
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR15 ebgp SP2 Lan2. ")
        self.config_VR15_SP2Lan2_ebgp_asn120()
        
        self.step.genStep(" Config VR8 ebgp SP1 Lan2.")
        self.config_VR8_SP1Lan2_ebgp()
        
               
       
        self.step.genStep(" SP1 enable subnet share. " )
        self.ospfc=['system auto-subnet bgp-redistribute enable']
        self.sp1.config_SP_OSPF(self.ospfc)

       
        self.step.genStep(" Enable SP1 BGP AS Propagate.  ")
        nextstatus = self.get_ASPropagate_status()           
        if nextstatus == "Enabled":
            self.ospfc=['no bgp as-path-advertise enable']
            self.sp1.config_SP_OSPF(self.ospfc)   

        self.step.genStep(" Enable SP2 BGP AS Propagate.  ")      
        self.ospfc=['bgp as-path-advertise enable']
        self.sp2.config_SP_OSPF(self.ospfc)   

       
        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
        self.VR5_redistribute_to_SP_250()
        
        
        self.step.genStep((" VR8 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR8 ASN 3000."))
        self.VR8_redistribute_to_SP_3000()        
        
        
        self.step.genStep((" Collect SP1 has " + lab_credentials.get('ip_0017') + "/32 from 2 sources. "))
        self.d1=[]
        for x in range(10):
            time.sleep(10)
            if len(self.d1) == 0:
                self.r10 = self.spsessions[0].execute('show subnet')
                self.r11 = self.r10.split('\n')
                self.step.genInfo(json.dumps(self.r11, indent=4))                
                for x in self.r11:
                    self.ma10 = re.search((lab_credentials.get('ip_0017') + r'/32'), x)   
                    if self.ma10 != None:
                        self.d1.append(x)
            else:
                break
                    
        if len(self.d1) == 0:
            self.step.genInfo((" There is No " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. "))
            raise AssertionError((" There is No " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. "))
        elif len(self.d1) == 1:
            self.step.genInfo((" There is One " + lab_credentials.get('ip_0017') + "/32, it is correct. Will check the source in next step. "))
        else:
            self.step.genInfo((" There is more than one " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. It is wrong."))
            raise AssertionError((" There is more than one " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. It is wrong."))            
            
        self.step.genInfo(json.dumps(self.d1, indent=4))    
        
        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0017') + " source is %s and AS Path is 3000, not the long one 250 1 2 3 4 5, but the shortest AS Path is the best route. "))
        for x in self.d1:
            self.m1 = ((lab_credentials.get('ip_0017') + r'/32'),x)
            self.m2 = (r'%s' % self.vra8_g2, x)
            self.m3 = (r'3000', x)
            if self.m1 != None and self.m2 != None and self.m3 != None:
                self.step.genInfo((" SP1 has correct " + lab_credentials.get('ip_0017') + ", picks the shortest AS Path. ") )
            else:
                self.step.genInfo((" SP1 does not have correct " + lab_credentials.get('ip_0017') + ", SP1 does not pick the shortest as path. ") )
                raise AssertionError((" SP1 does not have correct " + lab_credentials.get('ip_0017') + ", SP1 does not pick the shortest as path. ") )
          
          
        self.step.genStep((" Check SP2 has " + lab_credentials.get('ip_0017') + " and AS Path is 3000"))
        
        self.d1=[]
        for x in range(10):
            time.sleep(10)
            if len(self.d1) == 0:
                self.r10 = self.spsessions[1].execute('show subnet')
                self.r11 = self.r10.split('\n')
                self.step.genInfo(json.dumps(self.r11, indent=4))           
                for x in self.r11:
                    self.ma10 = re.search((lab_credentials.get('ip_0017') + r'/32'), x)   
                    if self.ma10 != None:
                        self.d1.append(x)   
                        
        if len(self.d1) == 0:
            self.step.genInfo((" There is No " + lab_credentials.get('ip_0017') + "/32 in SP2 show subnet. "))
            raise AssertionError((" There is No " + lab_credentials.get('ip_0017') + "/32 in SP2 show subnet. "))
        elif len(self.d1) == 1:
            self.step.genInfo((" There is One " + lab_credentials.get('ip_0017') + "/32, it is correct. Will check the source in next step. "))
        else:
            self.step.genInfo((" There is more than one " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. It is wrong."))
            raise AssertionError((" There is more than one " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. It is wrong.")) 
                
        self.step.genInfo(json.dumps(self.d1, indent=4))
        self.step.genStep((" Check SP2 " + lab_credentials.get('ip_0017') + " source is %s and AS Path is 3000. "))
        for x in self.d1:
            self.m1 = ((lab_credentials.get('ip_0017') + r'/32'),x)
            self.m2 = (r'LRN_SPS', x)
            self.m3 = (r'3000', x)
            if self.m1 != None and self.m2 != None and self.m3 != None:
                self.step.genInfo((" SP2 has correct " + lab_credentials.get('ip_0017') + " learns from SP1. ") )
            else:
                self.step.genInfo((" SP2 does not have correct " + lab_credentials.get('ip_0017') + ", SP2 does not pick the shortest as path. ") )
                raise AssertionError((" SP2 does not have correct " + lab_credentials.get('ip_0017') + ", SP2 does not pick the shortest as path. ") )        

           

    def tearDown(self):
        self.delete_Overlay()
        self.ospfc=['no bgp neighbor %s ' % self.vra8_g2, 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)  
        
        self.ospfc=['no bgp neighbor %s ' % self.vrb15_g2, 'no bgp asn 120', 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)  
        
        vrc4=['config t', ('no ip route ' + lab_credentials.get('ip_0017') + ' 255.255.255.255'), ('no ip route ' + lab_credentials.get('ip_0013') + ' 255.255.255.255'), 'no router bgp 250']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
        
            
        vrc5=['config t', 'no router bgp 2000']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        vrc8=['config t', 'no router bgp 3000', 'exit']
        for x in vrc8:
            self.vrs[2]['vr_sess'].execute(x) 

 
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


