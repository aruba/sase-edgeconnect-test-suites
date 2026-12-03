import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.ospf_area8_vlanRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.vlanp
]

class TestVlan_ospf_area8_lan0_lan1_wan0_on_RegTB(TestCase):
    """
    VXOA-45741: Verify SP has multiple vlan ospf neighbors and all in area8, ospf all establish well.
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: vlan_ospf_area8.py ")
        self.step.genInfo(" Configed SP1 lan0 vlan 10, lan1 vlan 20, wan0 vlan 30 are ospf area 8, test ospf neighbor established." )
        # ECV
        self.sp_name = ['ECVA']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            print(" *** *** *** ")
            print(self.sps[0])
            print(" *** *** *** ")
        #pdb.set_trace()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1=OSPF_SP_lib(self.spsessions[0], self.sps)
        
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        print("sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        print("sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        print("sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        print("sp1_wan1 = %s " % self.sp1_wan1)
        
        self.vra1_g1 = self.tb_params['VR1-g1']
        print("vra1_g1 = %s " % self.vra1_g1)
        self.vra1_g2 = self.tb_params['VR1-g2']
        print("vra1_g2 = %s " % self.vra1_g2)        
        
        
        self.vra2_g1 = self.tb_params['VR2-g1']
        print("vra2_g1 = %s " % self.vra2_g1) 
        self.vra2_g2 = self.tb_params['VR2-g2']
        print("vra2_g2 = %s " % self.vra2_g2) 
        
        self.vra3_g1 = self.tb_params['VR3-g1']
        print("vra3_g1 = %s " % self.vra3_g1)
        self.vra3_g2 = self.tb_params['VR3-g2']
        print("vra3_g2 = %s " % self.vra3_g2)        
        self.vra3_g3 = self.tb_params['VR3-g3']
        print("vra3_g3 = %s " % self.vra3_g3) 


        self.vra4_g1 = self.tb_params['VR4-g1']
        print("vra4_g1 = %s " % self.vra4_g1)
        self.vra4_g2 = self.tb_params['VR4-g2']
        print("vra4_g2 = %s " % self.vra4_g2)
        self.vra4_g3 = self.tb_params['VR4-g3']
        print("vra4_g3 = %s " % self.vra4_g3)        
        

        self.vra5_g1 = self.tb_params['VR5-g1']
        print("vra5_g1 = %s " % self.vra5_g1)
        self.vra5_g2 = self.tb_params['VR5-g2']
        print("vra5_g2 = %s " % self.vra5_g2)

        
        self.vra6_g1 = self.tb_params['VR6-g1']
        print("vra6_g1 = %s " % self.vra6_g1)
        self.vra6_g2 = self.tb_params['VR6-g2']
        print("vra6_g2 = %s " % self.vra6_g2)


        self.vra7_g1 = self.tb_params['VR7-g1']
        print("vra7_g1 = %s " % self.vra7_g1)
        self.vra7_g2 = self.tb_params['VR7-g2']
        print("vra7_g2 = %s " % self.vra7_g2)
        
        
        self.vra8_g1 = self.tb_params['VR8-g1']
        print("vra8_g1 = %s " % self.vra8_g1)
        self.vra8_g2 = self.tb_params['VR8-g2']
        print("vra8_g2 = %s " % self.vra8_g2)                

                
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
        self.step.genInfo( " The VR1 telnet ip: %s " % IpAddr1)
        UserName1 = vrs[0]['login']
        PassWord1 = vrs[0]['password']
        Port1 = 23
        self.step.genInfo(" The VR1 telnet ip: %s " % IpAddr1)
        self.cVR1 = TelnetTools(IpAddr1, UserName1, PassWord1, Port1)
        self.vr1=OSPF_VR_lib()
        self.vrnum1 = self.vr1.getVRNum(vrs[0]['name'])
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')
        self.vr1RouterId='100.1.1.'+self.vrnum1
        print(" self.vr1RouterId : %s" % self.vr1RouterId)
                   

        # VR2    
        #pdb.set_trace()               
        IpAddr2 = vrs[1]['mgmt_addr']
        UserName2 = vrs[1]['login']
        PassWord2 = vrs[1]['password']
        Port2 = 23
        self.step.genInfo(" The VR2 telnet ip: %s " % IpAddr2)
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2=OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[1]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId='100.1.1.'+self.vrnum2
                
        # VR3      
        #pdb.set_trace()       
        IpAddr3 = vrs[4]['mgmt_addr']
        UserName3 = vrs[4]['login']
        PassWord3 = vrs[4]['password']
        Port3 = 23
        self.step.genInfo(" The VR3 telnet ip: %s " % IpAddr3)
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3=OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[4]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId='100.1.1.'+self.vrnum3

                   
        
    def test_Vlan_ospf_area8_lan0_lan1_wan0_RegTB(self): 
        
        self.step.genStep(" Config VR1 vlan 10 on gig 1. ")
        vrc1=['config t', 'interface gig 1', ('no ip address %s 255.255.255.0') % self.vra1_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)

        vrc1=['config t', 'int gig 1.10', 'encapsulation dot1Q 10', ('ip address %s 255.255.255.0') % self.vra1_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)
            
            
        self.step.genStep(" Config ospf in VR1. ")    
        vrc1=['config t', 'router ospf 1', 'router-id %s' % self.vr1RouterId, ('network %s 0.0.0.255 area ' + lab_credentials.get('ip_0385')) % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)
        
        self.step.genStep(" Config SP1 vlan10 on lan0, it will be lan0.10." )
        self.ospfc=['no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 10' % (self.sp1_lan0, self.vra1_g1)]   
        self.sp1.config_SP_OSPF(self.ospfc)

        
        self.step.genStep(("Config SP1 ospf area " + lab_credentials.get('ip_0385')))
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', ('ospf interface lan0.10 area ' + lab_credentials.get('ip_0385'))]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VR1 ospf is established ")
        self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)        
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup,'yes')                    
                         
        
        self.step.genStep(" Config VR2 vlan 20 on gig 1. ")
        vrc1=['config t', 'interface gig 1', ('no ip address %s 255.255.255.0') % self.vra2_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR2.TelnetCommand(x)
            print(ret)

        vrc1=['config t', 'int gig 1.20', 'encapsulation dot1Q 20', ('ip address %s 255.255.255.0') % self.vra2_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR2.TelnetCommand(x)
            print(ret)
            
            
        self.step.genStep(" Config ospf in VR2. ")    
        vrc1=['config t', 'router ospf 1', 'router-id %s' % self.vr2RouterId, ('network %s 0.0.0.255 area ' + lab_credentials.get('ip_0385')) % self.lan1_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR2.TelnetCommand(x)
            print(ret)
        
        self.step.genStep(" Config SP1 vlan20 on lan1, it will be lan1.20." )
        self.ospfc=['no system router rtr2', 'system router rtr2 create interface lan1 lan', 'system router rtr2 ip %s /24 nexthop %s vlan 20' % (self.sp1_lan1, self.vra2_g1)]   
        self.sp1.config_SP_OSPF(self.ospfc)

        
        self.step.genStep(("Config SP1 lan1.20 ospf area " + lab_credentials.get('ip_0385')))
        self.ospfc=[ ('ospf interface lan1.20 area ' + lab_credentials.get('ip_0385'))]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VR2 ospf is established ")
        self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr2RouterId)        
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2RouterId)
            assert_equal(self.isup,'yes')  
             

             
             
        self.step.genStep(" Config VR3 vlan 30 on gig 1. ")
        vrc1=['config t', 'interface gig 2', ('no ip address %s 255.255.255.0') % self.vra5_g2, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)

        vrc1=['config t', 'int gig 2.30', 'encapsulation dot1Q 30', ('ip address %s 255.255.255.0') % self.vra5_g2, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)
            
            
        self.step.genStep(" Config ospf in VR3. ")    
        vrc1=['config t', 'router ospf 1', 'router-id %s' % self.vr3RouterId, ('network %s 0.0.0.255 area ' + lab_credentials.get('ip_0385')) % self.wan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)
        
        self.step.genStep(" Config SP1 vlan30 on wan0, it will be wan0.30." )
        self.ospfc=['no system router rtr3', 'system router rtr3 create interface wan0 wan', 'system router rtr3 ip %s /24 nexthop %s vlan 30' % (self.sp1_wan0, self.vra5_g2)]   
        self.sp1.config_SP_OSPF(self.ospfc)

        
        self.step.genStep(("Config SP1 wan0.30 ospf area " + lab_credentials.get('ip_0385')))
        self.ospfc=[ ('ospf interface wan0.30 area ' + lab_credentials.get('ip_0385'))]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VR3 ospf is established ")
        self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
            assert_equal(self.isup,'yes')         
             
        
           
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
        ret=self.cVR1.TelnetList(['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra1_g1, 'exit', 'exit'])
        ret=self.cVR2.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.20', 'exit'])
        ret=self.cVR2.TelnetList(['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra2_g1, 'exit', 'exit'])
        ret=self.cVR3.TelnetList(['config t', 'no router ospf 1', 'no interface gig 2.30', 'exit'])
        ret=self.cVR3.TelnetList(['config t', 'inter gig 2', ('ip address %s 255.255.255.0') % self.vra5_g2, 'exit', 'exit'])
        self.ospfc=['no ospf interface lan0.10', 'no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['no ospf interface lan1.20', 'no system router rtr2', 'system router rtr2 create interface lan1 lan', 'system router rtr2 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan1, self.vra2_g1)]
        self.sp1.config_SP_OSPF(self.ospfc) 
        self.ospfc=['no ospf interface wan0.30', 'no system router rtr3', 'system router rtr3 create interface wan0 wan', 'system router rtr3 ip %s /24 nexthop %s vlan 0' % (self.sp1_wan0, self.vra5_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)        
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()   
        self.spsessions[0].close()        
             
