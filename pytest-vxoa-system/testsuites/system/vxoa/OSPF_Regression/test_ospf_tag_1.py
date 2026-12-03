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
    pytest.mark.test_ospf_Tag_1RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.secondh,
    pytest.mark.OSPFsecondh
]

class TestOspf_Tag_1_keep_same_tag_in_SP_on_RegTB(TestCase):
    """
    VXOA-40228: Verify vr1 ospf a route with tag to SP, SP still keep the tag with the route.
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: test_ospf_tag_1.py ")
        self.step.genInfo(" SP1 has ospf neighbor on lan0, SP1 learns route from VR1 and still keep the same tag number of that route. ")           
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
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.beyond830 = compareApplianceVersion(self.spsessions[0], "8.3.0")

    def test_Ospf_Tag_1_keep_same_tagRegTB(self):      
        self.step.genStep("Config VR1 ospf area 0")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1, ('network %s 0.0.0.255 area 0') % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config SP1 ospf area 0")
        self.ospfc=['ospf router-id %s' % self.sprouterid, ('ospf interface lan0 area 0.0.0.0')]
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
        flag1=flag2=count=0
        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0044') + "/32 with source is OSPF. "))
        flag=self.sp1.SPRoute((lab_credentials.get('ip_0044') + '/32'))
        
        while count <= 10:
            time.sleep(10)
            print(" COUNT : %s" % count)
            self.subd=self.sp1.getSubnetTable()            
            num=self.subd['RouteTotalNumber']              
            print(num)     
            for y in range(int(num)):
                if self.subd[y]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    self.step.genInfo(('== Found ' + lab_credentials.get('ip_0044') + '/32 in SP1 subnet table =='))
                    flag1=1
                    if self.beyond830:
                        bb1 = self.subd[y]['Details_B'].split(',')
                    else:
                        bb1 = self.subd[y]['Details_A'].split(',')
                    print(bb1)
                    if bb1[0] == 'LRN_OSPF':
                        self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 source is OSPF in SP1 subnet table =='))
                        flag2=1
                        break
            if flag1 == 1 and flag2 == 1:
                break            
            count+=1
        if flag1 == 0:
            self.step.genInfo(('== NOT Found ' + lab_credentials.get('ip_0044') + '/32 in SP1 subnet table =='))
            assert_equal(flag1, 1)
        if flag2 == 0:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has WRONG source in SP1 subnet table =='))
            assert_equal(flag2, 1)    
                   
        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0044') + "/32 with correct tag number."))                  
        tagnum=self.sp1.ChkTag((lab_credentials.get('ip_0044') + '/32'))
        if tagnum == '1231':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has correct tag number : %s in SP1 subnet table ==') % tagnum) 
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has wrong tag number : %s in SP1 subnet table ==') % tagnum)
            assert_equal(tagnum, '1231')
            
        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0045') + "/32 with no tag number."))                  
        tagnum=self.sp1.ChkTag((lab_credentials.get('ip_0045') + '/32'))    
        if tagnum == '0':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0045') + '/32 has correct tag number : %s in SP1 subnet table ==') % tagnum) 
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0045') + '/32 has wrong tag number : %s in SP1 subnet table ==') % tagnum)
            assert_equal(tagnum, '0')    
                   
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        ospfc1=['no ospf interface lan0', 'no ospf interface lan1', 'no ospf interface wan0']
        self.sp1.config_SP_OSPF(ospfc1)
        self.cVR1.TelnetClose()
        self.spsessions[0].close()       
            

        
        

