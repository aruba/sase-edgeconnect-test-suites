import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.bgpGR_common,
    pytest.mark.adminDownCiscoRouter,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup
]

class Test_ipv4_BGP_GracefulRestart_enable_BGP_adminDown_remove_routes_on_CiscoRouter(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP2 bgp with vrrp ip 10.21.70.254. VR10, VR11 is vrrp configed with vip 10.21.70.254. Admin down on VR10, VR11. Route removes right the way in SP2. " )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_BGP_adminDown_remove_routes_on_CiscoRouter(self): 
        # Clean up and config bgp and vrrp
        self.systemVxoaBGPGracefulRestartTemp()     
        
        # Check SP2 has the route
        #self.check_SP_has_route()
        # Check SP1 has the route        
        #self.CHECK_SP1_HAS_Route()       
        
        self.step.genStep(" VR10 do BGP shutdown. ")
        allcli = ['config t', 'router bgp 1000', 'neighbor %s remote-as 100 shutdown' % self.sp2_lan0, 'exit', 'exit']
        for x in allcli:
            v1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(v1)       

        self.step.genStep(" VR11 do BGP shutdown. ")
        allcli2 = ['config t', 'router bgp 1000', 'neighbor %s remote-as 100 shutdown' % self.sp2_lan0, 'exit', 'exit']
        for x in allcli2:
            v2 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(v2)

        self.step.genStep(" Check SP2 has no %s and SP1 has no %s. " % ( self.crouterVRRPtoTG_with_zero, self.crouterVRRPtoTG_with_zero))
        self.check_SP_has_NOroute_in_TestCase()
        self.CHECK_SP1_HAS_NOroute_in_TestCase()
       
        self.step.genStep(" VR10 and VR11 bring up BGP. ")       
        allcli = ['config t', 'router bgp 1000', 'no neighbor %s remote-as 100 shutdown' % self.sp2_lan0, 'exit', 'exit']
        for x in allcli:
            v1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(v1)       

        allcli2 = ['config t', 'router bgp 1000', 'no neighbor %s remote-as 100 shutdown' % self.sp2_lan0, 'exit', 'exit']
        for x in allcli2:
            v2 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(v2)

            
        


        
        
        


