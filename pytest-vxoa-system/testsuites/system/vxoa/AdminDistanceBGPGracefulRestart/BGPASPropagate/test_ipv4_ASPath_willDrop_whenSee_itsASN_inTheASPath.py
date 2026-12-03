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
    pytest.mark.as_path_propagate,
    pytest.mark.aspathpropagate_common,
    pytest.mark.test_ipv4_ASPropagate_willDrop_whenSee_itsASN_inTheASPath
]

class Test_ipv4_ASPropagate_willDrop_whenSee_itsASN_inTheASPath(SystemVxoaBGPASPropagate, TestCase):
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
        



        
    def test_ipv4_ASPropagate_willDrop_whenSee_itsASN_inTheASPath(self): 
        
        self.BuildOverlay()        
        self.NextHopSelf_VR5_ebgp_VR15_VR8_ebgp()
        
           
        self.step.genStep(" Config ebgp between VR5 and SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp_250()  
        
        self.step.genStep(" Config VR15 ebgp SP2 Lan2. ")
        self.config_VR15_SP2Lan2_ebgp_asn120()
        
        self.step.genStep(" Config VR8 ebgp SP1 Lan2.")
        self.config_VR8_SP1Lan2_ebgp()
        
        
        self.step.genStep(" Config ebgp between VR15 and VR8.")
        self.config_VR15_VR8_ebgp()
        
        self.step.genStep((" Config VR8 route map to block learning " + lab_credentials.get('ip_0017') + "/32 from SP1. "))
        self.config_VR8_block1115_from_SP1()
        
        self.step.genStep(" SP1 disable bgp neighbor VR8 and enable VR8. ")
        self.ospfc=['bgp neighbor %s next-hop-self disable' % self.vra8_g2]
        self.sp1.config_SP_OSPF(self.ospfc)            
        time.sleep(5)
        self.ospfc=['bgp neighbor %s next-hop-self enable' % self.vra8_g2]
        self.sp1.config_SP_OSPF(self.ospfc)            
        time.sleep(5)
        
        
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


        self.step.genStep("Verify SP1 Lan2, VRa8 eBGP is established after SP1 admin down/ up on this VR8 neighbor peer. ")     
        bgpup=self.sp1.ChkBGPState(self.vra8_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Lan2 ebgp with VRa8 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 ebgp with VRa8 is NOT up. ==')
            assert_equal(bgpup, '1')  

        
        self.step.genStep((" VR5 has static " + lab_credentials.get('ip_0017') + "/32 and redistribute " + lab_credentials.get('ip_0017') + "/32 to SP1. VR5 ASN 250."))
        self.VR5_redistribute_to_SP_250()
        
        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP1_has_VR5_route()
        
        
        self.step.genStep((" Check SP1 does have AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
        self.check_SP1_has_ASpath()
                
                
        self.step.genStep(" Check SP2 has %s. " % self.static2_32)
        self.SP2_has_VR5_route()
        
        
        self.step.genStep((" Check SP2 does have AS Path with " + lab_credentials.get('ip_0017') + "/32. "))
        self.check_SP2_has_ASpath_loop()  
        
         
        self.step.genStep((" Check VR15 has " + lab_credentials.get('ip_0017') + "/32 with correct AS Path ."))        
        self.check_VR15_recvd_ASPath_forNOLoop()
        
        
        self.step.genStep((" Check VR8 has " + lab_credentials.get('ip_0017') + "/32 with correct AS Path. "))
        self.check_VR8_recvd_ASPath()
        
        
        self.step.genStep((" VR8 show ip bgp neighbor %s advertised-route will see 1.1.1.5. VR8 is advertising " + lab_credentials.get('ip_0017') + " to SP1 and SP1 should drop it. "))
        self.vr6cli = ["show ip bgp neighbor %s advertised-routes" % self.sp1_lan2]
        for x in self.vr6cli:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180) 

        self.out2 = self.out1.split("\n")
        self.out3 = self.out2[7::]
        self.step.genInfo(json.dumps(self.out3, indent = 4))
        self.flag1 = 0
        for x in self.out3:
            m1 = re.search((lab_credentials.get('ip_0017') + r'/32'), x) 
            if m1 != None:
                self.step.genInfo((" Found " + lab_credentials.get('ip_0017') + "/32 in show ip bgp neighbor %s advertised-routes ") % self.sp1_lan2)
                self.flag1 = 1
                break
        
        if self.flag1 == 0:
            self.step.genInof((" Not find " + lab_credentials.get('ip_0017') + "/32 in VR8 show ip bgp neighbor %s advertised-routes ") % self.sp1_lan2)
            raise AssertionError((" Not find " + lab_credentials.get('ip_0017') + "/32 in VR8 show ip bgp neighbor %s advertised-routes ") % self.sp1_lan2)           
        
        
        self.step.genStep((" Check SP1 has how many " + lab_credentials.get('ip_0017') + "/32. "))
        self.SP1_how_many_1115()
        
        
        self.rflag1 = self.rflag2 = 0        
        self.step.genStep((" SP1 will drop " + lab_credentials.get('ip_0017') + " from VR8 source because SP1 ASN is in the AS Path. "))
        self.r1 = self.spsessions[0].execute('show rtm rib')
        self.r2 = self.r1.split('\n')
        self.step.genInfo(json.dumps(self.r2))
        for x in self.r2:
            self.ma1 = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
            if self.ma1 != None:
                self.ma2 = re.search((lab_credentials.get('ip_1399')), x)
                if self.ma2 != None:
                    self.step.genInfo((" SP1 has " + lab_credentials.get('ip_0017') + "/32 with correct next hop. Check from show rtm rib."))
                    self.rflag1 = 1                   
        
        self.r100 = self.spsessions[0].execute('show subnet') 
        self.r101 = self.r100.split('\n')
        for x in self.r101:
            self.ma100 = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
            if self.ma100 != None:
                self.ma2 = re.search((lab_credentials.get('ip_1399')), x)
                if self.ma2 != None:
                    self.step.genInfo((" SP1 has " + lab_credentials.get('ip_0017') + "/32 with correct next hop. Check from show subnet."))
                    self.rflag2 = 1                  
        
        if self.rflag1 == 0 or self.rflag2 == 0:
            self.step.genInfo((" Either show rtm rib or show subnet " + lab_credentials.get('ip_0017') + " next hop is wrong. Or both " + lab_credentials.get('ip_0017') + " next hop is wrong. "))
        

    def tearDown(self):
        self.delete_Overlay()
        self.ospfc=['no bgp neighbor %s ' % self.vra8_g2, 'no bgp neighbor %s ' % self.vra5_g3, 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)  
        
        self.ospfc=['no bgp neighbor %s ' % self.vrb15_g2, 'no bgp asn 120', 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)  
        
        vrc4=['config t', ('no ip route ' + lab_credentials.get('ip_0017') + (' 255.255.255.255')), ('no ip route ' + lab_credentials.get('ip_0013') + (' 255.255.255.255')), 'no router bgp 250']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
        
            
        vrc5=['config t', 'no router bgp 2000']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        vrc8=['config t', 'no router bgp 3000', 'no route-map route1115', 'no ip prefix-list route1115', 'no router bgp 3000', 'exit']
        for x in vrc8:
            self.vrs[2]['vr_sess'].execute(x) 


 
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()


