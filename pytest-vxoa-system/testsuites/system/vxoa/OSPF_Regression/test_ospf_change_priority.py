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
    pytest.mark.ospf_change_priority_RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.firsth
]

class TestOspf_Change_Priority_RegTestBed(TestCase):
    """
    VXOA-40122: Four Port Inline Router Mode OSPF, change priority.
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: ospf_change_priority.py ")
        self.step.genInfo(" Configed SP1 has higher priority, then SP1 is DR, not BDR ayn more. " )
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
                   

        
    def test_ospf_change_priorityRegTB(self): 
                
        self.step.genStep("Config VR1 ospf area 0")    
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1, 'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config SP1 ospf area 0")
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface lan0 area 0.0.0.0']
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

        self.step.genStep(" Get priority and router id from SP1. ")
        self.step.genInfo(" SP1 priority : %s" % self.ninfo['Priority_0'])
        self.step.genInfo(" SP1 router id: %s" % self.sprouterid)
        
        self.step.genStep(" Get priority and router id from VR1. ")
        self.step.genInfo(" VR1 routerid: %s" % self.vr1RouterId)
        
        # Get show ip ospf neighbor in VR1   
        count=0
        while count <= 5:
            time.sleep(10)        
            vrc1=['show ip ospf neighbor']
            for x in vrc1:
                ret=self.cVR1.TelnetCommand(x)
                print(ret)
            vrOspf=self.vr1.ShowIpOspfNeighbor(ret, self.sprouterid)
            self.step.genInfo(" Following is the VR1 show ip ospf neighbor output." )
            self.step.genInfo(vrOspf)
            self.step.genInfo(" *********************************************** ")
            if vrOspf['State/Ospf_role'] != 'FULL/BDR':
                count+=1
                self.step.genInfo(" Count : %s" % count)
            else:
                break   
        

        self.step.genStep(" Change SP1 ospf priority to bigger number. " )
        self.ospfc=['ospf interface lan0 priority 200']
        self.sp1.config_SP_OSPF(self.ospfc)       


        self.step.genStep(" Delete SP1 ospf configuration and reconfig ospf in SP1 again " )
        self.ospfc=['no ospf interface lan0', 'ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)         
        
        
        self.step.genStep(" Go to VR1, clear ip ospf process. ")
        vrc1=['clear ip ospf process']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)
        time.sleep(3)
        vrc1=['yes']
        for x in vrc1:
            ret=self.cVR1.TelnetCommand(x)
            print(ret)            
            
        self.step.genInfo('\n\n')        
        
        count=0
        while count <= 5:
            time.sleep(10)        
            vrc1=['show ip ospf neighbor']
            for x in vrc1:
                ret=self.cVR1.TelnetCommand(x)
                print(ret)
            vrOspf=self.vr1.ShowIpOspfNeighbor(ret, self.sprouterid)
            self.step.genInfo(" Following is the VR1 show ip ospf neighbor output." )
            self.step.genInfo(vrOspf)
            self.step.genInfo(" *********************************************** ")
            if vrOspf['State/Ospf_role'] != 'FULL/DR':
                count+=1
                self.step.genInfo(" Count : %s" % count)
            else:
                break   

        if vrOspf['State/Ospf_role'] != 'FULL/DR':
            self.step.genInfo(" SP1 has Wrong ospf state and ospf role in VR1. ")
            self.step.genInfo(" SP1 ospf in VR1: %s " % vrOspf['State/Ospf_role'])
            assert_equal(vrOspf['State/Ospf_role'], 'FULL/DR')
        else:
            self.step.genInfo(" SP1 has correct ospf state and ospf role in VR1. ")


        
                 
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc=['ospf interface lan0 priority 0', 'no ospf interface lan0', 'no ospf interface lan1', 'no ospf interface wan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()  
        self.spsessions[0].close()                     
             
