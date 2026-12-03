import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.test_ospf_tag2RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.secondh,
    pytest.mark.OSPFsecondh
]

class TestSP_Ospf_AdvertiseOut_tagged_routes_in_sameSP_on_RegTB(TestCase):
    """
    VXOA-45734: Verify vr1 give SP ospf route <redacted-ip> with tag, SP advertise out <redacted-ip> to vr2 with the same tag.
    author: cchao
    """    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: test_ospf_tag_2.py " )                      
        self.step.genInfo((" Cisco router VR1 advertise ospf route " + lab_credentials.get('ip_0044') + " with tag 1231 to SP. "))
        self.step.genInfo((" SP has route " + lab_credentials.get('ip_0044') + " with tag 1231. "))
        self.step.genInfo((" SP advertises out " + lab_credentials.get('ip_0044') + " to VR2 and VR3, check VR2 has route " + lab_credentials.get('ip_0044') + " with tag 1231. "))
        self.step.genInfo((" Check VR3 has route " + lab_credentials.get('ip_0044') + " with tag 1231. "))        
        self.step.genInfo("                     ************************                       ")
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
        
                       
        self.ospfreg_tga1 = self.tb_params['ospfreg-tga1']
        print("ospfreg_tga1 = %s " % self.ospfreg_tga1)
        self.ospfreg_tga2 = self.tb_params['ospfreg-tga2']
        print("ospfreg_tga2 = %s " % self.ospfreg_tga2)
        self.ospfreg_tgb1 = self.tb_params['ospfreg-tgb1']
        print("ospfreg_tgb1 = %s " % self.ospfreg_tgb1)           
        self.ospfreg_tgb2 = self.tb_params['ospfreg-tgb2']
        print("ospfreg_tgb2 = %s " % self.ospfreg_tgb2)          
        
                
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
        self.step.genInfo( " THE FIRST TELNET IP: %s " % IpAddr1 )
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

        # VR2    
        #pdb.set_trace()               
        IpAddr2 = vrs[1]['mgmt_addr']
        UserName2 = vrs[1]['login']
        PassWord2 = vrs[1]['password']
        Port2 = 23
        self.step.genInfo( " The VR2 telnet ip: %s " % IpAddr2)
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2=OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[1]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId='100.1.1.'+self.vrnum2
        print(" self.vr2RouterId : %s" % self.vr2RouterId) 
        
        # VR3      
        #pdb.set_trace()       
        IpAddr3 = vrs[4]['mgmt_addr']
        UserName3 = vrs[4]['login']
        PassWord3 = vrs[4]['password']
        Port3 = 23
        self.step.genInfo( " The VR3 telnet ip: %s " % IpAddr3)
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3=OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[4]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId='100.1.1.'+self.vrnum3
        print(" self.vr3RouterId : %s" % self.vr3RouterId)
                
    def test_ospf_tag2_adverOut_tag_numberRegTB(self): 
            
        self.step.genStep("Config VR1 ospf area 0")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1, ('network %s 0.0.0.255 area 0') % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)
        self.step.genStep("Config VR2 ospf area 0")
        vrc2=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum2, ('network %s 0.0.0.255 area 0') % self.lan1_zero, 'exit', 'exit']
        for x in vrc2:
            ret=self.cVR2.TelnetCommand(x)
            print(ret)
        self.step.genStep("Config VR3 ospf area 0")
        vrc3=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum3, ('network %s 0.0.0.255 area 0') % self.wan0_zero, 'exit', 'exit']
        for x in vrc3:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)
                        
        self.step.genStep("Config SP1 ospf area 0")
        self.ospfc=['ospf router-id %s' % self.sprouterid, ('ospf interface lan0 area 0.0.0.0'), ('ospf interface lan1 area 0.0.0.0'), ('ospf interface wan0 area 0.0.0.0')]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ninfo=self.sp1.getOSPFNeighbor_Info()

        self.step.genStep("Verify SP1, VR1 ospf is established ")
        #self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
        self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup,'yes')

        self.step.genStep(("Config " + lab_credentials.get('ip_0044') + " tag 1231 route and " + lab_credentials.get('ip_0045') + " no tag route in VR1 "))
        vrc1=['config t', ('ip route ' + lab_credentials.get('ip_0044') + ' 255.255.255.255 %s tag 1231') % self.ospfreg_tga1, ('ip route ' + lab_credentials.get('ip_0045') + ' 255.255.255.255 %s') % self.ospfreg_tga1, 'router ospf 1', 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)
          
        self.step.genStep((" Verify SP1 has route " + lab_credentials.get('ip_0044') + "  "))  
        self.out1=self.sp1.SPRoute((lab_credentials.get('ip_0044') + '/32')) 
        if self.out1 == 0:
            self.step.genInfo(('== NOT found ' + lab_credentials.get('ip_0044') + '/32 in SP1 show subnet =='))
            assert_equal(self.out1, '1')            
                  
        self.step.genStep(("Verify VR2 has route " + lab_credentials.get('ip_0044') + "/32 with correct tag number."))
        count=0
        while count <= 5:
            time.sleep(10)
            ret=self.cVR2.TelnetCommand('show ip route')
            print('\n')
            print(ret)
            print('\n')
            ret1=self.vr2.parse_VR_route_table(ret)
            print(ret1)
            hasit=self.vr2.ChkVR_a_route((lab_credentials.get('ip_0044')), ret1)
            if hasit == 1:
                break
            else:
                count+=1

        if hasit == 1:
            self.step.genInfo(('== VR2 has ' + lab_credentials.get('ip_0044') + ' in show ip route. =='))
        else:
            self.step.genInfo(('== Not Found VR2 ' + lab_credentials.get('ip_0044') + ' in show ip route. =='))
            assert_equal(hasit, '1')        
        
        self.step.genStep(("Verify VR2 route " + lab_credentials.get('ip_0044') + " tag 1231 "))
        ret=self.cVR2.TelnetCommand('show ip ospf rib')
        print(ret)
        type1=self.vr2.parse_VR_ospf_rib(ret)
        print(type1)
        num=type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                if type1[x]['tag'] == '1231':
                    self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0044') + ' tag 1231. =='))
                else:
                    self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0044') + ' tag is NOT 1231. =='))
                    assert_equal(type1[x]['tag'], '1231')        
        

        self.step.genStep(("Verify VR3 has route " + lab_credentials.get('ip_0044') + "/32 with correct tag number."))
        count=0
        while count <= 5:
            time.sleep(10)
            ret=self.cVR3.TelnetCommand('show ip route')
            print('\n')
            print(ret)
            print('\n')
            ret1=self.vr3.parse_VR_route_table(ret)
            print(ret1)
            hasit=self.vr3.ChkVR_a_route((lab_credentials.get('ip_0044')), ret1)
            if hasit == 1:
                break
            else:
                count+=1

        if hasit == 1:
            self.step.genInfo(('== VR3 has ' + lab_credentials.get('ip_0044') + ' in show ip route. =='))
        else:
            self.step.genInfo(('== Not Found VR3 ' + lab_credentials.get('ip_0044') + ' in show ip route. =='))
            assert_equal(hasit, '1')        
        
        self.step.genStep(("Verify VR3 route " + lab_credentials.get('ip_0044') + " tag 1231 "))
        ret=self.cVR3.TelnetCommand('show ip ospf rib')
        print(ret)
        type1=self.vr3.parse_VR_ospf_rib(ret)
        print(type1)
        num=type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                if type1[x]['tag'] == '1231':
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + ' tag 1231. =='))
                else:
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + ' tag is NOT 1231. =='))
                    assert_equal(type1[x]['tag'], '1231')          
                

    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR2.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR3.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc=['no ospf interface lan0', 'no ospf interface lan1', 'no ospf interface wan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.spsessions[0].close()  
             
        
        

