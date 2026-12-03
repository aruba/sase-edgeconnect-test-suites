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
    pytest.mark.ospf_md5RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.firsth
]

class TestOspf_md5_on_RegTestBed(TestCase):
    """
    VXOA-40198: OSPF with MD5 between Ecorg and Cisco.
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: ospf_md5.py ")
        self.step.genInfo(" Configed SP1 lan0, lan1, wan0 are ospf area 0 with md5 key 1 and password 123, test ospf neighbor established." )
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
        
    def test_ospf_md5RegTB(self): 
                
        self.step.genStep(" Config VR1 ospf area 0 ")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1, 'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)
        
        # Figure out which interface of VR1 is connecting with SP1 lan0, then config md5 on that VR1 interface
        #self.lan0
        m=re.search(r'\d+\.\d+\.\d+', self.vra1_g1)
        if m != None:
            self.step.genInfo(m.group())
            if m.group() == self.lan0:
                self.step.genInfo(" VR1 g1 is connecting to SP1 lan0 ")
            else:
                self.step.genInfo(" VR1 g1 is NOT connecting to SP1 lan0. Please find the right VR1 interface which is connecting to SP1 lan0. ")
        
        self.step.genStep(" Config VR1 g1 ospf MD5. ")  
        vrc1=['config t', 'interface gig 1', 'ip ospf message-digest-key 1 md5 123', 'router ospf 1', 'area 0 authentication message-digest', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)       
                
        self.step.genStep(" Config VR1 g1 ospf MD5. ")  
        vrc1=['config t', 'router ospf 1', 'area 0 authentication message-digest', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)               
        
        self.step.genStep("Config SP1 ospf area 0 on lan0.")
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface lan0 area 0.0.0.0', 'ospf interface lan0 message-digest-key 1 md5 123']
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

      


      
           
        self.step.genStep(" Config VR2 ospf area 0 ")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.vr2RouterId, 'network %s 0.0.0.255 area 0' % self.lan1_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR2.TelnetCommand(x)
            print(ret)            

        self.step.genStep(" Config VR2 g1 ospf MD5. ")  
        vrc1=['config t', 'interface gig 1', 'ip ospf message-digest-key 1 md5 123', 'router ospf 1', 'area 0 authentication message-digest', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR2.TelnetCommand(x)
            print(ret)       

        self.step.genStep(" Config VR2 g1 ospf MD5. ")  
        vrc1=['config t', 'router ospf 1', 'area 0 authentication message-digest', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR2.TelnetCommand(x)
            print(ret)   
            
        self.step.genStep("Config SP1 ospf area 0 on lan1.")
        self.ospfc=['ospf interface lan1 area 0.0.0.0', 'ospf interface lan1 message-digest-key 1 md5 123']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ninfo=self.sp1.getOSPFNeighbor_Info()
        self.step.genStep("Verify SP1, VR2 ospf is established ")
        #self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr2RouterId)  
        self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr2RouterId)        
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2RouterId)
            assert_equal(self.isup,'yes')                            
             

             
             
        
        self.step.genStep(" Config VR3 ospf area 0 ")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.vr3RouterId, 'network %s 0.0.0.255 area 0' % self.wan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)            

        self.step.genStep(" Config VR3 g1 ospf MD5. ")  
        vrc1=['config t', 'interface gig 2', 'ip ospf message-digest-key 1 md5 123', 'router ospf 1', 'area 0 authentication message-digest', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)       

        self.step.genStep(" Config VR3 g1 ospf MD5. ")  
        vrc1=['config t', 'router ospf 1', 'area 0 authentication message-digest', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR3.TelnetCommand(x)
            print(ret)   
            
        self.step.genStep("Config SP1 ospf area 0 on wan0.")
        self.ospfc=['ospf interface wan0 area 0.0.0.0', 'ospf interface wan0 message-digest-key 1 md5 123']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ninfo=self.sp1.getOSPFNeighbor_Info()
        self.step.genStep("Verify SP1, VR3 ospf is established ")
        #self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr3RouterId)  
        self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)       
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
            assert_equal(self.isup,'yes')                                  
             
             
             
            
            
                 
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1', 'exit'])
        ret=self.cVR1.TelnetList(['config t', 'int gig 1', 'no ip ospf message-digest-key 1 md5 123', 'exit'])        
        ret=self.cVR2.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR2.TelnetList(['config t', 'int gig 1', 'no ip ospf message-digest-key 1 md5 123', 'exit']) 
        ret=self.cVR3.TelnetList(['config t', 'no router ospf 1'])
        ret=self.cVR3.TelnetList(['config t', 'int gig 1', 'no ip ospf message-digest-key 1 md5 123', 'exit']) 
        self.ospfc=['no ospf interface lan0', 'no ospf interface lan1', 'no ospf interface wan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()   
        self.spsessions[0].close()        
            
