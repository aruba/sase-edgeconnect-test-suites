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
    pytest.mark.SPLearndefaultFromCiscoRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common
]

class TestSP_Learn_Default_Route_From_Cisco_RegTB(TestCase):
    def setUp(self):
        """
        vxoa-44010: SP is not taking default route from cisco router in <redacted-ip>
        author: cchao
        """
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: SP_learn_default_frm_cisco.py " )
        self.step.genInfo((" Config cisco router advertise 0.0.0.0/0 route to ospf, SP1 learns the route.") )   
        self.step.genInfo((" Check SP1 subnet table has the 0.0.0.0/0 route and source is learn from ospf.") )          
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
        self.vra2_g1 = self.tb_params['VR2-g1']
        print("vra2_g1 = %s " % self.vra2_g1)        
        self.vra5_g2 = self.tb_params['VR5-g2']
        print("vra5_g2 = %s " % self.vra5_g2)        
        self.vra6_g2 = self.tb_params['VR6-g2']
        print("vra6_g2 = %s " % self.vra6_g2)
        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid=self.lan0+'.100'
        self.vra1_g2 = self.tb_params['VR1-g2']
        print("self.vra1_g2 = %s " % self.vra1_g2)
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
                   
        # VR2    
        #pdb.set_trace()               
        IpAddr2 = vrs[1]['mgmt_addr']
        UserName2 = vrs[1]['login']
        PassWord2 = vrs[1]['password']
        Port2 = 23
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2=OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[1]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId='100.1.1.'+self.vrnum2
                
        # VR3      
        #pdb.set_trace()       
        IpAddr5 = vrs[4]['mgmt_addr']
        UserName5 = vrs[4]['login']
        PassWord5 = vrs[4]['password']
        Port5 = 23
        self.cVR5 = TelnetTools(IpAddr5, UserName5, PassWord5, Port5)
        self.vr5=OSPF_VR_lib()
        self.vrnum5 = self.vr5.getVRNum(vrs[4]['name'])
        self.cVR5.TelnetOpen()
        self.cVR5.TelnetCommand('terminal length 0')
        self.vr5RouterId='100.1.1.'+self.vrnum5

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.beyond830 = compareApplianceVersion(self.spsessions[0], "8.3.0")

    def test_SP_Learn_Default_Route_From_Cisco_RegTB(self):    
        self.step.genStep("Config VR1 ospf area 0")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1, ('network %s 0.0.0.255 area 0') % self.lan0_zero, 'default-information originate always', 'redistribute static', 'redistribute connected', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)

        #remove 0.0.0.0 static route in vra1
        noroute=('no ip route 0.0.0.0 0.0.0.0 %s') % self.sp1_lan0
        self.step.genInfo("value of noroute: %s" % noroute)
        vrc1=['config t', noroute, 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep((" VR1 Config " + lab_credentials.get('ip_0044') + " tag 1231 route and " + lab_credentials.get('ip_0045') + " no tag route in VR1 "))
        vrc1=['config t', ('ip route ' + lab_credentials.get('ip_0044') + ' 255.255.255.255 %s tag 1231') % self.tga1_eth1, ('ip route ' + lab_credentials.get('ip_0045') + ' 255.255.255.255 %s') % self.tga1_eth1, 'router ospf 1', 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)   
            
        self.step.genStep("Config SP1 ospf area 0 on lan0. ")
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', ('ospf interface lan0 area 0.0.0.0')]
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

        flag1=count=0
        ab = 'LRN_OSPF,%s' % self.vra1_g1
        self.step.genInfo('value of ab:%s' % ab)
        while count <= 10:
            self.step.genInfo("count :%s" % count)
            time.sleep(10)
            self.step.genStep(("Verify SP1 subnet table has 0.0.0.0/0 with source is OSPF. "))
            out1=self.sp1.getSubnetTable()
            self.step.genInfo( out1 )
            num1 = out1['RouteTotalNumber']
            for x in range(int(num1)):
                if out1[x]['IP'] == ('0.0.0.0/0'):
                    if self.beyond830:
                        ac = out1[x]['Details_B']
                    else:
                        ac = out1[x]['Details_A']
                    self.step.genInfo(x)
                    self.step.genInfo(out1[x]['Details_A'])
                    self.step.genInfo(out1[x]['Details_B'])
                    self.step.genInfo(" ===== ")
                    if ac == ab:
                        self.step.genInfo((" == Found 0.0.0.0/0 source is LRN_OSPF ==") )
                        flag1=1
                        count=10
                        break
            count=count+1

        if flag1 == 0:
            self.step.genInfo((" Can NOT find 0.0.0.0/0 source is LRN_OSPF. ") )
            assert_equal (flag1, '1')
            
                  
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR5.TelnetList(['config t', 'no router bgp 100'])
        self.ospfc=['no ospf interface lan0', 'no bgp redistribute ospf', 'no bgp neighbor %s' % self.vra1_g1]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR5.TelnetClose()   
        self.spsessions[0].close()        
             
