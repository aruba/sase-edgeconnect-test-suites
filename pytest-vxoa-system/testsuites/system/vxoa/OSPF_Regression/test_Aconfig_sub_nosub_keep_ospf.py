import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.common.gmsrestsession import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.VmWareTools import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.test_aconfig_sub_nosub_keep_ospf
]

class TestAconfig_sub_nosub_keep_ospf(TestCase):
    """
    vxoa-40221: Verify SP1 has regular lan0 and sub interface of lan0 configed, ospf is formed well, keep ospf config, delete rtr1 and config regular lan0 again, ospf is going back to re-established well.
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.step.genInfo(" TestCase: Aconfig_sub_nosub_ospf.py ")        
        self.step.genInfo(" config sub interface on lan0, config ospf on SP and VR, check ospf is formed, keep ospf, delete rtr1." )
        self.step.genInfo(" keep ospf config, delete rtr1, reconfig rtr1 lan0 and sub on lan0, check ospf is established." )
        self.step.genInfo(" make a loop.")
        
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
        
        self.tb = GmsTestGlobals.getTestbed().name
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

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
                               

    def test_Aconfig_sub_nosub_keep_ospf(self):
        self.ospfc=['ospf enable', 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        for loopnum in range(5):
            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s START " % loopnum)
            self.step.genInfo(" ========================================================== ")        
            #=======================================================================================
            # Config SP1 regular lan0 and sub interface on lan0, config ospf on SP1 lan0, delete rtr1, config SP1 regular lan0, check ospf re-establish, delete ospf.      

            self.step.genInfo(" Config subnet interface on lan0")            
            self.ospfc=['system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1), 'system router rtr1 ip %s inbound-max-bw 0' % self.sp1_lan0, 'system router rtr1 ip %s outbound-max-bw 0' % self.sp1_lan0, 'system router rtr1 ip %s security-mode 0' % self.sp1_lan0, 'system router rtr1 ip %s target-in-thres 95.000000000' % self.sp1_lan0, 'system router rtr1 ip %s target-out-thres 95.000000000' % self.sp1_lan0, 'system router rtr1 ip %s zone 0' % self.sp1_lan0]
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF SP1")
            #self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface lan0 area 0.0.0.0', 'system auto-subnet ospf-redistribute enable']
            self.ospfc=['ospf interface lan0 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)
            
            self.step.genStep(" Config OSPF VR1")
            vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1, 'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
            for x in vrc1:
                ret=self.cVR1.TelnetCommand(x)
                print(ret)

            self.ninfo=self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1, VR1 ospf is established ")
            #self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
            self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
            if self.isup == 'yes':
                self.step.genInfo("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genInfo("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup,'yes')

                
            time.sleep(2)
 
            self.step.genInfo(" Delete rtr1 interface on lan0")            
            self.ospfc=['no system router rtr1']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genInfo(" Config regular interface on lan0")
            self.ospfc=['system router rtr1 create interface lan0 lan', 'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1)]
            self.sp1.config_SP_OSPF(self.ospfc)    
            
            time.sleep(5)
            
            self.ninfo=self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1, VR1 ospf is STILL established after delete sub interface, config regular lan0")
            #self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
            self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
            if self.isup == 'yes':
                self.step.genInfo("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genInfo("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup,'yes')

            self.step.genInfo(" Delete OSPF" )
            self.ospfc=['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0']
            self.sp1.config_SP_OSPF(self.ospfc)  

            self.step.genInfo(" ========================================================== ")                
            self.step.genInfo(" LOOP NUMBER: %s END " % loopnum)
            self.step.genInfo(" ========================================================== ")  
                            
        
    def tearDown(self):
        ret=self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc=['no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose() 
        self.spsessions[0].close()        
             
