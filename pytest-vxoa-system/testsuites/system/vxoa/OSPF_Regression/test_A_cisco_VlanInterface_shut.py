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
    pytest.mark.vlanospfshut3,
    pytest.mark.test_sp_int_shut
]

class TestCisco_VlanInterface_shut(TestCase):
    """
     VXOA-49292: OSPF Interface down but it has a FULL neighbor relationship
     author: cchao
     """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: A-SP-ospf-admindown.py ")
        self.step.genInfo(" VR1 ospf with SP, VR1 gig 1.10 vlan interface admin down. ospf neighbor tear down. VR1 gig 1.10 admin up. ospf neighbor form." )
        #self.step.genInfo(" admin up SP ospf, ospf neighbor formed." )
        # ECV
        self.sp_name = ['ECVA','ECVB']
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
        self.sp2=OSPF_SP_lib(self.spsessions[1], self.sps)
        
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        print("sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        print("sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        print("sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        print("sp1_wan1 = %s " % self.sp1_wan1)
        #self.vra1_g1 = self.tb_params['VRA1-g1']
        #print "vra1_g1 = %s " % self.vra1_g1
        #self.vra2_g1 = self.tb_params['VRA2-g1']
        #print "vra2_g1 = %s " % self.vra2_g1        
        #self.vra3_g1 = self.tb_params['VRA3-g1']
        #print "vra3_g1 = %s " % self.vra3_g1        
        #self.vra4_g1 = self.tb_params['VRA4-g1']
        #print "vra4_g1 = %s " % self.vra4_g1
        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid=self.lan0+'.100'


        self.vra1_g1 = self.tb_params['VR1-g1']
        print("vra1_g1 = %s " % self.vra1_g1)        
        self.vra1_g2 = self.tb_params['VR1-g2']
        print("self.vra1_g2 = %s " % self.vra1_g2)
        
        self.vra2_g1 = self.tb_params['VR2-g1']
        print("vra2_g1 = %s " % self.vra2_g1) 
        self.vra2_g2 = self.tb_params['VR2-g2']
        print("self.vra2_g2 = %s " % self.vra2_g2)
        
        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        print("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        print("self.tga2_eth1 = %s " % self.tga2_eth1)

                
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
        
        
    def test_Cisco_VlanInterface_shut(self): 
           
        self.step.genStep(" Config VR1 vlan 10 on gig 1. ")
        vrc1=['config t', 'interface gig 1', 'no ip address %s 255.255.255.0' % self.vra1_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            self.step.genInfo(ret)

        vrc1=['config t', 'int gig 1.10', 'encapsulation dot1Q 10', 'ip address %s 255.255.255.0' % self.vra1_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            self.step.genInfo(ret)
            
            
        self.step.genStep(" Config ospf in VR1. ")    
        vrc1=['config t', 'router ospf 1', 'router-id %s' % self.vr1RouterId, 'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            self.step.genInfo(ret)
        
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
        
        
        # ON VR1 do vlan gig 1.10 interface shutdown  
        vrc1=['config t', 'int gig 1.10', 'shutdown', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            self.step.genInfo(ret)
            
        time.sleep(40)      
        # verify ospf is not established
        self.step.genStep("Verify SP1, VR1 ospf is NOT established ")
        ans=self.sp1.no_ospf_neighbor()
        self.step.genInfo('VALUE ans: %s' % ans)
        if ans == 0:
            self.step.genStep("OSPF neighbor %s, State is NOT Up " % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is still up, should be down" % self.vr1RouterId)
            assert_equal(ans,0)
            
           
           
        # ON VR1 bring up vlan gig 1.10 interface
        vrc1=['config t', 'int gig 1.10', 'no shutdown', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)        
            self.step.genInfo(ret)
            
        time.sleep(60)      
        # verify ospf is established
        self.ninfo=self.sp1.getOSPFNeighbor_Info()
        self.step.genStep("Verify SP1, VR1 ospf is established ")
        #self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
        self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup,'yes')                    
        
            
 
            
                                               
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
        ret=self.cVR1.TelnetList(['config t', 'inter gig 1', 'ip address %s 255.255.255.0' % self.vra1_g1, 'exit', 'exit'])    
        self.ospfc=['no ospf interface lan0.10', 'no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)
        
        self.ospfc=['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.spsessions[0].close() 
        self.spsessions[1].close()        
          
