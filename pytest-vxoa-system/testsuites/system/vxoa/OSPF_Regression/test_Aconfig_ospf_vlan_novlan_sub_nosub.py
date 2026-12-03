import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.test_ospf_vlan_novlan_sub_nosub
]

class TestAconfig_ospf_vlan_nonvlan_sub_nosub(TestCase):
    """
     VXOA-40213:Verify lan0 is vlan 10, config sub vlan 20 interface on lan0, config ospf on vlan 10, check ospf is formed, change SP lan0 from vlan to non vlan, on SP, NOT DOING ospf disable and ospf enable, delete ospf config and reconfig ospf on non vlan lan0 
     author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: Aconfig_ospf_vlan_novlan_sub_nosub.py ")
        self.step.genInfo(" lan0 is vlan 10, config sub vlan 20 interface on lan0, config ospf on vlan, check ospf is formed, change SP lan0 from vlan to non vlan, on SP, NOT DOING ospf disable, ospf enable, delete ospf config and reconfig ospf on non vlan lan0," )
        self.step.genInfo(" check ospf is formed again after changing from vlan to non vlan interface and without doing ospf disable and ospf enable, make a loop." )
        
        # ECV
        self.sp_name = ['ECVA']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            print(" *** *** *** ")
            print(self.sps[0])
            print(" *** *** *** ")
            #print self.sps[1]
        #pdb.set_trace()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1=OSPF_SP_lib(self.spsessions[0], self.sps)
        
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        print("self.sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        print("sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        print("sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        print("sp1_wan1 = %s " % self.sp1_wan1)
        self.vra1_g1 = self.tb_params['VR1-g1']
        print("vra1_g1 = %s " % self.vra1_g1)

        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid=self.lan0+'.100'
 
                
        # VR1        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)  
        print("   %%%   ")               
        IpAddr1 = vrs[0]['mgmt_addr']
        print(" The first telnet ip: " , IpAddr1)
        UserName1 = vrs[0]['login']
        PassWord1 = vrs[0]['password']
        Port1 = 23
        self.cVR1 = TelnetTools(IpAddr1, UserName1, PassWord1, Port1)
        self.vr1=OSPF_VR_lib()
        self.vrnum1 = self.vr1.getVRNum(vrs[0]['name'])
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')
        self.vr1RouterId='100.1.1.'+self.vrnum1
        print(" self.vr1RouterId : %s" % self.vr1RouterId)

        
    def test_Aconfig_ospf_vlan_novlan_sub_nosub(self):
        for loopnum in range(5):
            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s START " % loopnum)
            self.step.genInfo(" ========================================================== ")
            self.ospfc = ['ospf enable', 'bgp enable']
            self.sp1.config_SP_OSPF(self.ospfc)
            self.step.genStep(" Config VR1 vlan 10 on LAN0")
            vrc1=['config t', 'interface gig 1', 'no ip address %s 255.255.255.0' % self.vra1_g1, 'exit', 'exit']
            for x in vrc1:
                ret=self.cVR1.TelnetCommand(x)
                print(ret)
            
            self.step.genStep(" Config valn 10 and ospf in VR1. ")    
            vrc1=['config t', 'int gig 1.10', 'encapsulation dot1Q 10', 'ip address %s 255.255.255.0' % self.vra1_g1, 'exit', 'exit']
            for x in vrc1:
                ret=self.cVR1.TelnetCommand(x)
                print(ret)

            self.step.genStep(" Config ospf in VR1. ")    
            vrc1=['config t', 'router ospf 1', 'router-id %s' % self.vr1RouterId, 'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
            for x in vrc1:
                ret=self.cVR1.TelnetCommand(x)
                print(ret)           
                        
            self.step.genStep(" Config SP1 vlan10 on lan0, it will be lan0.10." )
            self.ospfc=['no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 10' % (self.sp1_lan0, self.vra1_g1)]   
            self.sp1.config_SP_OSPF(self.ospfc)            
            
            self.step.genStep("Config SP1 ospf area 0")
            self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface lan0.10 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)
            self.step.genStep("Verify SP1, VR1 ospf is established ")
            self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)        
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup,'yes')     
            
            #config sub interface vlan 20 of lan0
            self.step.genInfo(" Config subnet interface on lan0")            
            self.ospfc=['system router rtr1 ip %s /24 nexthop %s vlan 20' % (self.sp1_lan0, self.vra1_g1), 'system router rtr1 ip %s inbound-max-bw 0' % self.sp1_lan0, 'system router rtr1 ip %s outbound-max-bw 0' % self.sp1_lan0, 'system router rtr1 ip %s security-mode 0' % self.sp1_lan0, 'system router rtr1 ip %s target-in-thres 95.000000000' % self.sp1_lan0, 'system router rtr1 ip %s target-out-thres 95.000000000' % self.sp1_lan0, 'system router rtr1 ip %s zone 0' % self.sp1_lan0]
            self.sp1.config_SP_OSPF(self.ospfc)
            
            self.step.genStep("Verify SP1, VR1 ospf is STILL established after sub interface is configed.")
            self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)        
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup,'yes')     
            
            
            
            # delete rtr1, reconfig rtr1 regular lan0.
            self.step.genStep(" Delete SP1 lan0.10 vlan config, config regular lan0")
            self.ospfc=['no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1)]
            self.sp1.config_SP_OSPF(self.ospfc)   

            
            # delete VR1 vlan , change to regular gig 1
            self.step.genStep(" Delete VR1 vlan, config regular gig 1")
            ret=self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
            ret=self.cVR1.TelnetList(['config t', 'inter gig 1', 'ip address %s 255.255.255.0' % self.vra1_g1, 'exit', 'exit'])      

            #self.step.genInfo(" WAIT to check config ")
            #time.sleep(5)            
                        
            # delete ospf on lan0.10, config ospf on lan0
            self.step.genStep(" Delete ospf on lan0.10, config ospf on lan0")
            self.ospfc=['no ospf interface lan0.10', 'ospf interface lan0 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)              
            
            # config ospf on VR1 regular gig 1
            self.step.genStep(" Config ospf on VR1 regular gig 1")
            self.step.genStep(" Config ospf in VR1. ")    
            vrc1=['config t', 'router ospf 1', 'router-id %s' % self.vr1RouterId, 'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
            for x in vrc1:
                ret=self.cVR1.TelnetCommand(x)
                print(ret)                       
                        

            # Check ospf is re-established.
            self.step.genStep("Verify SP1, VR1 ospf is established ")
            self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)        
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup,'yes')                
            

            self.step.genInfo(" ========================================================== ")                
            self.step.genInfo(" LOOP NUMBER: %s END " % loopnum)
            self.step.genInfo(" ========================================================== ")
            
                                               
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
        ret=self.cVR1.TelnetList(['config t', 'inter gig 1', 'ip address %s 255.255.255.0' % self.vra1_g1, 'exit', 'exit'])
        self.ospfc=['no ospf redistribute subnet-shared', 'no ospf redistribute bgp', 'ospf redistribute route-tag bgp 0', 'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['no ospf interface lan0.10', 'no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)                
        self.cVR1.TelnetClose()
        self.spsessions[0].close() 
        
          
