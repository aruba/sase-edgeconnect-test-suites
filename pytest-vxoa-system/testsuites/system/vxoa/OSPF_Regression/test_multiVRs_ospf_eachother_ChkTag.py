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
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.multiVRs_ospf_eachother_ChkTag_RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.multi
]

class Test_multiVRS_ospf_eachother_ChkTag_RegTestBed(TestCase):
    """
    VXOA-45556: Verify multiple VR connect to SP with ospf and redistribute ospf routes to each other, and receiver VR has correct tag number on the ospf routes.
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: multiVRS_ospf_eachother_ChkTag.py " )
        self.step.genInfo(" VR3, VR4 are vswitch together with SP2 lan0." )
        self.step.genInfo(" SP2 lan0 ospf with VR3, VR4, wan1 ospf with VR8. Check SP2 has both ospf routes and redistribute VR8 routes to VR3 and VR4." )
        self.step.genInfo(" VR8 has correct routes with correct tag number. ")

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
        self.sp2routerid=self.sp2lan0+'.100'
 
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
        
        self.vr8_g1 = self.tb_params['VR8-g1']
        print("vr8_g1 = %s " % self.vr8_g1)
        self.vr8_g2 = self.tb_params['VR8-g2']
        print("vr8_g2 = %s " % self.vr8_g2)                
        
        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        print("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        print("self.tga2_eth1 = %s " % self.tga2_eth1)
        
        self.tgb1_eth1 = self.tb_params['ospfreg-tgb1']
        print("self.tgb1_eth1 = %s " % self.tgb1_eth1)
        self.tgb2_eth1 = self.tb_params['ospfreg-tgb2']
        print("self.tgb2_eth1 = %s " % self.tgb2_eth1)

                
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


           
        # VR8
        count=len(vrs)
        for x in range(int(count)):
            if vrs[x]['name'] == 'VR8':
                IpAddrVRC8 = vrs[x]['mgmt_addr']
                UserNameVRC8 = vrs[x]['login']
                PassWordVRC8 = vrs[x]['password']
        Port8 = 23
        self.step.genInfo( " The VR8 telnet ip : %s" % IpAddrVRC8 )
        self.cVR8 = TelnetTools(IpAddrVRC8, UserNameVRC8, PassWordVRC8, Port8)
        self.vr8=OSPF_VR_lib()
        self.vrc8num = self.vr8.getVRNum(vrs[x]['name'])
        self.cVR8.TelnetOpen()
        self.cVR8.TelnetCommand('terminal length 0')
        self.vr8RouterId='100.1.1.'+self.vrc8num
        print(" self.vr8RouterId : %s" % self.vr8RouterId)


           
        
    def test_multiVRs_ospf_eachother_ChkTag_RegTB(self): 
               
        self.step.genStep(" Config VR3 ospf. ")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum3, ('network %s 0.0.0.255 area 0') % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret) 
        self.step.genStep(" Config VR4 ospf. ")            
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum4, ('network %s 0.0.0.255 area 0') % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR4.TelnetCommand(x)
            print(ret)      
        time.sleep(15)    
        self.step.genStep("Config SP2 ospf on lan0. ")
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', ('ospf interface lan0 area 0.0.0.0')]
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
        
        
        self.step.genInfo(" Config static route in VR3." )
        vrc1=['config t', ('ip route ' + lab_credentials.get('ip_0133') + ' 255.255.255.255 %s tag 3111') % self.tgb1_eth1, 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)         

        self.step.genInfo(" Config static route in VR4." )
        vrc1=['config t', ('ip route ' + lab_credentials.get('ip_0137') + ' 255.255.255.255 %s') % self.tgb2_eth1, 'exit']
        for x in vrc1:
            ret=self.cVR4.TelnetCommand(x)
            print(ret)                     
            
        
        self.step.genInfo(" Redistribute static route in VR3." )
        vrc1=['config t', 'router ospf 1', 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)         

        self.step.genInfo(" Ridstribute static route in VR4." )
        vrc1=['config t', 'router ospf 1', 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR4.TelnetCommand(x)
            print(ret)                
        
        self.step.genInfo(" Config VR8 ospf. " )
        vrc1=['config t', 'router ospf 1', 'router-id %s' % self.vr8RouterId, ('network %s 0.0.0.255 area 0') % self.sp2wan1_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR8.TelnetCommand(x)
            print(ret)                    

        self.step.genInfo(" Config ospf SP2 wan1. " )
        self.ospfc=[('ospf interface wan1 area 0.0.0.0')]
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genInfo(" Verify SP2 and VR8 ospf established. ")
        self.isup=self.sp2.ChkOSPFNeighbor_State_Loop(self.vr8RouterId)        
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr8RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr8RouterId)
            assert_equal(self.isup,'yes')  


            
        self.step.genInfo((" Check SP2 has " + lab_credentials.get('ip_0133') + " and " + lab_credentials.get('ip_0137')) )
        flag=self.sp2.SPRoute((lab_credentials.get('ip_0133') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0133') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0133') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')        

            
        self.step.genInfo((" Check SP2 has " + lab_credentials.get('ip_0133') + " and " + lab_credentials.get('ip_0137')) )
        flag=self.sp2.SPRoute((lab_credentials.get('ip_0137') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0137') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0137') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')        
            
            
            
        self.step.genInfo((" Check VR8 has " + lab_credentials.get('ip_0133') + "  "))
        count=flag1=0
        while count <= 6:
            time.sleep(10)
            ret=self.cVR8.TelnetCommand('show ip ospf rib')
            print(ret)
            type1=self.vr8.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num=type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0133') + '/32'):
                    self.step.genInfo(' == Found VR8 has route 3.1.1.1. == ')
                    flag1=1
      
            if flag1 == 1:
                break
            else:
                count+=1            
        if flag1 == 0:
            self.step.genInfo(' == Not find VR8 route 3.1.1.1. == ')
            assert_equal(flag1, '1')
       

        self.step.genInfo((" Check VR8 has " + lab_credentials.get('ip_0137') + " "))
        count=flag1=0
        while count <= 6:
            time.sleep(10)
            ret=self.cVR8.TelnetCommand('show ip ospf rib')
            print(ret)
            type1=self.vr8.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num=type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0137') + '/32'):
                    self.step.genInfo(' == Found VR8 has route 3.4.1.1. == ')
                    flag1=1
      
            if flag1 == 1:
                break
            else:
                count+=1            
        if flag1 == 0:
            self.step.genInfo(' == Not find VR8 route 3.4.1.1. == ')
            assert_equal(flag1, '1')
 


        self.step.genInfo((" Check VR3 has " + lab_credentials.get('ip_0137') + " "))
        count=flag1=0
        while count <= 6:
            time.sleep(10)
            ret=self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1=self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num=type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0137') + '/32'):
                    self.step.genInfo(' == Found VR3 has route 3.4.1.1. == ')
                    flag1=1
      
            if flag1 == 1:
                break
            else:
                count+=1            
        if flag1 == 0:
            self.step.genInfo(' == Not find VR3 route 3.4.1.1. == ')
            assert_equal(flag1, '1') 
 
 
        self.step.genInfo(" Check VR8 has correct tag for 3.1.1.1. " )
        ret=self.cVR8.TelnetCommand('show ip ospf rib')
        print(ret)
        type1=self.vr8.parse_VR_ospf_rib(ret)
        print(type1)
        num=type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0133') + '/32'):
                if type1[x]['tag'] == '3111':
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0133') + ' tag 3111. =='))
                else:
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0133') + ' tag is NOT 3111. =='))
                    assert_equal(type1[x]['tag'], '3111')                
 
 
        self.step.genInfo(" Check VR8 has correct tag for 3.4.1.1. " )
        ret=self.cVR8.TelnetCommand('show ip ospf rib')
        print(ret)
        type1=self.vr8.parse_VR_ospf_rib(ret)
        print(type1)
        num=type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0137') + '/32'):
                if type1[x]['tag'] == '3111':
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0137') + ' tag 0. =='))
                else:
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0137') + ' tag is NOT 0. =='))
                    assert_equal(type1[x]['tag'], '0')                 
 
        
 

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
        #deleteTunnel(self.spsessions)
        ret=self.cVR3.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR4.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR8.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc=['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0', 'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared', 'no ospf interface lan0', 'no ospf interface wan1']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.cVR3.TelnetClose()
        self.cVR4.TelnetClose()
        self.cVR8.TelnetClose()
        self.spsessions[0].close() 
        self.spsessions[1].close()        
             
