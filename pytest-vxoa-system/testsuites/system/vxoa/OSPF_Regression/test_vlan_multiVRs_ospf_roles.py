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
    pytest.mark.Vlan_multiVRs_ospf_rolesRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.vlanp,
    pytest.mark.multiVR
]

class Test_Vlan_multiVRS_ospf_roles_RegTestBed(TestCase):
    """
    VXOA-40227: Verify vr3, vr4 vswitch with SP2 lan0, SP has proper DRother role.
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: vlan_multiVRS_ospf_roles.py " )
        self.step.genInfo(" VR3, VR4 are vswitch with SP2 lan0." )
        self.step.genInfo(" Check SP has proper DRother role. " )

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
        self.sp2lan0, self.sp2lan0_zero=self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])  
        self.sp2lan1, self.sp2lan1_zero=self.sp2.SPNetwork(self.tb_params['ecvb-lan1-ip'])        
        self.sp2wan0, self.sp2wan0_zero=self.sp2.SPNetwork(self.tb_params['ecvb-wan0-ip'])       
        self.sp2wan1, self.sp2wan1_zero=self.sp2.SPNetwork(self.tb_params['ecvb-wan1-ip'])
        self.sprouterid=self.sp2lan0+'.100'
 
        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        print("self.sp2_lan0 = %s " % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        print("self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        print("self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']
        print("self.sp2_wan1 = %s " % self.sp2_wan1) 

        self.vr3_g1 = self.tb_params['VR3-g1']
        print("vr3_g1 = %s " % self.vr3_g1)
        self.vr3_g2 = self.tb_params['VR3-g2']
        print("vr3_g2 = %s " % self.vr3_g2)
        self.vr3_g3 = self.tb_params['VR3-g3']
        print("vr3_g3 = %s " % self.vr3_g3)  

        self.vr4_g1 = self.tb_params['VR4-g1']
        print("vr4_g1 = %s " % self.vr4_g1)
        self.vr4_g2 = self.tb_params['VR4-g2']
        print("vr4_g2 = %s " % self.vr4_g2)        
        self.vr4_g3 = self.tb_params['VR4-g3']
        print("vr4_g3 = %s " % self.vr4_g3)        
        
        
        self.tga1_eth1 = self.tb_params['ospfreg-tgb1']
        print("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tgb2']
        print("self.tga2_eth1 = %s " % self.tga2_eth1)

                
        # VR3        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)  
        print("   %%%   ")               
        IpAddr3 = vrs[2]['mgmt_addr']
        self.step.genInfo( " The VR3 telnet ip: %s " % IpAddr3)
        UserName3 = vrs[2]['login']
        PassWord3 = vrs[2]['password']
        Port3 = 23
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3=OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[2]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId='100.1.1.'+self.vrnum3
        print(" self.vr3RouterId : %s" % self.vr3RouterId)
        

        # VR4        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)  
        print("   %%%   ")               
        IpAddr4 = vrs[3]['mgmt_addr']
        self.step.genInfo( " The VR4 telnet ip: %s " % IpAddr4)
        UserName4 = vrs[3]['login']
        PassWord4 = vrs[3]['password']
        Port4 = 23
        self.cVR4 = TelnetTools(IpAddr4, UserName4, PassWord4, Port4)
        self.vr4=OSPF_VR_lib()
        self.vrnum4 = self.vr4.getVRNum(vrs[3]['name'])
        self.cVR4.TelnetOpen()
        self.cVR4.TelnetCommand('terminal length 0')
        self.vr4RouterId='100.1.1.'+self.vrnum4
        print(" self.vr4RouterId : %s" % self.vr4RouterId)


        
    def test_vlan_multiVRs_ospf_role_RegTB(self): 
        self.step.genStep(" Config VR3 G1 vlan 10." )
        vrc1=['config t', 'interface gig 1', 'no ip address %s 255.255.255.0' % self.vr3_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)  

        vrc1=['config t', 'int gig 1.10', 'encapsulation dot1Q 10', 'ip address %s 255.255.255.0' % self.vr3_g1, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)
            
        self.step.genStep(" Config VR3 G1 ospf. ")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum3, 'network %s 0.0.0.255 area 0' % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret) 


            
        self.step.genStep(" Config VR4 G3 vlan 10." )
        vrc1=['config t', 'interface gig 3', 'no ip address %s 255.255.255.0' % self.vr4_g3, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR4.TelnetCommand(x)
            print(ret)  

        vrc1=['config t', 'int gig 3.10', 'encapsulation dot1Q 10', 'ip address %s 255.255.255.0' % self.vr4_g3, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR4.TelnetCommand(x)
            print(ret)
                                   
        self.step.genStep(" Config VR4 G3 ospf. ")            
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum4, 'network %s 0.0.0.255 area 0' % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR4.TelnetCommand(x)
            print(ret)      
            
            
   
        self.step.genStep(" Config SP2 vlan10 on lan0, it will be lan0.10." )
        self.ospfc=['no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 10' % (self.sp2_lan0, self.vr3_g1)]   
        self.sp2.config_SP_OSPF(self.ospfc)
        
        self.step.genStep("Config SP2 ospf on lan0. ")
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface lan0.10 area 0.0.0.0']
        self.sp2.config_SP_OSPF(self.ospfc)
        
        self.step.genStep("Verify SP2, VR3 ospf is established ")
        self.isup=self.sp2.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)        
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
            assert_equal(self.isup,'yes')                    
        
        self.step.genStep("Verify SP2, VR4 ospf is established ")
        self.isup=self.sp2.ChkOSPFNeighbor_State_Loop(self.vr4RouterId)        
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr4RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr4RouterId)
            assert_equal(self.isup,'yes')  
        
                
        count = flag1 =0
        while count <= 5 and flag1 == 0:
            time.sleep(10)
            vr3NberInfo=self.sp2.getOSPFNeighbor_Info()
            self.step.genInfo(vr3NberInfo)
            for x in range(int(vr3NberInfo['Number_of_Neighbors'])):
                if vr3NberInfo['Neighbor_Router_Id_%s' % x] == self.vr4RouterId:                    
                    if vr3NberInfo['Designated_router_state_%s' % x] != 'Designated Router':
                        count += 1
                    else:
                        self.step.genInfo('   The router id: %s, DR status: %s ' % (self.vr4RouterId, vr3NberInfo['Designated_router_state_%s' % x]))  
                        flag1 = 1
                        break      
        if flag1 == 0:
            self.step.genInfo(" The router id: %s, should be DR, but it is not, the current  DR role is : %s" % ( self.vr4RouterId, vr3NberInfo['Designated_router_state_%s' % x]))
            assert_equal(flag1, '1')            


        count = flag1 =0
        while count <= 5 and flag1 == 0:
            time.sleep(10)
            vr3NberInfo=self.sp2.getOSPFNeighbor_Info()
            self.step.genInfo(vr3NberInfo)
            for x in range(int(vr3NberInfo['Number_of_Neighbors'])):
                if vr3NberInfo['Neighbor_Router_Id_%s' % x] == self.vr3RouterId:                    
                    if vr3NberInfo['Designated_router_state_%s' % x] != 'Backup Designated Router':
                    #if vr3NberInfo['Designated_router_state_%s' % x] != 'DROther':
                        count += 1
                    else:
                        self.step.genInfo('   The router id: %s, DR status: %s ' % (self.vr4RouterId, vr3NberInfo['Designated_router_state_%s' % x]))  
                        flag1 = 1
                        break      
                        
        if flag1 == 0:
            self.step.genInfo(" The router id: %s, should be DR, but it is not, the current  BDR role is : %s" % ( self.vr4RouterId, vr3NberInfo['Designated_router_state_%s' % x]))
            assert_equal(flag1, '1')         

        vrc1=['show ip ospf neighbor']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)     
        out100=self.vr3.ShowIpOspfNeighbor(ret, self.sprouterid)
        self.step.genInfo(out100)
        if out100['IP'] == self.sprouterid:
            if out100['State/Ospf_role'] == 'FULL/DROTHER':
                self.step.genInfo(" == SP is DRother. It is correct. == ")
            else:
                self.step.genInfo(" SP should be DRother, but it is not, it is %s" % out100['State/Ospf_role'])
                assert_equal(out100['State/Ospf_role'], 'FULL/DROTHER')
             
 

    def __rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(120)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]


            
    def tearDown(self):
        
        ret=self.cVR3.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
        ret=self.cVR3.TelnetList(['config t', 'inter gig 1', 'ip address %s 255.255.255.0' % self.vr3_g1, 'exit', 'exit'])
        ret=self.cVR4.TelnetList(['config t', 'no router ospf 3', 'no interface gig 3.10', 'exit'])
        ret=self.cVR4.TelnetList(['config t', 'inter gig 3', 'ip address %s 255.255.255.0' % self.vr4_g3, 'exit', 'exit'])
        self.ospfc=['system auto-subnet ospf-redistribute disable', 'system auto-subnet bgp-redistribute disable', 'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)     
        self.ospfc=['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0', 'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared', 'no ospf interface lan0.10']
        self.sp2.config_SP_OSPF(self.ospfc)        
        self.ospfc=['no ospf interface lan0.10', 'no system router rtr1', 'system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp2_lan0, self.vr3_g1)]
        self.sp2.config_SP_OSPF(self.ospfc)
                 
        ret=self.cVR3.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR4.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc=['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.cVR3.TelnetClose()
        self.cVR4.TelnetClose()
        self.spsessions[0].close() 
        self.spsessions[1].close()
